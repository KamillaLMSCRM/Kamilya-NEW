"""Celery tasks for media assembly and retention.

Both run outside the request path and outside the course-generation workers.
Retention scans due jobs through a SECURITY DEFINER function, then sets the
tenant context per row so RLS stays in force for every write.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.celery_app import celery_app
from app.core.config import get_settings
from app.core.storage import StorageUnavailableError
from app.modules.media import keys as media_keys
from app.modules.media.service import MediaError, get_media_storage
from app.modules.proctoring.models import ProctoringPolicy, ProctoringSession

logger = logging.getLogger(__name__)
MAX_RETENTION_BATCH = 200


def _session_factory() -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(get_settings().DATABASE_URL, poolclass=NullPool)
    return engine, async_sessionmaker(engine, expire_on_commit=False)


def queue_recording_assembly(session: ProctoringSession, *, delay_seconds: int = 0) -> None:
    # The submit route commits the attempt and its recording before publishing.
    try:
        assemble_track_task.apply_async(
            args=(str(session.id), str(session.tenant_id), str(session.user_id)),
            countdown=delay_seconds,
            retry_policy={"max_retries": 3},
        )
    except Exception:  # noqa: BLE001 - the accepted quiz remains saved
        logger.exception("Media assembly publication failed for session %s", session.id)


async def _assemble(session_id: UUID, tenant_id: UUID, user_id: UUID) -> dict[str, Any]:
    from app.modules.media.assembly_runner import assemble_track, load_segments
    from app.modules.media.service import load_session

    engine, sessions = _session_factory()
    try:
        async with sessions() as db:
            await db.execute(text(
                "SELECT set_config('app.tenant_id', :tid, true), "
                "set_config('app.user_id', :uid, true)"
            ), {"tid": str(tenant_id), "uid": str(user_id)})
            locked = await db.scalar(text(
                "SELECT pg_try_advisory_xact_lock(hashtextextended(:lock_name, 0))"
            ), {"lock_name": f"proctoring-assembly:{session_id}"})
            if not locked:
                return {"status": "already_processing"}
            try:
                session = await load_session(db, tenant_id=tenant_id, session_id=session_id)
            except MediaError as error:
                if error.status_code == 404:
                    return {"status": "session_unavailable"}
                raise
            if session.quiz_attempt_id is None or session.user_id != user_id:
                return {"status": "not_submitted"}
            policy = await db.get(ProctoringPolicy, session.policy_id)
            if policy is None or policy.tenant_id != tenant_id or policy.quiz_id != session.quiz_id:
                return {"status": "policy_unavailable"}
            roles = ("front", "side") if policy.mode == "dual" else ("front",)
            storage = get_media_storage()
            tracks = {}
            for role in roles:
                if storage.exists(media_keys.timeline_key(tenant_id, session.id, role)) and storage.exists(
                    media_keys.assembled_key(tenant_id, session.id, role)
                ):
                    tracks[role] = {"assembled": True, "already_assembled": True}
                    continue
                segments = await load_segments(db, tenant_id=tenant_id, session_id=session_id, role=role)
                tracks[role] = await asyncio.to_thread(
                    assemble_track, storage=storage, tenant_id=tenant_id, session=session,
                    segments=segments, role=role,
                )
            return {"status": "processed", "tracks": tracks}
    finally:
        await engine.dispose()


@celery_app.task(  # type: ignore[untyped-decorator]
    name="media.assemble_track", acks_late=True, reject_on_worker_lost=True,
    autoretry_for=(StorageUnavailableError, OSError), retry_backoff=True, max_retries=3,
)
def assemble_track_task(session_id: str, tenant_id: str, user_id: str) -> dict[str, Any]:
    return asyncio.run(_assemble(UUID(session_id), UUID(tenant_id), UUID(user_id)))


async def _purge_due(limit: int) -> dict[str, int]:
    from app.modules.media.service import delete_session_media, load_session

    bounded = max(1, min(int(limit), MAX_RETENTION_BATCH))
    engine, sessions = _session_factory()
    processed = 0
    failed = 0
    try:
        async with sessions() as db:
            rows = (
                (
                    await db.execute(
                        text("SELECT session_id, tenant_id FROM proctoring_due_retention(:limit)"),
                        {"limit": bounded},
                    )
                )
                .mappings()
                .all()
            )
            for row in rows:
                await db.execute(
                    text("SELECT set_current_tenant(:tid)"), {"tid": str(row["tenant_id"])}
                )
                try:
                    session = await load_session(
                        db, tenant_id=row["tenant_id"], session_id=row["session_id"]
                    )
                    await delete_session_media(
                        db,
                        get_media_storage(),
                        tenant_id=row["tenant_id"],
                        session=session,
                    )
                    await db.commit()
                    processed += 1
                except Exception:  # noqa: BLE001 - one bad session must not stop the batch
                    await db.rollback()
                    failed += 1
    finally:
        await engine.dispose()
    return {"processed": processed, "failed": failed}


@celery_app.task(name="media.purge_due_retention")  # type: ignore[untyped-decorator]
def purge_due_retention_task(limit: int = 50) -> dict[str, int]:
    return asyncio.run(_purge_due(limit))
