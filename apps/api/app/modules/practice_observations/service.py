from __future__ import annotations

import re
from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enrollment import Enrollment
from app.models.users import User
from app.modules.courses.release_models import ContentRelease
from app.modules.practice_observations.models import PracticeObservation
from app.modules.practice_observations.schemas import (
    ChecklistResult,
    ObservationCreate,
    ObservationResponse,
    ObservationSubmit,
    ObserverOption,
)

_NUMBERED_STEP = re.compile(r"^\s*\d{1,3}[.)]\s+(.{1,500}?)\s*$")


async def enrollment_for_methodologist(db: AsyncSession, *, enrollment_id: UUID, tenant_id: UUID) -> Enrollment:
    enrollment = (await db.execute(select(Enrollment).where(Enrollment.id == enrollment_id, Enrollment.tenant_id == tenant_id))).scalar_one_or_none()
    if enrollment is None:
        raise HTTPException(status_code=404, detail="practice_observation_enrollment_not_found")
    return enrollment


async def observer_options(db: AsyncSession, *, tenant_id: UUID) -> list[ObserverOption]:
    rows = (await db.execute(select(User).where(User.tenant_id == tenant_id, User.role == "student", User.is_active.is_(True), User.status == "active").order_by(User.last_name, User.first_name))).scalars()
    return [ObserverOption(id=user.id, full_name=f"{user.first_name} {user.last_name}".strip()) for user in rows]


def checklist_suggestions(snapshot: object) -> list[dict[str, str]]:
    """Project only explicit numbered learner-visible steps, preserving their text verbatim."""
    if not isinstance(snapshot, dict):
        return []
    suggestions: list[dict[str, str]] = []
    for module in snapshot.get("modules", []):
        if not isinstance(module, dict):
            continue
        for lesson in module.get("lessons", []):
            if not isinstance(lesson, dict):
                continue
            texts = [lesson.get("content")]
            texts.extend(block.get("content") for block in lesson.get("content_blocks", []) if isinstance(block, dict))
            for text in texts:
                if not isinstance(text, str):
                    continue
                for line in text.splitlines():
                    match = _NUMBERED_STEP.match(line)
                    if match:
                        suggestions.append({"key": f"step-{len(suggestions) + 1}", "label": match.group(1)})
                        if len(suggestions) == 30:
                            return suggestions
    return suggestions


async def suggestions_for_enrollment(db: AsyncSession, *, enrollment: Enrollment, tenant_id: UUID) -> list[dict[str, str]]:
    if enrollment.content_release_id is None:
        return []
    snapshot = await db.scalar(select(ContentRelease.snapshot).where(
        ContentRelease.id == enrollment.content_release_id,
        ContentRelease.course_id == enrollment.course_id,
        ContentRelease.tenant_id == tenant_id,
    ))
    return checklist_suggestions(snapshot)


def serialize(observation: PracticeObservation, *, observer_name: str | None = None, learner_name: str | None = None) -> ObservationResponse:
    return ObservationResponse(
        id=observation.id, enrollment_id=observation.enrollment_id, learner_id=observation.learner_id,
        observer_id=observation.observer_id, observer_name=observer_name, learner_name=learner_name,
        title=observation.title, checklist=observation.checklist_snapshot, results=observation.result_snapshot,
        note=observation.observer_note, created_at=observation.created_at, submitted_at=observation.submitted_at,
    )


async def create_observation(db: AsyncSession, *, enrollment: Enrollment, tenant_id: UUID, created_by: UUID, payload: ObservationCreate) -> PracticeObservation:
    if enrollment.status not in {"enrolled", "in_progress", "completed"}:
        raise HTTPException(status_code=409, detail="practice_observation_enrollment_inactive")
    if payload.observer_id == enrollment.user_id:
        raise HTTPException(status_code=422, detail="practice_observation_self_observer_forbidden")
    observer = (await db.execute(select(User).where(User.id == payload.observer_id, User.tenant_id == tenant_id, User.role == "student", User.is_active.is_(True), User.status == "active"))).scalar_one_or_none()
    if observer is None:
        raise HTTPException(status_code=422, detail="practice_observation_observer_not_available")
    observation = PracticeObservation(tenant_id=tenant_id, enrollment_id=enrollment.id, learner_id=enrollment.user_id,
        observer_id=observer.id, created_by_user_id=created_by, title=payload.title, checklist_snapshot=[item.model_dump() for item in payload.checklist])
    db.add(observation)
    await db.flush()
    await db.refresh(observation)
    return observation


async def submit_observation(db: AsyncSession, *, observation_id: UUID, tenant_id: UUID, observer_id: UUID, payload: ObservationSubmit) -> PracticeObservation:
    observation = (await db.execute(select(PracticeObservation).where(PracticeObservation.id == observation_id, PracticeObservation.tenant_id == tenant_id, PracticeObservation.observer_id == observer_id).with_for_update())).scalar_one_or_none()
    if observation is None:
        raise HTTPException(status_code=404, detail="practice_observation_not_found")
    if observation.submitted_at is not None:
        raise HTTPException(status_code=409, detail="practice_observation_already_submitted")
    expected = {item["key"] for item in observation.checklist_snapshot}
    actual = {item.key for item in payload.results}
    if actual != expected or len(actual) != len(payload.results):
        raise HTTPException(status_code=422, detail="practice_observation_results_must_match_checklist")
    observation.result_snapshot = [ChecklistResult.model_validate(item).model_dump() for item in payload.results]
    observation.observer_note = payload.note.strip() if payload.note else None
    observation.submitted_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(observation)
    return observation
