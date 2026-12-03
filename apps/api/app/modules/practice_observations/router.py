"""Methodologist creation and observer-only submission API."""

from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import ColumnElement, and_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core.auth import require_role
from app.core.db import get_db
from app.models.users import User
from app.modules.audit.service import log_action
from app.modules.practice_observations.models import PracticeObservation
from app.modules.practice_observations.schemas import (
    EnrollmentObservations,
    ObservationCreate,
    ObservationResponse,
    ObservationSubmit,
)
from app.modules.practice_observations.service import (
    create_observation,
    enrollment_for_methodologist,
    observer_options,
    serialize,
    submit_observation,
    suggestions_for_enrollment,
)

router = APIRouter(prefix="/practice-observations", tags=["practice observations"])
Db = Annotated[AsyncSession, Depends(get_db)]
Methodologist = Annotated[User, Depends(require_role("methodologist", "superadmin"))]


async def _observer_account(user: Annotated[User, Depends(require_role("student"))]) -> User:
    # A personal course link is scoped to its enrollment and cannot authorize
    # reading or submitting observations about other employees.
    if getattr(user, "assignment_access_enrollment_id", None) is not None:
        raise HTTPException(status_code=403, detail="practice_observation_employee_account_required")
    return user


Student = Annotated[User, Depends(_observer_account)]


async def _manager_context(db: Db) -> None:
    await db.execute(text("SELECT set_config('app.practice_manager', 'true', true)"))


async def _responses(db: Db, *, condition: ColumnElement[bool]) -> list[ObservationResponse]:
    observer, learner = aliased(User), aliased(User)
    rows = (await db.execute(select(PracticeObservation, observer.first_name, observer.last_name, learner.first_name, learner.last_name)
        .outerjoin(observer, and_(observer.id == PracticeObservation.observer_id, observer.tenant_id == PracticeObservation.tenant_id))
        .outerjoin(learner, and_(learner.id == PracticeObservation.learner_id, learner.tenant_id == PracticeObservation.tenant_id))
        .where(condition).order_by(PracticeObservation.created_at.desc()))).all()
    return [serialize(item, observer_name=f"{ofirst or ''} {olast or ''}".strip() or None, learner_name=f"{lfirst or ''} {llast or ''}".strip() or None)
            for item, ofirst, olast, lfirst, llast in rows]


@router.get("/enrollments/{enrollment_id}", response_model=EnrollmentObservations)
async def list_enrollment_observations(enrollment_id: UUID, db: Db, user: Methodologist) -> EnrollmentObservations:
    await _manager_context(db)
    tenant_id = cast(UUID, user.tenant_id)
    enrollment = await enrollment_for_methodologist(db, enrollment_id=enrollment_id, tenant_id=tenant_id)
    return EnrollmentObservations(
        observers=await observer_options(db, tenant_id=tenant_id),
        suggestions=await suggestions_for_enrollment(db, enrollment=enrollment, tenant_id=tenant_id),
        items=await _responses(db, condition=and_(PracticeObservation.tenant_id == tenant_id, PracticeObservation.enrollment_id == enrollment_id)),
    )


@router.post("/enrollments/{enrollment_id}", response_model=ObservationResponse, status_code=201)
async def create_enrollment_observation(enrollment_id: UUID, payload: ObservationCreate, db: Db, user: Methodologist) -> ObservationResponse:
    await _manager_context(db)
    tenant_id = cast(UUID, user.tenant_id)
    user_id = cast(UUID, user.id)
    enrollment = await enrollment_for_methodologist(db, enrollment_id=enrollment_id, tenant_id=tenant_id)
    observation = await create_observation(db, enrollment=enrollment, tenant_id=tenant_id, created_by=user_id, payload=payload)
    await log_action(db, tenant_id, "practice_observation.created", "practice_observation", cast(UUID, observation.id), user_id, {"enrollment_id": str(enrollment.id), "observer_id": str(observation.observer_id)})
    return serialize(observation)


@router.get("/mine", response_model=list[ObservationResponse])
async def my_observations(db: Db, user: Student) -> list[ObservationResponse]:
    return await _responses(db, condition=and_(PracticeObservation.tenant_id == cast(UUID, user.tenant_id), PracticeObservation.observer_id == cast(UUID, user.id)))


@router.post("/{observation_id}/submit", response_model=ObservationResponse)
async def submit_assigned_observation(observation_id: UUID, payload: ObservationSubmit, db: Db, user: Student) -> ObservationResponse:
    tenant_id = cast(UUID, user.tenant_id)
    user_id = cast(UUID, user.id)
    observation = await submit_observation(db, observation_id=observation_id, tenant_id=tenant_id, observer_id=user_id, payload=payload)
    await log_action(db, tenant_id, "practice_observation.submitted", "practice_observation", cast(UUID, observation.id), user_id, {"enrollment_id": str(observation.enrollment_id)})
    return serialize(observation)
