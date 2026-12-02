from __future__ import annotations

from typing import Annotated, Literal, cast
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role
from app.core.db import get_db
from app.models.users import User
from app.modules.learning_actions.schemas import (
    CompletedEnrollmentActionsPage,
    EnrollmentLearningPlan,
    EnrollmentLearningPlanCreate,
    LearningActionClose,
    LearningActionCreate,
    LearningActionList,
    LearningActionRecord,
    OpenEnrollmentAction,
)
from app.modules.learning_actions.service import (
    LearningActionConflictError,
    LearningActionNotFoundError,
    close_learning_action,
    create_learning_action,
    get_enrollment_learning_plan,
    list_completed_enrollment_actions,
    list_learning_actions,
    list_open_enrollment_actions,
)
from app.modules.training_responsibility import resolve_reporting_scope
from app.modules.training_responsibility.policy import ReportingScopeMode

router = APIRouter(prefix="/admin/learning-actions", tags=["learning-actions"])
DbSession = Annotated[AsyncSession, Depends(get_db)]
Methodologist = Annotated[User, Depends(require_role("methodologist"))]


def _tenant_id_or_403(user: User) -> UUID:
    if user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Learning actions requires a tenant context")
    return UUID(str(user.tenant_id))


async def _responsible_user_ids(db: AsyncSession, tenant_id: UUID, user: User) -> frozenset[UUID] | None:
    scope = await resolve_reporting_scope(db, tenant_id, user_id=cast(UUID, user.id), role=cast(str, user.role))
    return scope.user_ids if scope.mode is ReportingScopeMode.RESTRICTED else None


def _service_error(exc: Exception) -> HTTPException:
    if isinstance(exc, LearningActionNotFoundError):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning action resource not found")
    if isinstance(exc, LearningActionConflictError):
        detail = {"code": exc.code, "message": str(exc)} if exc.code else str(exc)
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("", response_model=LearningActionList)
async def get_learning_actions(
    response: Response,
    db: DbSession,
    user: Methodologist,
    course_id: UUID | None = None,
    user_id: UUID | None = None,
    enrollment_id: UUID | None = None,
    status_filter: Annotated[Literal["open", "completed", "cancelled"], Query(alias="status")] = "open",
) -> LearningActionList:
    response.headers["Cache-Control"] = "no-store"
    tenant_id = _tenant_id_or_403(user)
    responsible_ids = (
        await _responsible_user_ids(db, tenant_id, user)
        if user_id is not None or enrollment_id is not None else None
    )
    try:
        return await list_learning_actions(
            db, tenant_id=tenant_id, course_id=course_id, status=status_filter,
            user_id=user_id, enrollment_id=enrollment_id, responsible_user_ids=responsible_ids,
        )
    except (LearningActionNotFoundError, LearningActionConflictError) as exc:
        raise _service_error(exc) from exc


@router.get("/enrollments/{enrollment_id}/open", response_model=list[OpenEnrollmentAction])
async def get_open_enrollment_actions(
    response: Response, db: DbSession, user: Methodologist, enrollment_id: UUID
) -> list[OpenEnrollmentAction]:
    response.headers["Cache-Control"] = "no-store"
    tenant_id = _tenant_id_or_403(user)
    try:
        return await list_open_enrollment_actions(
            db, tenant_id=tenant_id, enrollment_id=enrollment_id,
            responsible_user_ids=await _responsible_user_ids(db, tenant_id, user),
        )
    except LearningActionNotFoundError as exc:
        raise _service_error(exc) from exc


@router.post("/enrollments/{enrollment_id}/{action_id}/close", status_code=status.HTTP_204_NO_CONTENT)
async def post_close_enrollment_action(
    body: LearningActionClose, db: DbSession, user: Methodologist, enrollment_id: UUID, action_id: UUID
) -> Response:
    tenant_id = _tenant_id_or_403(user)
    try:
        await close_learning_action(
            db,
            tenant_id=tenant_id,
            actor_id=None if getattr(user, "is_impersonating", False) else UUID(str(user.id)),
            action_id=action_id,
            resolution=body.resolution,
            note=body.note,
            enrollment_id=enrollment_id,
            responsible_user_ids=await _responsible_user_ids(db, tenant_id, user),
        )
    except (LearningActionNotFoundError, LearningActionConflictError) as exc:
        raise _service_error(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers={"Cache-Control": "no-store"})


@router.get("/enrollments/{enrollment_id}/plan", response_model=EnrollmentLearningPlan)
async def get_enrollment_plan(
    response: Response, db: DbSession, user: Methodologist, enrollment_id: UUID
) -> EnrollmentLearningPlan:
    response.headers["Cache-Control"] = "no-store"
    tenant_id = _tenant_id_or_403(user)
    try:
        return await get_enrollment_learning_plan(
            db, tenant_id=tenant_id, enrollment_id=enrollment_id,
            responsible_user_ids=await _responsible_user_ids(db, tenant_id, user),
        )
    except LearningActionNotFoundError as exc:
        raise _service_error(exc) from exc


@router.post("/enrollments/{enrollment_id}/plan", response_model=LearningActionRecord, status_code=status.HTTP_201_CREATED)
async def post_enrollment_plan(
    body: EnrollmentLearningPlanCreate, response: Response, db: DbSession, user: Methodologist, enrollment_id: UUID
) -> LearningActionRecord:
    response.headers["Cache-Control"] = "no-store"
    tenant_id = _tenant_id_or_403(user)
    try:
        return await create_learning_action(
            db,
            tenant_id=tenant_id,
            actor_id=None if getattr(user, "is_impersonating", False) else UUID(str(user.id)),
            body=LearningActionCreate(
                target_type="enrollment", enrollment_id=enrollment_id, issue_type=body.expected_issue_type,
                action_type=body.action_type, due_at=body.due_at, comment=body.comment,
            ),
            responsible_user_ids=await _responsible_user_ids(db, tenant_id, user),
        )
    except (LearningActionNotFoundError, LearningActionConflictError) as exc:
        raise _service_error(exc) from exc


@router.get("/enrollments/{enrollment_id}/completed", response_model=CompletedEnrollmentActionsPage)
async def get_completed_enrollment_actions(
    response: Response,
    db: DbSession,
    user: Methodologist,
    enrollment_id: UUID,
    cursor: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    include_cancelled: bool = False,
) -> CompletedEnrollmentActionsPage:
    response.headers["Cache-Control"] = "no-store"
    tenant_id = _tenant_id_or_403(user)
    try:
        return await list_completed_enrollment_actions(
            db,
            tenant_id=tenant_id,
            enrollment_id=enrollment_id,
            responsible_user_ids=await _responsible_user_ids(db, tenant_id, user),
            cursor=cursor,
            limit=limit,
            include_cancelled=include_cancelled,
        )
    except LearningActionNotFoundError as exc:
        raise _service_error(exc) from exc


@router.post("", response_model=LearningActionRecord, status_code=status.HTTP_201_CREATED)
async def post_learning_action(
    body: LearningActionCreate,
    response: Response,
    db: DbSession,
    user: Methodologist,
) -> LearningActionRecord:
    response.headers["Cache-Control"] = "no-store"
    try:
        return await create_learning_action(
            db,
            tenant_id=_tenant_id_or_403(user),
            actor_id=None if getattr(user, "is_impersonating", False) else UUID(str(user.id)),
            body=body,
        )
    except (LearningActionNotFoundError, LearningActionConflictError) as exc:
        raise _service_error(exc) from exc


@router.post("/{action_id}/close", response_model=LearningActionRecord)
async def post_close_learning_action(
    action_id: UUID,
    body: LearningActionClose,
    response: Response,
    db: DbSession,
    user: Methodologist,
) -> LearningActionRecord:
    response.headers["Cache-Control"] = "no-store"
    try:
        return await close_learning_action(
            db,
            tenant_id=_tenant_id_or_403(user),
            actor_id=None if getattr(user, "is_impersonating", False) else UUID(str(user.id)),
            action_id=action_id,
            resolution=body.resolution,
            note=body.note,
        )
    except (LearningActionNotFoundError, LearningActionConflictError) as exc:
        raise _service_error(exc) from exc
