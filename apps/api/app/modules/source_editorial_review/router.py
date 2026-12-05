"""Methodologist routes for the document's only editorial review."""

from typing import Annotated, Any, cast
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import decode_token, get_current_active_user, get_current_user, require_role, security
from app.core.config import get_settings
from app.core.db import async_session_factory, get_db
from app.core.operation_log import operation_event, uuid_label
from app.models.users import User
from app.modules.source_editorial_review.domain import ReviewCommand, ReviewConflictError
from app.modules.source_editorial_review.service import (
    apply_command,
    history,
    owned_document,
    read_approval,
    read_state,
    review_enabled,
    review_queue,
    review_view,
    statuses_with_revisions,
)
from app.modules.source_editorial_review.status_stream import (
    ReviewStatusSnapshot,
    SourceReviewStatusUpdates,
    review_status_snapshot,
    source_review_events,
)

router = APIRouter()
# Streaming authorization owns a short session per snapshot. Mount separately
# from the document router, whose request session would live for the stream.
stream_router = APIRouter(prefix="/documents", tags=["documents"])
methodologist = require_role("methodologist")
Actor = Annotated[User, Depends(methodologist)]
Database = Annotated[AsyncSession, Depends(get_db)]


@router.get("/editorial-review/status")
async def source_review_status(db: Database, user: Actor, document_ids: Annotated[list[UUID], Query(max_length=5)]) -> dict[str, Any]:
    enabled = review_enabled()
    documents, revisions = (
        await statuses_with_revisions(db, UUID(str(user.tenant_id)), document_ids) if enabled else ({}, {})
    )
    return {"required": enabled, "documents": documents, "revisions": revisions}


@router.get("/editorial-review/queue")
async def list_review_queue(
    db: Database, user: Actor,
    offset: Annotated[int, Query(ge=0, le=100000)] = 0,
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
) -> dict[str, Any]:
    if not review_enabled():
        return {"items": [], "next_offset": None}
    return await review_queue(db, UUID(str(user.tenant_id)), offset, limit)


def _require_enabled() -> None:
    if not review_enabled():
        raise HTTPException(status_code=404, detail="Source review is disabled")


def _conflict(error: ReviewConflictError) -> HTTPException:
    return HTTPException(status_code=409, detail={"code": str(error)})


@router.get("/{doc_id}/editorial-review")
async def get_review(doc_id: UUID, db: Database, user: Actor) -> dict[str, Any]:
    _require_enabled()
    tenant = UUID(str(user.tenant_id))
    doc = await owned_document(db, tenant, doc_id)
    rows = await history(db, tenant, doc_id)
    try:
        return review_view(doc, rows, read_state(rows, doc.content_sha256), actor_id=UUID(str(user.id)))
    except ReviewConflictError as error:
        raise _conflict(error) from error


@router.get("/{doc_id}/editorial-review/progress")
async def get_review_progress(doc_id: UUID, db: Database, user: Actor) -> ReviewStatusSnapshot:
    _require_enabled()
    return await review_status_snapshot(db, UUID(str(user.tenant_id)), doc_id)


@stream_router.get("/{doc_id}/editorial-review/events")
async def get_review_events(
    doc_id: UUID,
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> StreamingResponse:
    _require_enabled()
    if not get_settings().SOURCE_REVIEW_STATUS_SSE_ENABLED:
        raise HTTPException(404, "Review status stream unavailable")
    if credentials is None:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    claims = decode_token(credentials.credentials)
    raw_tenant = claims.get("tenant_id")
    if claims.get("type") != "access" or not isinstance(raw_tenant, str):
        raise HTTPException(404, "Document not found")
    try:
        tenant = UUID(raw_tenant)
    except ValueError:
        raise HTTPException(404, "Document not found") from None
    updates = cast(SourceReviewStatusUpdates | None, getattr(request.app.state, "source_review_status_updates", None))
    if updates is None or not updates.ready.is_set():
        raise HTTPException(503, "Review status stream unavailable")

    async def read() -> ReviewStatusSnapshot:
        async with async_session_factory() as session:
            viewer = await get_current_active_user(await get_current_user(credentials, session), session)
            await methodologist(viewer)
            if viewer.tenant_id != tenant:
                raise HTTPException(404, "Document not found")
            return await review_status_snapshot(session, tenant, doc_id)

    scope = f"{tenant}:{doc_id}"
    generation = updates.generation
    try:
        initial = await updates.snapshot(credentials.credentials, scope, read, opening=True)
    except TimeoutError:
        raise HTTPException(503, "Review status stream unavailable") from None
    return StreamingResponse(
        source_review_events(updates, credentials.credentials, scope, initial, generation, read),
        media_type="text/event-stream", headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@router.get("/{doc_id}/editorial-review/assets/{asset_id}")
async def get_review_asset(doc_id: UUID, asset_id: str, preparation_sha256: str,
                           db: Database, user: Actor) -> Response:
    from app.modules.source_preparation.assets import preview_asset

    return await preview_asset(db, UUID(str(user.tenant_id)), doc_id, asset_id, preparation_sha256)


@router.post("/{doc_id}/editorial-review")
async def change_review(doc_id: UUID, command: ReviewCommand, db: Database, user: Actor) -> dict[str, Any]:
    _require_enabled()
    tenant = UUID(str(user.tenant_id))
    doc = await owned_document(db, tenant, doc_id, lock=True)
    try:
        rows, state, event, dispatch = await apply_command(db, doc, UUID(str(user.id)), command)
        response = review_view(doc, rows, state, event, actor_id=UUID(str(user.id)))
    except ReviewConflictError as error:
        operation_event("source_review.command.conflict", document_id=str(doc_id),
                        action=command.action, expected_revision=command.expected_revision)
        raise _conflict(error) from error
    operation_event("source_review.command.accepted", document_id=str(doc_id), action=command.action,
                    expected_revision=command.expected_revision, event_id=str(event.id) if event else None,
                    decision=command.decision)
    if dispatch:
        # Persist the command before dispatch. A lost acknowledgement can replay
        # the exact key; only one delivery can claim the queued event.
        await db.commit()
        from app.core.celery_app import celery_app

        try:
            task = celery_app.send_task("documents.editorial_review", args=[str(tenant), str(doc_id), str(event.id)],
                                        queue="documents", retry=False)
        except Exception as error:
            raise HTTPException(status_code=503, detail={"code": "source_review_dispatch_unknown"}) from error
        operation_event("source_review.dispatched", document_id=str(doc_id), queued_event_id=str(event.id),
                        task_id=uuid_label(task.id))
    return response


@router.get("/{doc_id}/editorial-review/{approval_id}")
async def get_review_snapshot(doc_id: UUID, approval_id: UUID, db: Database, user: Actor) -> dict[str, Any]:
    # Already-pinned course citations remain readable if new reviews are disabled.
    tenant = UUID(str(user.tenant_id))
    doc = await owned_document(db, tenant, doc_id)
    try:
        event, state = await read_approval(db, tenant, doc, approval_id)
        return review_view(doc, await history(db, tenant, doc_id, event.sequence), state)
    except ReviewConflictError as error:
        raise _conflict(error) from error
