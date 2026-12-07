"""Media endpoints: preparations, sessions, segment intake, playback, deletion.

Authenticated routes serve the participant's computer and the reviewer. Ticket
routes serve the phone, which has no Kamilya session: the ticket is verified and
the tenant/user context is restored from its claims before any query runs.
"""

from __future__ import annotations

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_tenant_user
from app.core.config import get_settings
from app.core.db import get_db
from app.core.storage import get_storage
from app.modules.media import keys as media_keys
from app.modules.media import service
from app.modules.media.schemas import (
    ConfirmRequest,
    ConfirmResponse,
    EventIn,
    EventOut,
    FinalizeResponse,
    HealthOut,
    PlaybackResponse,
    PreparationCreate,
    PreparationOut,
    PresignRequest,
    PresignResponse,
    SessionCreate,
    SessionOut,
    TicketOut,
)
from app.modules.media.tickets import MediaTicket, create_media_ticket, verify_media_ticket
from app.modules.proctoring.models import (
    ProctoringCameraBinding,
    ProctoringMediaSegment,
    ProctoringPolicy,
)
from app.modules.proctoring.states import required_camera_roles

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/media", tags=["proctoring-media"])


def _fail(error: service.MediaError) -> HTTPException:
    return HTTPException(status_code=error.status_code, detail=error.code)


async def _set_ticket_context(db: AsyncSession, ticket: MediaTicket) -> None:
    await db.execute(text("SELECT set_current_tenant(:tid)"), {"tid": str(ticket.tenant_id)})
    await db.execute(
        text("SELECT set_config('app.user_id', :uid, true)"), {"uid": str(ticket.user_id)}
    )


async def _ticket(
    db: AsyncSession,
    token: str,
    *,
    role: str | None = None,
    session_id: uuid.UUID | None = None,
) -> MediaTicket:
    try:
        ticket = verify_media_ticket(token, secret=get_settings().JWT_SECRET)
    except Exception as exc:  # noqa: BLE001 - mapped to a protocol error below
        raise HTTPException(status_code=401, detail="proctoring_ticket_invalid") from exc
    if role is not None and ticket.role != role:
        raise HTTPException(status_code=403, detail="proctoring_ticket_role_mismatch")
    if session_id is not None and ticket.session_id != session_id:
        raise HTTPException(status_code=403, detail="proctoring_ticket_session_mismatch")
    await _set_ticket_context(db, ticket)
    if ticket.session_id is not None:
        binding = (
            await db.execute(
                select(ProctoringCameraBinding).where(
                    ProctoringCameraBinding.session_id == ticket.session_id,
                    ProctoringCameraBinding.role == ticket.role,
                    ProctoringCameraBinding.generation == ticket.generation,
                    ProctoringCameraBinding.revoked_at.is_(None),
                )
            )
        ).scalar_one_or_none()
        if binding is None:
            raise HTTPException(status_code=403, detail="proctoring_binding_not_active")
    return ticket


@router.post("/preparations", response_model=PreparationOut)
async def create_preparation(
    payload: PreparationCreate,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    """Equipment check context. Consumes no quota and creates no session."""

    try:
        policy = await db.get(ProctoringPolicy, payload.policy_id)
        if policy is None:
            raise HTTPException(status_code=404, detail="proctoring_policy_not_found")
        preparation = await service.create_preparation(
            db,
            tenant_id=user.tenant_id,
            user_id=user.id,
            quiz_id=payload.quiz_id,
            policy_id=payload.policy_id,
            assignment_id=payload.assignment_id,
            enrollment_id=payload.enrollment_id,
            ttl_seconds=payload.ttl_seconds,
        )
        return PreparationOut(
            id=preparation.id,
            state=preparation.state,
            expires_at=preparation.expires_at,
            roles=[role.value for role in required_camera_roles(policy.mode)],
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/sessions", response_model=SessionOut)
async def start_session(
    payload: SessionCreate,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    """Start the attempt from a ready preparation.

    Quota debit and tenant flags belong to the proctoring service; this endpoint
    only owns the media side of the transition.
    """

    try:
        preparation = await service.load_preparation(
            db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
        )
        session = service.start_session_from_preparation(
            preparation=preparation, duration_minutes=payload.duration_minutes
        )
        db.add(session)
        await db.flush()
        return SessionOut(
            id=session.id,
            state=session.state,
            started_at=session.started_at,
            deadline_at=session.deadline_at,
            quiz_id=session.quiz_id,
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/sessions/{session_id}/tickets", response_model=TicketOut)
async def issue_ticket(
    session_id: uuid.UUID,
    role: str,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        generation = await service.next_generation(db, session_id=session.id, role=role)
        token = create_media_ticket(
            secret=get_settings().JWT_SECRET,
            tenant_id=session.tenant_id,
            user_id=session.user_id,
            role=role,
            generation=generation,
            session_id=session.id,
        )
        binding = await service.issue_ticket_binding(
            db, session=session, role=role, token=token, generation=generation
        )
        return TicketOut(
            ticket=token,
            role=role,
            generation=binding.generation,
            expires_at=binding.expires_at,
            prefix=f"{session.tenant_id}/{session.id}/{role}/{binding.generation}",
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/segments/presign", response_model=PresignResponse)
async def presign_segments(
    payload: PresignRequest,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
            await service.require_active_binding(
                db, session_id=session.id, role=payload.role, generation=payload.generation
            )
        else:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        items, ttl = service.presign_upload_batch(
            get_storage(),
            tenant_id=user.tenant_id,
            role=payload.role,
            generation=payload.generation,
            indexes=payload.indexes,
            session_id=session.id if session else None,
            preparation_id=preparation.id if preparation else None,
        )
        return PresignResponse(segments=items, expires_in=ttl)
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/segments/confirm", response_model=ConfirmResponse)
async def confirm_segment(
    payload: ConfirmRequest,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        else:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        result = await service.confirm_segment(
            db,
            get_storage(),
            tenant_id=user.tenant_id,
            role=payload.role,
            generation=payload.generation,
            index=payload.index,
            size=payload.size,
            sha256=payload.sha256,
            capture_started_at=payload.capture_started_at,
            duration_ms=payload.duration_ms,
            session=session,
            preparation=preparation,
        )
        return ConfirmResponse(**result)
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/events", response_model=EventOut)
async def record_event(
    payload: EventIn,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        else:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        await service.record_media_event(
            db,
            tenant_id=user.tenant_id,
            session=session,
            preparation=preparation,
            role=payload.role,
            event_type=payload.event_type,
            source=payload.source,
            started_at=payload.started_at,
            ended_at=payload.ended_at,
            detector_version=payload.detector_version,
            payload=payload.payload,
        )
        return EventOut(accepted=True)
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/sessions/{session_id}/finalize", response_model=FinalizeResponse)
async def finalize(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        result = await service.finalize_session(db, session=session)
        try:
            from app.modules.media.tasks import assemble_track_task

            assemble_track_task.delay(str(session.id), str(session.tenant_id), "front")
        except Exception:  # noqa: BLE001 - a missing broker must not fail finalize
            logger.warning("media assembly was not enqueued for %s", session.id)
        return FinalizeResponse(**result)
    except service.MediaError as error:
        raise _fail(error) from error


@router.get("/sessions/{session_id}/playback", response_model=PlaybackResponse)
async def playback(
    session_id: uuid.UUID,
    role: str = "front",
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        result = await service.playback(
            db, get_storage(), tenant_id=user.tenant_id, session=session, role=role
        )
        return PlaybackResponse(**result)
    except service.MediaError as error:
        raise _fail(error) from error


@router.get("/sessions/{session_id}/health", response_model=HealthOut)
async def health(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        rows = list(
            (
                await db.execute(
                    select(ProctoringMediaSegment).where(
                        ProctoringMediaSegment.session_id == session.id
                    )
                )
            ).scalars()
        )
        stored = sum(1 for row in rows if row.state == "stored")
        missing = sum(1 for row in rows if row.state != "stored")
        assembled = get_storage().exists(
            media_keys.assembled_key(session.tenant_id, session.id, "front")
        )
        return HealthOut(
            session_id=session.id,
            state=session.state,
            segments_stored=stored,
            segments_missing=missing,
            gap_seconds=session.gap_seconds,
            assembled=assembled,
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.delete("/sessions/{session_id}")
async def delete_media(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_tenant_user()),
):
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner_or_reviewer(session, user_id=user.id, role=user.role)
        deleted = await service.delete_session_media(
            db, get_storage(), tenant_id=user.tenant_id, session=session
        )
        return {"deleted": True, "objects": deleted}
    except service.MediaError as error:
        raise _fail(error) from error


# --- phone routes ---------------------------------------------------------
# The phone has no Kamilya session. The ticket carries tenant, user, session,
# role and generation; the DB binding confirms it is still the active one.


@router.post("/t/{ticket}/segments/presign", response_model=PresignResponse)
async def phone_presign(
    ticket: str,
    payload: PresignRequest,
    db: AsyncSession = Depends(get_db),
):
    actor = await _ticket(db, ticket, role=payload.role, session_id=payload.session_id)
    try:
        if actor.session_id is not None:
            await service.require_active_binding(
                db,
                session_id=actor.session_id,
                role=payload.role,
                generation=payload.generation,
            )
        items, ttl = service.presign_upload_batch(
            get_storage(),
            tenant_id=actor.tenant_id,
            role=payload.role,
            generation=payload.generation,
            indexes=payload.indexes,
            session_id=actor.session_id,
            preparation_id=actor.preparation_id,
        )
        return PresignResponse(segments=items, expires_in=ttl)
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/t/{ticket}/segments/confirm", response_model=ConfirmResponse)
async def phone_confirm(
    ticket: str,
    payload: ConfirmRequest,
    db: AsyncSession = Depends(get_db),
):
    actor = await _ticket(db, ticket, role=payload.role, session_id=payload.session_id)
    try:
        session = (
            await service.load_session(db, tenant_id=actor.tenant_id, session_id=actor.session_id)
            if actor.session_id
            else None
        )
        preparation = (
            await service.load_preparation(
                db, tenant_id=actor.tenant_id, preparation_id=actor.preparation_id
            )
            if actor.preparation_id
            else None
        )
        result = await service.confirm_segment(
            db,
            get_storage(),
            tenant_id=actor.tenant_id,
            role=payload.role,
            generation=payload.generation,
            index=payload.index,
            size=payload.size,
            sha256=payload.sha256,
            capture_started_at=payload.capture_started_at,
            duration_ms=payload.duration_ms,
            session=session,
            preparation=preparation,
        )
        return ConfirmResponse(**result)
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/t/{ticket}/events", response_model=EventOut)
async def phone_event(
    ticket: str,
    payload: EventIn,
    db: AsyncSession = Depends(get_db),
):
    actor = await _ticket(db, ticket, role=payload.role, session_id=payload.session_id)
    try:
        session = (
            await service.load_session(db, tenant_id=actor.tenant_id, session_id=actor.session_id)
            if actor.session_id
            else None
        )
        await service.record_media_event(
            db,
            tenant_id=actor.tenant_id,
            session=session,
            preparation=None,
            role=payload.role,
            event_type=payload.event_type,
            source=payload.source,
            started_at=payload.started_at,
            ended_at=payload.ended_at,
            detector_version=payload.detector_version,
            payload=payload.payload,
        )
        return EventOut(accepted=True)
    except service.MediaError as error:
        raise _fail(error) from error
