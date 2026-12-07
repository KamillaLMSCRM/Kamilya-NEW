"""Media service: preparations, sessions, segment intake, playback, deletion.

Authorization lives with Kamilya (users, assignments, reviewer scope); this
module only owns objects, keys and their lifecycle. Every state change is
idempotent because a browser will retry.
"""

from __future__ import annotations

import hashlib
import json
import math
import uuid
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.storage import StorageBackend, StorageUnavailableError
from app.core.storage.s3 import S3StorageBackend
from app.models.tenant_settings import TenantSettings
from app.modules.media import keys as media_keys
from app.modules.media.timeline import SegmentRecord, build_timeline
from app.modules.media.validation import verify_uploaded_segment
from app.modules.proctoring.models import (
    ProctoringCameraBinding,
    ProctoringEvent,
    ProctoringMediaSegment,
    ProctoringPolicy,
    ProctoringPreparation,
    ProctoringRetentionJob,
    ProctoringSession,
)
from app.modules.proctoring.states import (
    PreparationState,
    ReviewDecision,
    SessionState,
    transition,
    transition_session,
)

PREPARATION_TTL_SECONDS = 1800
UPLOAD_WINDOW_SECONDS = 120
PLAYBACK_TTL_SECONDS = 300


class MediaError(Exception):
    """Transport-agnostic failure with a stable code."""

    def __init__(self, code: str, *, status_code: int = 409, message: str | None = None) -> None:
        super().__init__(message or code)
        self.code = code
        self.status_code = status_code


@lru_cache(maxsize=1)
def get_media_storage() -> S3StorageBackend:
    """Use the dedicated video store without changing other LMS storage."""
    settings = get_settings()
    if not all((
        settings.S3_ENDPOINT_URL,
        settings.S3_BUCKET,
        settings.S3_ACCESS_KEY_ID,
        settings.S3_SECRET_ACCESS_KEY,
    )):
        raise MediaError("proctoring_storage_unavailable", status_code=503)
    try:
        return S3StorageBackend(
            endpoint=settings.S3_ENDPOINT_URL,
            bucket=settings.S3_BUCKET,
            access_key=settings.S3_ACCESS_KEY_ID,
            secret_key=settings.S3_SECRET_ACCESS_KEY,
            region=settings.S3_REGION,
            path_style=settings.S3_FORCE_PATH_STYLE,
            presign_ttl=settings.S3_PRESIGN_TTL_SECONDS,
        )
    except ValueError as error:
        raise MediaError("proctoring_storage_unavailable", status_code=503) from error


def _now() -> datetime:
    return datetime.now(UTC)


def _token_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def current_recording_policy(
    db: AsyncSession, *, tenant_id: uuid.UUID, quiz_id: uuid.UUID
) -> ProctoringPolicy | None:
    settings = await db.scalar(select(TenantSettings).where(TenantSettings.tenant_id == tenant_id))
    if settings is None or not settings.proctoring_camera_enabled:
        return None
    policy = await db.scalar(
        select(ProctoringPolicy)
        .where(ProctoringPolicy.tenant_id == tenant_id, ProctoringPolicy.quiz_id == quiz_id)
        .order_by(ProctoringPolicy.version.desc())
        .limit(1)
    )
    if policy is None or policy.mode == "none":
        return None
    if policy.mode == "dual" and not settings.proctoring_dual_camera_enabled:
        return None
    return policy


async def load_preparation(
    db: AsyncSession, *, tenant_id: uuid.UUID, preparation_id: uuid.UUID, lock: bool = False
) -> ProctoringPreparation:
    query = select(ProctoringPreparation).where(
        ProctoringPreparation.id == preparation_id, ProctoringPreparation.tenant_id == tenant_id,
    )
    if lock:
        query = query.with_for_update()
    row = (await db.execute(query)).scalar_one_or_none()
    if row is None:
        raise MediaError("proctoring_preparation_not_found", status_code=404)
    return row


async def load_session(
    db: AsyncSession, *, tenant_id: uuid.UUID, session_id: uuid.UUID, lock: bool = False
) -> ProctoringSession:
    query = select(ProctoringSession).where(
        ProctoringSession.id == session_id, ProctoringSession.tenant_id == tenant_id
    )
    if lock:
        query = query.with_for_update()
    row = (await db.execute(query)).scalar_one_or_none()
    if row is None:
        raise MediaError("proctoring_session_not_found", status_code=404)
    return row


async def create_preparation(
    db: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    user_id: uuid.UUID,
    quiz_id: uuid.UUID,
    policy_id: uuid.UUID,
    assignment_id: uuid.UUID | None,
    enrollment_id: uuid.UUID | None,
    ttl_seconds: int = PREPARATION_TTL_SECONDS,
) -> ProctoringPreparation:
    if bool(assignment_id) == bool(enrollment_id):
        raise MediaError("proctoring_target_ambiguous", status_code=400)
    preparation = ProctoringPreparation(
        tenant_id=tenant_id,
        user_id=user_id,
        quiz_id=quiz_id,
        policy_id=policy_id,
        assignment_id=assignment_id,
        enrollment_id=enrollment_id,
        state=PreparationState.OPEN.value,
        expires_at=_now() + timedelta(seconds=ttl_seconds),
    )
    db.add(preparation)
    await db.flush()
    return preparation


PREPARATION_PROBE_INDEX = 0


def preparation_readiness(
    storage: StorageBackend,
    *,
    tenant_id: uuid.UUID,
    preparation_id: uuid.UUID,
    roles: tuple[str, ...] = ("front", "side"),
) -> dict[str, Any]:
    """Which cameras already delivered a trial segment under ``prep/``.

    Trial segments are objects, not rows: the presence of the first one is
    enough to know that the camera and the network work. Readiness is computed,
    never stored, so a wiped ``prep/`` prefix simply asks for the check again.
    """

    statuses: list[dict[str, Any]] = []
    for role in roles:
        key = media_keys.preparation_key(
            tenant_id, preparation_id, role, PREPARATION_PROBE_INDEX
        )
        try:
            delivered = storage.exists(key)
        except StorageUnavailableError as exc:
            raise MediaError("proctoring_storage_unavailable", status_code=503) from exc
        statuses.append({"role": role, "delivered": delivered})
    return {"ready": all(item["delivered"] for item in statuses), "roles": statuses}


async def next_generation(
    db: AsyncSession, *, session_id: uuid.UUID, role: str
) -> int:
    current = (
        await db.execute(
            select(func.max(ProctoringCameraBinding.generation)).where(
                ProctoringCameraBinding.session_id == session_id,
                ProctoringCameraBinding.role == role,
            )
        )
    ).scalar()
    return int(current or 0) + 1


async def issue_ticket_binding(
    db: AsyncSession,
    *,
    session: ProctoringSession,
    role: str,
    token: str,
    generation: int,
    ttl_seconds: int = 180,
) -> ProctoringCameraBinding:
    """Register one camera ticket and revoke the previous generation."""

    previous = list(
        (
            await db.execute(
                select(ProctoringCameraBinding).where(
                    ProctoringCameraBinding.session_id == session.id,
                    ProctoringCameraBinding.role == role,
                    ProctoringCameraBinding.revoked_at.is_(None),
                )
            )
        ).scalars()
    )
    for row in previous:
        row.revoked_at = _now()
    binding = ProctoringCameraBinding(
        tenant_id=session.tenant_id,
        session_id=session.id,
        role=role,
        generation=generation,
        token_sha256=_token_digest(token),
        expires_at=_now() + timedelta(seconds=ttl_seconds),
    )
    db.add(binding)
    await db.flush()
    return binding


async def require_active_binding(
    db: AsyncSession,
    *,
    session_id: uuid.UUID,
    role: str,
    generation: int,
) -> ProctoringCameraBinding:
    binding = (
        await db.execute(
            select(ProctoringCameraBinding).where(
                ProctoringCameraBinding.session_id == session_id,
                ProctoringCameraBinding.role == role,
                ProctoringCameraBinding.generation == generation,
                ProctoringCameraBinding.revoked_at.is_(None),
            )
        )
    ).scalar_one_or_none()
    if binding is None:
        raise MediaError("proctoring_binding_not_active", status_code=403)
    if binding.expires_at < _now():
        raise MediaError("proctoring_binding_expired", status_code=403)
    return binding


def presign_upload_batch(
    storage: StorageBackend,
    *,
    tenant_id: uuid.UUID,
    role: str,
    generation: int,
    indexes: list[int],
    session_id: uuid.UUID | None = None,
    preparation_id: uuid.UUID | None = None,
    expires_in: int = 900,
) -> tuple[list[dict[str, Any]], int]:
    """Presign a batch of segment uploads; no bytes reach the API."""

    if bool(session_id) == bool(preparation_id):
        raise MediaError("proctoring_target_ambiguous", status_code=400)
    items: list[dict[str, Any]] = []
    for index in indexes:
        if session_id is not None:
            key = media_keys.segment_key(tenant_id, session_id, role, generation, index)
        else:
            assert preparation_id is not None  # Exactly one target was checked above.
            key = media_keys.preparation_key(tenant_id, preparation_id, role, index)
        try:
            url = storage.put_url(key, expires_in)
        except NotImplementedError as exc:
            raise MediaError("proctoring_upload_unsupported", status_code=503) from exc
        items.append({"index": index, "key": key, "url": url})
    return items, expires_in


def recording_ticket_ttl(session: ProctoringSession) -> int:
    now = _now()
    if session.state != SessionState.ACTIVE.value or session.deadline_at <= now:
        raise MediaError("proctoring_recording_closed", status_code=409)
    return math.ceil((session.deadline_at - now).total_seconds()) + UPLOAD_WINDOW_SECONDS


async def confirm_segment(
    db: AsyncSession,
    storage: S3StorageBackend,
    *,
    tenant_id: uuid.UUID,
    role: str,
    generation: int,
    index: int,
    size: int,
    sha256: str,
    capture_started_at: datetime,
    duration_ms: int,
    session: ProctoringSession | None,
    preparation: ProctoringPreparation | None,
) -> dict[str, Any]:
    """Verify the object, then record it. A retry returns the previous result."""

    if session is not None:
        deadline = session.finalized_at or session.deadline_at
        if session.state not in (SessionState.ACTIVE.value, SessionState.FINALIZING.value) or (
            _now() > deadline + timedelta(seconds=UPLOAD_WINDOW_SECONDS)
        ):
            raise MediaError("proctoring_recording_closed", status_code=409)
        key = media_keys.segment_key(tenant_id, session.id, role, generation, index)
    elif preparation is not None:
        key = media_keys.preparation_key(tenant_id, preparation.id, role, index)
    else:
        raise MediaError("proctoring_target_ambiguous", status_code=400)

    try:
        head = storage.head(key)
    except StorageUnavailableError as exc:
        raise MediaError("proctoring_storage_unavailable", status_code=503) from exc
    reported_size = (head or {}).get("size")
    reported_checksum = (head or {}).get("checksum_sha256")
    if not isinstance(reported_checksum, str):
        reported_checksum = None
    downloaded: bytes | None = None
    if head is not None and not reported_checksum:
        try:
            downloaded = storage.get_bytes(key)
        except StorageUnavailableError as exc:
            raise MediaError("proctoring_storage_unavailable", status_code=503) from exc
    accepted, code = verify_uploaded_segment(
        reported_size=reported_size if isinstance(reported_size, int) else None,
        expected_size=size,
        reported_checksum=reported_checksum,
        expected_checksum=sha256,
        downloaded=downloaded,
    )
    if not accepted:
        return {"accepted": False, "code": code, "gap": code == "segment_missing"}

    # Trial uploads are not part of the record: verify and forget.
    if session is None:
        return {"accepted": True, "code": None, "gap": False}

    existing = (
        await db.execute(
            select(ProctoringMediaSegment).where(
                ProctoringMediaSegment.session_id == session.id,
                ProctoringMediaSegment.role == role,
                ProctoringMediaSegment.generation == generation,
                ProctoringMediaSegment.segment_index == index,
            )
        )
    ).scalar_one_or_none()
    if existing is not None and existing.state == "stored":
        if existing.sha256 == sha256.lower() and existing.byte_size == size:
            return {"accepted": True, "code": None, "gap": False}
        raise MediaError("proctoring_segment_conflict", status_code=409)
    if existing is None:
        db.add(
            ProctoringMediaSegment(
                tenant_id=tenant_id,
                session_id=session.id,
                role=role,
                generation=generation,
                segment_index=index,
                byte_size=size,
                sha256=sha256.lower(),
                state="stored",
                capture_started_at=capture_started_at,
                duration_ms=duration_ms,
            )
        )
    else:
        existing.state = "stored"
        existing.byte_size = size
        existing.sha256 = sha256.lower()
    await db.flush()
    return {"accepted": True, "code": None, "gap": False}


def start_session_from_preparation(
    *,
    preparation: ProctoringPreparation,
    duration_minutes: int,
    cameras_ready: bool,
    now: datetime | None = None,
) -> ProctoringSession:
    """Build the session row. The caller commits it atomically with the quota."""

    moment = now or _now()
    if preparation.state not in (PreparationState.OPEN.value, PreparationState.READY.value):
        raise MediaError("proctoring_preparation_already_started", status_code=409)
    if preparation.expires_at < moment:
        raise MediaError("proctoring_preparation_expired", status_code=409)
    if not cameras_ready:
        raise MediaError("proctoring_camera_not_ready", status_code=409)
    if preparation.state == PreparationState.OPEN.value:
        preparation.state = transition(preparation.state, PreparationState.READY).value
    preparation.state = transition(preparation.state, PreparationState.STARTED).value
    preparation.started_at = moment
    return ProctoringSession(
        tenant_id=preparation.tenant_id,
        user_id=preparation.user_id,
        quiz_id=preparation.quiz_id,
        preparation_id=preparation.id,
        policy_id=preparation.policy_id,
        assignment_id=preparation.assignment_id,
        enrollment_id=preparation.enrollment_id,
        state=SessionState.ACTIVE.value,
        started_at=moment,
        deadline_at=moment + timedelta(minutes=duration_minutes),
    )


async def retention_days_for(db: AsyncSession, *, session: ProctoringSession) -> int:
    policy = await db.get(ProctoringPolicy, session.policy_id)
    if policy is None:
        raise MediaError("proctoring_policy_missing", status_code=409)
    return int(policy.retention_days)


async def finalize_session(
    db: AsyncSession,
    *,
    session: ProctoringSession,
    now: datetime | None = None,
) -> dict[str, Any]:
    if session.finalized_at is not None and session.state in (
        SessionState.FINALIZING.value, SessionState.COMPLETED.value
    ):
        return {
            "state": session.state,
            "upload_window_ends_at": session.finalized_at + timedelta(seconds=UPLOAD_WINDOW_SECONDS),
        }
    moment = now or _now()
    target = transition_session(session.state, SessionState.FINALIZING.value)
    session.state = target.value
    session.finalized_at = moment
    days = await retention_days_for(db, session=session)
    db.add(
        ProctoringRetentionJob(
            tenant_id=session.tenant_id,
            session_id=session.id,
            due_at=moment + timedelta(days=days),
            state="pending",
        )
    )
    await db.flush()
    return {
        "state": session.state,
        "upload_window_ends_at": moment + timedelta(seconds=UPLOAD_WINDOW_SECONDS),
    }


async def record_media_event(
    db: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    session: ProctoringSession | None,
    preparation: ProctoringPreparation | None,
    role: str | None,
    event_type: str,
    source: str,
    started_at: datetime,
    ended_at: datetime | None,
    detector_version: str | None,
    payload: dict[str, Any],
) -> None:
    # Events belong to the attempt; preparation events are informational only.
    if session is None:
        if preparation is None:
            raise MediaError("proctoring_target_ambiguous", status_code=400)
        return
    db.add(
        ProctoringEvent(
            tenant_id=tenant_id,
            session_id=session.id,
            role=role,
            event_type=event_type,
            source=source,
            started_at=started_at,
            ended_at=ended_at,
            detector_version=detector_version,
            payload=payload,
        )
    )
    await db.flush()


async def playback(
    db: AsyncSession,
    storage: StorageBackend,
    *,
    tenant_id: uuid.UUID,
    session: ProctoringSession,
    role: str,
) -> dict[str, Any]:
    rows = list(
        (
            await db.execute(
                select(ProctoringMediaSegment)
                .where(
                    ProctoringMediaSegment.session_id == session.id,
                    ProctoringMediaSegment.role == role,
                )
                .order_by(ProctoringMediaSegment.generation, ProctoringMediaSegment.segment_index)
            )
        ).scalars()
    )
    generation = rows[0].generation if rows else 1
    records = [
        SegmentRecord(
            index=row.segment_index,
            capture_started_at=row.capture_started_at,
            duration_ms=row.duration_ms,
            state=row.state,
        )
        for row in rows
    ]
    timeline = build_timeline(role=role, generation=generation, segments=records)
    if not any(row.state == "stored" for row in rows):
        raise MediaError("proctoring_media_unavailable", status_code=409)
    segments = []
    for row in rows:
        if row.state != "stored":
            continue
        key = media_keys.segment_key(tenant_id, session.id, role, row.generation, row.segment_index)
        url = storage.get_url(key, PLAYBACK_TTL_SECONDS)
        segments.append(
            {
                "index": row.segment_index,
                "url": url,
                "duration_ms": row.duration_ms,
                "capture_started_at": row.capture_started_at,
            }
        )
    manifest = storage.get_bytes(media_keys.timeline_key(tenant_id, session.id, role))
    assembled = None
    if manifest is not None:
        assembled_key = media_keys.assembled_key(tenant_id, session.id, role)
        assembled = storage.get_url(assembled_key, PLAYBACK_TTL_SECONDS)
        if assembled:
            timeline = json.loads(manifest)
    return {
        "role": role,
        "state": session.state,
        "timeline": timeline,
        "segments": segments,
        "assembled_url": assembled,
    }


async def delete_session_media(
    db: AsyncSession,
    storage: StorageBackend,
    *,
    tenant_id: uuid.UUID,
    session: ProctoringSession,
) -> int:
    """Delete every object of the session and record the result.

    Rows are kept and marked missing: the timeline stays explainable, and a
    second run is a no-op.
    """

    rows = list(
        (
            await db.execute(
                select(ProctoringMediaSegment).where(
                    ProctoringMediaSegment.session_id == session.id,
                )
            )
        ).scalars()
    )
    deleted = 0
    for row in rows:
        if row.state != "stored":
            continue
        key = media_keys.segment_key(
            tenant_id, session.id, row.role, row.generation, row.segment_index
        )
        storage.delete_bytes(key)
        row.state = "missing"
        deleted += 1
    for role in ("front", "side"):
        storage.delete_bytes(media_keys.assembled_key(tenant_id, session.id, role))
        storage.delete_bytes(media_keys.timeline_key(tenant_id, session.id, role))
    job = (
        await db.execute(
            select(ProctoringRetentionJob).where(ProctoringRetentionJob.session_id == session.id)
        )
    ).scalar_one_or_none()
    if job is not None:
        job.state = "done"
        job.updated_at = _now()
    await db.flush()
    return deleted


def can_view(user_role: str, *, is_owner: bool) -> bool:
    return is_owner or user_role in ("methodologist", "admin", "superadmin")


REVIEW_TARGET_STATE = {
    ReviewDecision.CONFIRMED.value: SessionState.COMPLETED.value,
    ReviewDecision.REJECTED.value: SessionState.COMPLETED.value,
    ReviewDecision.TECHNICAL_FAILURE.value: SessionState.TECHNICAL_FAILURE.value,
}


def review_target_state(decision: str) -> str:
    """Session state a reviewer decision moves the recording to.

    Rejection still completes the recording: the bytes were fine, the behaviour
    was not. A technical failure is the only branch that opens a retake.
    """

    try:
        return REVIEW_TARGET_STATE[decision]
    except KeyError as exc:
        raise MediaError("proctoring_review_decision_unknown", status_code=400) from exc


def require_session_owner(session: ProctoringSession, *, user_id: uuid.UUID) -> None:
    if session.user_id != user_id:
        raise MediaError("proctoring_session_not_found", status_code=404)
