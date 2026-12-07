"""Media endpoints: preparations, sessions, segment intake, playback, deletion.

Authenticated routes serve the participant's computer and the reviewer. Ticket
routes serve the phone, which has no Kamilya session: the ticket is verified and
the tenant/user context is restored from its claims before any query runs.
"""

from __future__ import annotations

import hashlib
import json
import logging
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_tenant_user
from app.core.config import get_settings
from app.core.db import get_db
from app.core.storage import get_storage
from app.models.tenant_settings import TenantSettings
from app.models.users import User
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

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/media", tags=["proctoring-media"])


def _fail(error: service.MediaError) -> HTTPException:
    return HTTPException(status_code=error.status_code, detail=error.code)


async def _set_ticket_context(db: AsyncSession, ticket: MediaTicket) -> None:
    await db.execute(text("SELECT set_current_tenant(:tid)"), {"tid": str(ticket.tenant_id)})
    await db.execute(
        text("SELECT set_config('app.user_id', :uid, true)"), {"uid": str(ticket.user_id)}
    )


async def _set_reviewer_context(db: AsyncSession, user) -> None:
    """Expose the reviewer identity to the session RLS policies for this request.

    Role checks happen in Python first; the database policy needs the same
    identity to decide which rows of another user's session are readable.
    """

    await db.execute(
        text("SELECT set_config('app.user_id', :uid, true)"), {"uid": str(user.id)}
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

    if session.quiz_attempt_id is None:
        return
    attempt = await db.get(QuizAttempt, session.quiz_attempt_id)
    quiz = await db.get(Quiz, session.quiz_id)
    if attempt is None or quiz is None or quiz.lesson_id is None:
        return
    if attempt.passed:
        from app.models.users import User
        from app.modules.training_evidence.workflow import record_quiz_submission

        student = await db.get(User, session.user_id)
        if student is not None:
            await record_quiz_submission(db, user=student, attempt=attempt)
        await update_lesson_progress(
            db,
            session.user_id,
            quiz.lesson_id,
            session.tenant_id,
            completed=True,
        )
    try:
        await update_assignment_status(
            db,
            session.quiz_id,
            session.user_id,
            session.tenant_id,
            attempt.score_percent,
            attempt.passed,
        )
    except Exception:  # noqa: BLE001 - an assignment update must not undo a decision
        logger.warning("assignment status was not updated for session %s", session.id)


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


@router.get("/preparations/{preparation_id}", response_model=PreparationStatusOut)
async def preparation_status(
    preparation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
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
            get_storage(),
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
    role: str = "side",
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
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
async def phone_status(ticket: str, db: AsyncSession = Depends(get_db)):  # noqa: B008
    """Tells the phone whether the attempt has started and where to record.

    Before the start the phone writes to the preparation. As soon as a session
    exists it must switch, otherwise its footage never reaches the recording.
    """

    actor = await _ticket(db, ticket, role="side", session_id=None)
    if actor.session_id is not None:
        return {"session_id": str(actor.session_id), "role": actor.role}
    session = (
        await db.execute(
            select(ProctoringSession)
            .where(
                ProctoringSession.preparation_id == actor.preparation_id,
                ProctoringSession.state.in_(
                    [SessionState.ACTIVE.value, SessionState.FINALIZING.value]
                ),
            )
            .order_by(ProctoringSession.started_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if session is None:
        return {"session_id": None, "role": actor.role, "ticket": None}

    # The preparation ticket cannot post a session id, so the phone receives a
    # fresh session ticket together with the session it must switch to.
    generation = await service.next_generation(db, session_id=session.id, role=actor.role)
    session_token = create_media_ticket(
        secret=get_settings().JWT_SECRET,
        tenant_id=session.tenant_id,
        user_id=session.user_id,
        role=actor.role,
        generation=generation,
        session_id=session.id,
    )
    await service.issue_ticket_binding(
        db, session=session, role=actor.role, token=session_token, generation=generation
    )
    return {
        "session_id": str(session.id),
        "role": actor.role,
        "ticket": session_token,
    }


@router.get("/quizzes/{quiz_id}/status", response_model=QuizProctoringOut)
async def quiz_proctoring_status(
    quiz_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
    """Whether this quiz is recorded for this user and what to do next.

    The tenant switch is checked first: with it off nothing else matters and the
    quiz page renders exactly as before proctoring existed.
    """

    settings_row = await db.get(TenantSettings, user.tenant_id)
    if settings_row is None or not settings_row.proctoring_camera_enabled:
        return QuizProctoringOut(enabled=False, reason="tenant_switch_off")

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
        return QuizProctoringOut(enabled=False, reason="no_policy")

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

    preparation = (
        await db.execute(
            select(ProctoringPreparation)
            .where(
                ProctoringPreparation.tenant_id == user.tenant_id,
                ProctoringPreparation.user_id == user.id,
                ProctoringPreparation.quiz_id == quiz_id,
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

            for camera in ("front", "side"):
                assemble_track_task.delay(str(session.id), str(session.tenant_id), camera)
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
        if session.user_id != user.id:
            await _set_reviewer_context(db, user)
            # A reviewer opening the recording is an auditable event: the
            # decision must rest on a view that was actually recorded.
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




@router.get("/quizzes/{quiz_id}/policy", response_model=PolicyOut | None)
async def get_quiz_policy(
    quiz_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
    """Latest recording policy of a quiz, or nothing when it has none."""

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
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
    """Policies are immutable snapshots: a change inserts a new version.

    Existing attempts keep the conditions they started under; only attempts that
    have not begun pick up the new version.
    """

    if not service.can_view(user.role, is_owner=False):
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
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
    )@router.get("/review/queue", response_model=list[ReviewQueueItem])
async def review_queue(
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
    limit: int = 50,
):
    """Recordings that are finished but have no reviewer decision yet."""

    if not service.can_view(user.role, is_owner=False):
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
    await _set_reviewer_context(db, user)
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
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user=Depends(require_tenant_user()),  # noqa: B008
):
    """Append a reviewer decision and move the recording to its final state."""

    if not service.can_view(user.role, is_owner=False):
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
    await _set_reviewer_context(db, user)
    try:
        session = await service.load_session(
            db, tenant_id=user.tenant_id, session_id=session_id
        )
        if session.state not in (
            SessionState.FINALIZING.value,
            SessionState.COMPLETED.value,
        ):
            raise service.MediaError(
                "proctoring_session_not_reviewable", status_code=409
            )
        target = service.review_target_state(payload.decision)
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
