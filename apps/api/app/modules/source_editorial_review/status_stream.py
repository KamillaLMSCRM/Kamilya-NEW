"""Small, authorized snapshots for the current document review."""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import select, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.document import Document
from app.modules.ai.job_status_stream import COALESCE_SECONDS, RECHECK_SECONDS, PostgresStatusUpdates
from app.modules.source_editorial_review.models import DocumentEditorialEvent as Event
from app.modules.source_editorial_review.service import _review_status

CHANNEL = "kamilya_source_review_status"
TRIGGER_CHECK = """
SELECT count(*) = 2 FROM pg_catalog.pg_trigger
WHERE (tgrelid, tgname) IN (
    ('public.document_editorial_events'::regclass, 'kamilya_source_review_event'),
    ('public.documents'::regclass, 'kamilya_source_review_document')
) AND tgenabled IN ('O', 'A')
"""


class ReviewStatusSnapshot(BaseModel):
    document_id: UUID
    document_version: int
    revision: int
    status: str
    status_stream_available: bool


class SourceReviewStatusUpdates(PostgresStatusUpdates[ReviewStatusSnapshot]):
    def __init__(self, database_url: str) -> None:
        super().__init__(database_url, channel=CHANNEL, trigger_check=TRIGGER_CHECK,
                         connection_name="kamilya-source-review-sse")


async def review_status_snapshot(db: AsyncSession, tenant: UUID, document: UUID) -> ReviewStatusSnapshot:
    latest = (select(Event.sequence, Event.kind, Event.created_at, Event.original_blob_sha256)
              .where(Event.tenant_id == tenant, Event.document_id == document)
              .order_by(Event.sequence.desc()).limit(1).lateral())
    query = (select(Document.version, Document.content_sha256, latest.c.sequence, latest.c.kind,
                    latest.c.created_at, latest.c.original_blob_sha256)
             .select_from(Document).outerjoin(latest, true())
             .where(Document.id == document, Document.tenant_id == tenant, Document.lifecycle_status == "active"))
    row = (await db.execute(query)).one_or_none()
    if row is None:
        raise HTTPException(404, "Document not found")
    version, blob, revision, kind, created, original = row
    status = _review_status(kind, created, original, blob) if revision else "not_started"
    return ReviewStatusSnapshot(document_id=document, document_version=version, revision=revision or 0,
                                status=status, status_stream_available=get_settings().SOURCE_REVIEW_STATUS_SSE_ENABLED)


async def source_review_events(
    updates: SourceReviewStatusUpdates, token: str, scope: str, initial: ReviewStatusSnapshot,
    generation_at_read: int, read: Callable[[], Awaitable[ReviewStatusSnapshot]],
) -> AsyncIterator[str]:
    previous = ""
    try:
        async with updates.subscribe(scope) as changed:
            current = initial
            if updates.generation != generation_at_read:
                changed.clear()
                current = await updates.snapshot(token, scope, read)
            while updates.ready.is_set():
                payload = current.model_dump_json()
                if payload != previous:
                    yield f"data: {payload}\n\n"
                    previous = payload
                else:
                    yield ": heartbeat\n\n"
                if current.status == "source_changed":
                    return
                try:
                    await asyncio.wait_for(changed.wait(), RECHECK_SECONDS)
                    await asyncio.sleep(COALESCE_SECONDS)
                except TimeoutError:
                    pass
                if not updates.ready.is_set():
                    return
                changed.clear()
                current = await updates.snapshot(token, scope, read)
    except (HTTPException, TimeoutError):
        # An expired grant or unavailable snapshot hands control back to REST.
        return
