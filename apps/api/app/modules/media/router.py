"""Media endpoints: preparations, sessions, segment intake, playback, deletion.

Authenticated routes serve the participant's computer and the reviewer. Ticket
routes serve the phone, which has no Kamilya session: the ticket is verified and
the tenant/user context is restored from its claims before any query runs.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import UTC, datetime
from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_tenant_user
from app.core.config import get_settings
from app.core.db import get_db
from app.models.users import User
from app.modules.media import keys as media_keys
from app.modules.media import service
from app.modules.media.authorization import MediaPrincipal, load_review_session, require_review_scope
from app.modules.media.schemas import (
    ConfirmRequest,
    ConfirmResponse,
    EventIn,
    EventOut,
    FinalizeResponse,
    HealthOut,
    PlaybackResponse,
    PolicyIn,
    PolicyOut,
    PreparationCreate,
    PreparationOut,
    PreparationRoleStatus,
    PreparationStatusOut,
    PresignRequest,
    PresignResponse,
    QuizProctoringOut,
    ReviewIn,
    ReviewOut,
    ReviewQueueItem,
    SessionCreate,
    SessionOut,
    TicketOut,
)
from app.modules.media.tickets import MediaTicket, create_media_ticket, verify_media_ticket
from app.modules.proctoring.models import (
    ProctoringAttemptOutcome,
    ProctoringCameraBinding,
    ProctoringMediaSegment,
    ProctoringPolicy,
    ProctoringPreparation,
    ProctoringReview,
    ProctoringReviewView,
    ProctoringSession,
)
from app.modules.proctoring.states import (
    PreparationState,
    ProctoringTransitionError,
    SessionState,
    required_camera_roles,
    transition_session,
)
from app.modules.quizzes.models import Quiz

router = APIRouter(prefix="/media", tags=["proctoring-media"])


DbSession = Annotated[AsyncSession, Depends(get_db)]
TenantUser = Annotated[MediaPrincipal, Depends(require_tenant_user())]


def _fail(error: service.MediaError) -> HTTPException:
    return HTTPException(status_code=error.status_code, detail=error.code)


async def _set_ticket_context(db: AsyncSession, ticket: MediaTicket) -> None:
    await db.execute(text("SELECT set_current_tenant(:tid)"), {"tid": str(ticket.tenant_id)})
    await db.execute(
        text("SELECT set_config('app.user_id', :uid, true)"), {"uid": str(ticket.user_id)}
    )


async def _apply_accreditation(db: AsyncSession, *, session: ProctoringSession) -> None:
    """Release the attempt after the recording is confirmed.

    The submission stored the score but deliberately left the lesson, the
    assignment and the certificate gate untouched, because the recording had
    not been watched yet.
    """

    from app.modules.progress.service import update_lesson_progress
    from app.modules.quizzes.assignment_service import update_assignment_status
    from app.modules.quizzes.models import Quiz, QuizAttempt
    from app.modules.training_evidence.workflow import record_quiz_submission

    attempt = await db.scalar(select(QuizAttempt).where(
        QuizAttempt.id == session.quiz_attempt_id,
        QuizAttempt.tenant_id == session.tenant_id,
        QuizAttempt.user_id == session.user_id,
        QuizAttempt.quiz_id == session.quiz_id,
    ))
    quiz = await db.get(Quiz, session.quiz_id)
    student = await db.get(User, session.user_id)
    if attempt is None or quiz is None or student is None:
        raise service.MediaError("proctoring_attempt_not_submitted", status_code=409)
    await record_quiz_submission(db, user=student, attempt=attempt)
    if attempt.passed and quiz.lesson_id is not None:
        await update_lesson_progress(
            db,
            session.user_id,
            cast(uuid.UUID, quiz.lesson_id),
            session.tenant_id,
            completed=True,
        )
    await update_assignment_status(
        db,
        session.quiz_id,
        session.user_id,
        session.tenant_id,
        cast(int, attempt.score_percent),
        cast(bool, attempt.passed),
    )


async def _ticket(
    db: AsyncSession,
    token: str,
    *,
    role: str | None = None,
    session_id: uuid.UUID | None = None,
    generation: int | None = None,
) -> MediaTicket:
    try:
        ticket = verify_media_ticket(token, secret=get_settings().JWT_SECRET)
    except Exception as exc:  # noqa: BLE001 - mapped to a protocol error below
        raise HTTPException(status_code=401, detail="proctoring_ticket_invalid") from exc
    if role is not None and ticket.role != role:
        raise HTTPException(status_code=403, detail="proctoring_ticket_role_mismatch")
    if session_id is not None and ticket.session_id != session_id:
        raise HTTPException(status_code=403, detail="proctoring_ticket_session_mismatch")
    if generation is not None and ticket.generation != generation:
        raise HTTPException(status_code=403, detail="proctoring_ticket_generation_mismatch")
    await _set_ticket_context(db, ticket)
    if ticket.session_id is not None:
        binding = (
            await db.execute(
                select(ProctoringCameraBinding).where(
                    ProctoringCameraBinding.session_id == ticket.session_id,
                    ProctoringCameraBinding.role == ticket.role,
                    ProctoringCameraBinding.generation == ticket.generation,
                    ProctoringCameraBinding.token_sha256 == hashlib.sha256(token.encode()).hexdigest(),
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
    db: DbSession,
    user: TenantUser,
) -> PreparationOut:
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


@router.get("/preparations/{preparation_id}", response_model=PreparationStatusOut)
async def preparation_status(
    preparation_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
) -> PreparationStatusOut:
    """Tell the computer whether the phone has already delivered a trial segment."""

    try:
        preparation = await service.load_preparation(
            db, tenant_id=user.tenant_id, preparation_id=preparation_id
        )
        if preparation.user_id != user.id:
            raise HTTPException(
                status_code=404, detail="proctoring_preparation_not_found"
            )
        policy = await db.get(ProctoringPolicy, preparation.policy_id)
        roles = (
            tuple(role.value for role in required_camera_roles(policy.mode))
            if policy is not None
            else ("front",)
        )
        readiness = service.preparation_readiness(
            service.get_media_storage(),
            tenant_id=user.tenant_id,
            preparation_id=preparation_id,
            roles=roles,
        )
        return PreparationStatusOut(
            id=preparation.id,
            state=preparation.state,
            ready=readiness["ready"],
            roles=[PreparationRoleStatus(**item) for item in readiness["roles"]],
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.post("/preparations/{preparation_id}/tickets", response_model=TicketOut)
async def issue_preparation_ticket(
    preparation_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
    role: str = "side",
) -> TicketOut:
    """Ticket for the phone during the equipment check, before any session.

    It lives only as long as the preparation: the phone records its trial
    segment, and nothing is charged to the attempt quota yet.
    """

    try:
        preparation = await service.load_preparation(
            db, tenant_id=user.tenant_id, preparation_id=preparation_id
        )
        if preparation.user_id != user.id:
            raise HTTPException(
                status_code=404, detail="proctoring_preparation_not_found"
            )
        token = create_media_ticket(
            secret=get_settings().JWT_SECRET,
            tenant_id=preparation.tenant_id,
            user_id=preparation.user_id,
            role=role,
            generation=1,
            preparation_id=preparation.id,
        )
        return TicketOut(
            ticket=token,
            role=role,
            generation=1,
            expires_at=preparation.expires_at,
            prefix=f"prep/{preparation.tenant_id}/{preparation.id}/{role}",
        )
    except service.MediaError as error:
        raise _fail(error) from error


@router.get("/t/{ticket}/status")
async def phone_status(ticket: str, db: DbSession) -> dict[str, str | int | None]:
    """Tells the phone whether the attempt has started and where to record.

    Before the start the phone writes to the preparation. As soon as a session
    exists it must switch, otherwise its footage never reaches the recording.
    """

    actor = await _ticket(db, ticket, role="side", session_id=None)
    if actor.session_id is not None:
        active_session = await service.load_session(db, tenant_id=actor.tenant_id, session_id=actor.session_id)
        return {"session_id": str(active_session.id), "role": actor.role, "generation": actor.generation,
                "state": active_session.state, "ticket": None}
    session = (
        await db.execute(
            select(ProctoringSession)
            .where(
                ProctoringSession.preparation_id == actor.preparation_id,
                ProctoringSession.tenant_id == actor.tenant_id,
                ProctoringSession.user_id == actor.user_id,
            )
            .order_by(ProctoringSession.started_at.desc())
            .limit(1)
            .with_for_update()
        )
    ).scalar_one_or_none()
    if session is None:
        return {"session_id": None, "role": actor.role, "state": "preparing",
                "generation": actor.generation, "ticket": None}
    if session.state != SessionState.ACTIVE.value:
        return {"session_id": str(session.id), "role": actor.role, "state": session.state,
                "generation": actor.generation, "ticket": None}

    # The preparation ticket cannot post a session id, so the phone receives a
    # fresh session ticket together with the session it must switch to.
    generation = await service.next_generation(db, session_id=session.id, role=actor.role)
    ttl = service.recording_ticket_ttl(session)
    session_token = create_media_ticket(
        secret=get_settings().JWT_SECRET,
        tenant_id=session.tenant_id,
        user_id=session.user_id,
        role=actor.role,
        generation=generation,
        session_id=session.id,
        ttl_seconds=ttl,
    )
    await service.issue_ticket_binding(
        db, session=session, role=actor.role, token=session_token, generation=generation, ttl_seconds=ttl
    )
    return {
        "session_id": str(session.id),
        "role": actor.role,
        "ticket": session_token,
        "generation": generation,
        "state": session.state,
    }


@router.get("/quizzes/{quiz_id}/status", response_model=QuizProctoringOut)
async def quiz_proctoring_status(
    quiz_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
) -> QuizProctoringOut:
    """Report the active attempt's snapshot or the current policy for a new attempt."""
    session = (
        await db.execute(
            select(ProctoringSession)
            .where(
                ProctoringSession.tenant_id == user.tenant_id,
                ProctoringSession.user_id == user.id,
                ProctoringSession.quiz_id == quiz_id,
                ProctoringSession.state.in_(
                    [SessionState.ACTIVE.value, SessionState.FINALIZING.value]
                ),
            )
            .order_by(ProctoringSession.started_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    if session is not None:
        policy = await db.get(ProctoringPolicy, session.policy_id)
    else:
        policy = await service.current_recording_policy(db, tenant_id=user.tenant_id, quiz_id=quiz_id)
    if policy is None:
        return QuizProctoringOut(enabled=False, reason="no_policy")
    if policy.mode == "none":
        return QuizProctoringOut(enabled=False, reason="recording_off")

    preparation = (
        await db.execute(
            select(ProctoringPreparation)
            .where(
                ProctoringPreparation.tenant_id == user.tenant_id,
                ProctoringPreparation.user_id == user.id,
                ProctoringPreparation.quiz_id == quiz_id,
                ProctoringPreparation.policy_id == policy.id,
                ProctoringPreparation.state.in_(
                    [PreparationState.OPEN.value, PreparationState.READY.value]
                ),
                ProctoringPreparation.expires_at > datetime.now(UTC),
            )
            .order_by(ProctoringPreparation.created_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    return QuizProctoringOut(
        enabled=True,
        policy_id=policy.id,
        mode=policy.mode,
        camera_roles=[str(role) for role in (policy.required_camera_roles or [])]
        or [role.value for role in required_camera_roles(policy.mode)],
        retention_days=policy.retention_days,
        preparation_id=preparation.id if preparation is not None else None,
        session_id=session.id if session is not None else None,
        session_state=session.state if session is not None else None,
    )


@router.post("/sessions", response_model=SessionOut)
async def start_session(
    payload: SessionCreate,
    db: DbSession,
    user: TenantUser,
) -> SessionOut:
    """Start the attempt from a ready preparation.

    Quota debit and tenant flags belong to the proctoring service; this endpoint
    only owns the media side of the transition.
    """

    try:
        preparation = await service.load_preparation(
            db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id, lock=True
        )
        if preparation.user_id != user.id:
            raise service.MediaError("proctoring_preparation_not_found", status_code=404)
        policy = await db.get(ProctoringPolicy, preparation.policy_id)
        if policy is None or policy.tenant_id != user.tenant_id or policy.quiz_id != preparation.quiz_id:
            raise service.MediaError("proctoring_policy_not_found", status_code=404)
        readiness = service.preparation_readiness(
            service.get_media_storage(), tenant_id=user.tenant_id, preparation_id=preparation.id,
            roles=tuple(role.value for role in required_camera_roles(policy.mode)),
        )
        session = service.start_session_from_preparation(
            preparation=preparation, duration_minutes=payload.duration_minutes, cameras_ready=readiness["ready"],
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
    role: Literal["front", "side"],
    db: DbSession,
    user: TenantUser,
) -> TicketOut:
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id, lock=True)
        service.require_session_owner(session, user_id=user.id)
        ttl = service.recording_ticket_ttl(session)
        generation = await service.next_generation(db, session_id=session.id, role=role)
        token = create_media_ticket(
            secret=get_settings().JWT_SECRET,
            tenant_id=session.tenant_id,
            user_id=session.user_id,
            role=role,
            generation=generation,
            session_id=session.id,
            ttl_seconds=ttl,
        )
        binding = await service.issue_ticket_binding(
            db, session=session, role=role, token=token, generation=generation, ttl_seconds=ttl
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
    db: DbSession,
    user: TenantUser,
) -> PresignResponse:
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner(session, user_id=user.id)
            await service.require_active_binding(
                db, session_id=session.id, role=payload.role, generation=payload.generation
            )
        elif payload.preparation_id is not None:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        else:
            raise service.MediaError("proctoring_target_ambiguous", status_code=400)
        items, ttl = service.presign_upload_batch(
            service.get_media_storage(),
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
    db: DbSession,
    user: TenantUser,
) -> ConfirmResponse:
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner(session, user_id=user.id)
        elif payload.preparation_id is not None:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        else:
            raise service.MediaError("proctoring_target_ambiguous", status_code=400)
        result = await service.confirm_segment(
            db,
            service.get_media_storage(),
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
    db: DbSession,
    user: TenantUser,
) -> EventOut:
    try:
        session = None
        preparation = None
        if payload.session_id is not None:
            session = await service.load_session(
                db, tenant_id=user.tenant_id, session_id=payload.session_id
            )
            service.require_session_owner(session, user_id=user.id)
        elif payload.preparation_id is not None:
            preparation = await service.load_preparation(
                db, tenant_id=user.tenant_id, preparation_id=payload.preparation_id
            )
        else:
            raise service.MediaError("proctoring_target_ambiguous", status_code=400)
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
    db: DbSession,
    user: TenantUser,
) -> FinalizeResponse:
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id, lock=True)
        service.require_session_owner(session, user_id=user.id)
        return FinalizeResponse(**await service.finalize_session(db, session=session))
    except service.MediaError as error:
        raise _fail(error) from error


@router.get("/sessions/{session_id}/playback", response_model=PlaybackResponse)
async def playback(
    session_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
    role: str = "front",
) -> PlaybackResponse:
    try:
        session = await load_review_session(db, user, session_id, view_media=True)
        db.add(
            ProctoringReviewView(
                tenant_id=user.tenant_id,
                session_id=session.id,
                reviewer_id=user.id,
                media_role=role,
                viewed_at=datetime.now(UTC),
            )
        )
        await db.flush()
        result = await service.playback(
            db, service.get_media_storage(), tenant_id=user.tenant_id, session=session, role=role
        )
        return PlaybackResponse(**result)
    except service.MediaError as error:
        raise _fail(error) from error


@router.get("/sessions/{session_id}/health", response_model=HealthOut)
async def health(
    session_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
) -> HealthOut:
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        service.require_session_owner(session, user_id=user.id)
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
        assembled = service.get_media_storage().exists(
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




async def _require_quiz_policy_editor(
    db: AsyncSession, user: MediaPrincipal, quiz_id: uuid.UUID, *, lock: bool = False
) -> None:
    if not service.can_view(user.role, is_owner=False):
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
    query = select(Quiz.id).where(Quiz.id == quiz_id, Quiz.tenant_id == user.tenant_id)
    if lock:
        query = query.with_for_update()
    if await db.scalar(query) is None:
        raise HTTPException(status_code=404, detail="proctoring_quiz_not_found")


@router.get("/quizzes/{quiz_id}/policy", response_model=PolicyOut | None)
async def get_quiz_policy(
    quiz_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
) -> PolicyOut | None:
    """Latest recording policy of a quiz, or nothing when it has none."""

    await _require_quiz_policy_editor(db, user, quiz_id)
    policy = (
        await db.execute(
            select(ProctoringPolicy)
            .where(
                ProctoringPolicy.tenant_id == user.tenant_id,
                ProctoringPolicy.quiz_id == quiz_id,
            )
            .order_by(ProctoringPolicy.version.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if policy is None:
        return None
    return PolicyOut(
        quiz_id=policy.quiz_id,
        version=policy.version,
        mode=policy.mode,
        retention_days=policy.retention_days,
        notification_version=policy.notification_version,
        camera_roles=[str(role) for role in (policy.required_camera_roles or [])],
    )


@router.put("/quizzes/{quiz_id}/policy", response_model=PolicyOut)
async def put_quiz_policy(
    quiz_id: uuid.UUID,
    payload: PolicyIn,
    db: DbSession,
    user: TenantUser,
) -> PolicyOut:
    """Policies are immutable snapshots: a change inserts a new version.

    Existing attempts keep the conditions they started under; only attempts that
    have not begun pick up the new version.
    """

    await _require_quiz_policy_editor(db, user, quiz_id, lock=True)
    latest = (
        await db.execute(
            select(ProctoringPolicy)
            .where(
                ProctoringPolicy.tenant_id == user.tenant_id,
                ProctoringPolicy.quiz_id == quiz_id,
            )
            .order_by(ProctoringPolicy.version.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    version = (latest.version if latest is not None else 0) + 1
    roles = [role.value for role in required_camera_roles(payload.mode)]
    snapshot = {
        "quiz_id": str(quiz_id),
        "version": version,
        "mode": payload.mode,
        "roles": roles,
        "retention_days": payload.retention_days,
        "notification_version": payload.notification_version,
    }
    policy = ProctoringPolicy(
        tenant_id=user.tenant_id,
        quiz_id=quiz_id,
        version=version,
        mode=payload.mode,
        required_camera_roles=roles,
        retention_days=payload.retention_days,
        notification_version=payload.notification_version,
        created_by=user.id,
        fingerprint=hashlib.sha256(
            json.dumps(snapshot, sort_keys=True).encode()
        ).hexdigest(),
    )
    db.add(policy)
    await db.flush()
    return PolicyOut(
        quiz_id=policy.quiz_id,
        version=policy.version,
        mode=policy.mode,
        retention_days=policy.retention_days,
        notification_version=policy.notification_version,
        camera_roles=roles,
    )


@router.get("/review/queue", response_model=list[ReviewQueueItem])
async def review_queue(
    db: DbSession,
    user: TenantUser,
    limit: int = 50,
) -> list[ReviewQueueItem]:
    """Recordings that are finished but have no reviewer decision yet."""

    grant = await require_review_scope(db, user)
    bounded = max(1, min(int(limit), 100))
    rows = (
        await db.execute(
            select(
                ProctoringSession,
                Quiz.title,
                User.first_name,
                User.last_name,
            )
            .join(Quiz, Quiz.id == ProctoringSession.quiz_id)
            .join(User, User.id == ProctoringSession.user_id)
            .outerjoin(
                ProctoringReview, ProctoringReview.session_id == ProctoringSession.id
            )
            .where(
                ProctoringSession.tenant_id == user.tenant_id,
                grant.session_filter(),
                ProctoringSession.quiz_attempt_id.is_not(None),
                ProctoringSession.state.in_(
                    [SessionState.FINALIZING.value, SessionState.COMPLETED.value]
                ),
                ProctoringReview.id.is_(None),
            )
            .order_by(ProctoringSession.started_at.desc())
            .limit(bounded)
        )
    ).all()
    return [
        ReviewQueueItem(
            session_id=session.id,
            quiz_id=session.quiz_id,
            quiz_title=title,
            student_name=" ".join(part for part in (first, last) if part) or None,
            state=session.state,
            started_at=session.started_at,
            finalized_at=session.finalized_at,
            gap_seconds=session.gap_seconds or 0,
        )
        for session, title, first, last in rows
    ]


@router.post("/sessions/{session_id}/review", response_model=ReviewOut)
async def review_session(
    session_id: uuid.UUID,
    payload: ReviewIn,
    db: DbSession,
    user: TenantUser,
) -> ReviewOut:
    """Append a reviewer decision and move the recording to its final state."""

    try:
        session = await load_review_session(db, user, session_id, lock=True)
        if session.quiz_attempt_id is None:
            raise service.MediaError("proctoring_attempt_not_submitted", status_code=409)
        if payload.decision != "confirmed" and len((payload.reason or "").strip()) < 3:
            raise service.MediaError("proctoring_review_reason_required", status_code=400)
        prior = await db.scalar(
            select(ProctoringReview)
            .where(
                ProctoringReview.tenant_id == user.tenant_id,
                ProctoringReview.session_id == session.id,
            )
            .order_by(ProctoringReview.created_at.desc(), ProctoringReview.id.desc())
            .limit(1)
        )
        if prior is not None:
            if (prior.reviewer_id, prior.decision, prior.reason) != (user.id, payload.decision, payload.reason):
                raise service.MediaError("proctoring_review_already_recorded", status_code=409)
            return ReviewOut(
                session_id=session.id, decision=prior.decision, state=session.state, created_at=prior.created_at
            )
        if session.state not in (
            SessionState.FINALIZING.value,
            SessionState.COMPLETED.value,
        ):
            raise service.MediaError(
                "proctoring_session_not_reviewable", status_code=409
            )
        outcome = await db.get(ProctoringAttemptOutcome, session.quiz_attempt_id)
        if outcome is None or outcome.tenant_id != session.tenant_id or outcome.status != "pending":
            raise service.MediaError("proctoring_attempt_not_pending", status_code=409)
        outcome.status = payload.decision
        target = service.review_target_state(payload.decision)
        if session.state == SessionState.FINALIZING.value:
            session.state = transition_session(session.state, target).value
        review = ProctoringReview(
            tenant_id=user.tenant_id,
            session_id=session.id,
            reviewer_id=user.id,
            decision=payload.decision,
            reason=payload.reason,
            created_at=datetime.now(UTC),
        )
        db.add(review)
        await db.flush()
        if payload.decision == "confirmed":
            await _apply_accreditation(db, session=session)
        return ReviewOut(
            session_id=session.id,
            decision=review.decision,
            state=session.state,
            created_at=review.created_at,
        )
    except ProctoringTransitionError as error:
        raise HTTPException(
            status_code=409, detail="proctoring_session_not_reviewable"
        ) from error
    except service.MediaError as error:
        raise _fail(error) from error


@router.delete("/sessions/{session_id}")
async def delete_media(
    session_id: uuid.UUID,
    db: DbSession,
    user: TenantUser,
) -> dict[str, bool | int]:
    if user.role != "superadmin":
        raise HTTPException(status_code=403, detail="proctoring_media_delete_forbidden")
    try:
        session = await service.load_session(db, tenant_id=user.tenant_id, session_id=session_id)
        deleted = await service.delete_session_media(
            db, service.get_media_storage(), tenant_id=user.tenant_id, session=session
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
    db: DbSession,
) -> PresignResponse:
    actor = await _ticket(db, ticket, role=payload.role, session_id=payload.session_id, generation=payload.generation)
    try:
        if actor.session_id is not None:
            await service.require_active_binding(
                db,
                session_id=actor.session_id,
                role=payload.role,
                generation=payload.generation,
            )
        items, ttl = service.presign_upload_batch(
            service.get_media_storage(),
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
    db: DbSession,
) -> ConfirmResponse:
    actor = await _ticket(db, ticket, role=payload.role, session_id=payload.session_id, generation=payload.generation)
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
            service.get_media_storage(),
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
    db: DbSession,
) -> EventOut:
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
