"""Assignment-scoped access for reviewers using the existing active roles."""

from typing import Protocol
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel, Field, StrictBool, ValidationError
from sqlalchemy import ColumnElement, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant_settings import TenantSettings
from app.modules.proctoring.models import ProctoringSession


class MediaPrincipal(Protocol):
    @property
    def id(self) -> UUID: ...

    @property
    def tenant_id(self) -> UUID: ...

    @property
    def role(self) -> str: ...


class ReviewGrant(BaseModel):
    assignment_ids: list[UUID] = Field(default_factory=list)
    enrollment_ids: list[UUID] = Field(default_factory=list)
    view_media: StrictBool = False

    def session_filter(self) -> ColumnElement[bool]:
        return or_(
            ProctoringSession.assignment_id.in_(self.assignment_ids),
            ProctoringSession.enrollment_id.in_(self.enrollment_ids),
        )


async def require_review_scope(
    db: AsyncSession, user: MediaPrincipal, *, view_media: bool = False
) -> ReviewGrant:
    if user.role not in ("admin", "methodologist"):
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
    settings = await db.scalar(select(TenantSettings).where(TenantSettings.tenant_id == user.tenant_id))
    configured = settings.proctoring_review_grants if settings else {}
    if not isinstance(configured, dict):
        raise HTTPException(status_code=403, detail="proctoring_review_scope_invalid")
    try:
        grant = ReviewGrant.model_validate(configured.get(str(user.id), {}))
    except ValidationError as error:
        raise HTTPException(status_code=403, detail="proctoring_review_scope_invalid") from error
    if not grant.assignment_ids and not grant.enrollment_ids:
        raise HTTPException(status_code=403, detail="proctoring_not_reviewer")
    if view_media and not grant.view_media:
        raise HTTPException(status_code=403, detail="proctoring_media_access_denied")
    await db.execute(
        text(
            "SELECT set_config('app.proctoring_reviewer', 'true', true), "
            "set_config('app.proctoring_assignments', :assignments, true), "
            "set_config('app.proctoring_enrollments', :enrollments, true), "
            "set_config('app.proctoring_view_media', :view_media, true)"
        ),
        {
            "assignments": ",".join(map(str, grant.assignment_ids)),
            "enrollments": ",".join(map(str, grant.enrollment_ids)),
            "view_media": "true" if view_media else "false",
        },
    )
    return grant


async def load_review_session(
    db: AsyncSession, user: MediaPrincipal, session_id: UUID, *, view_media: bool = False, lock: bool = False
) -> ProctoringSession:
    grant = await require_review_scope(db, user, view_media=view_media)
    query = select(ProctoringSession).where(
        ProctoringSession.tenant_id == user.tenant_id,
        ProctoringSession.id == session_id,
        grant.session_filter(),
    )
    if lock:
        query = query.with_for_update()
    session = await db.scalar(query)
    if session is None:
        raise HTTPException(status_code=404, detail="proctoring_session_not_found")
    return session
