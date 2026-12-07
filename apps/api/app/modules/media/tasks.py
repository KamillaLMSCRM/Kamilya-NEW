"""Celery tasks for media assembly and retention.

Both run outside the request path and outside the course-generation workers.
Retention scans due jobs through a SECURITY DEFINER function, then sets the
tenant context per row so RLS stays in force for every write.
"""

from __future__ import annotations

import asyncio
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.celery_app import celery_app
from app.core.config import get_settings
from app.modules.media.service import get_media_storage

MAX_RETENTION_BATCH = 200


def _session_factory() -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(get_settings().DATABASE_URL, poolclass=NullPool)
    return engine, async_sessionmaker(engine, expire_on_commit=False)


async def _assemble(session_id: str, tenant_id: str, role: str) -> dict[str, Any]:
    from app.modules.media.assembly_runner import assemble_track, load_segments
    from app.modules.media.service import load_session

    engine, sessions = _session_factory()
    try:
        async with sessions() as db:
            await db.execute(text("SELECT set_current_tenant(:tid)"), {"tid": tenant_id})
            session = await load_session(
                db, tenant_id=UUID(tenant_id), session_id=UUID(session_id)
            )
            segments = await load_segments(
                db, tenant_id=UUID(tenant_id), session_id=UUID(session_id), role=role
            )
            return assemble_track(
                storage=get_media_storage(),
                tenant_id=UUID(tenant_id),
                session=session,
                segments=segments,
                role=role,
            )
    finally:
        await engine.dispose()


@celery_app.task(name="media.assemble_track")  # type: ignore[untyped-decorator]
def assemble_track_task(session_id: str, tenant_id: str, role: str = "front") -> dict[str, Any]:
    return asyncio.run(_assemble(session_id, tenant_id, role))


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
