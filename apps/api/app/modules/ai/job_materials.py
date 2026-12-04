"""Read the currently accessible sources of one generation job."""
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_job import AIJob
from app.models.document import Document
from app.modules.ai.generation_engine import CURRENT_GENERATION_ENGINE
from app.modules.ai.schemas import MULTI_DOCUMENT_MAX_SOURCES
from app.modules.source_editorial_review.domain import SOURCE_PINS
from app.modules.source_editorial_review.service import pin_reviews, review_enabled, statuses


class JobMaterial(BaseModel):
    document_id: UUID | None = None
    title: str | None = None
    index_status: str | None = None
    review_status: str | None = None


class JobMaterials(BaseModel):
    items: list[JobMaterial]
    review_required: bool
    needs_new_approval: bool = False


def _document_id(value: object) -> UUID | None:
    if not isinstance(value, str):
        return None
    try:
        return UUID(value)
    except ValueError:
        return None


async def read_job_materials(db: AsyncSession, tenant_id: UUID, job_id: str) -> JobMaterials:
    analysis = AIJob.params["source_analysis"]
    row = (await db.execute(select(
        AIJob.params["documents"], AIJob.status, AIJob.course_id, AIJob.errors,
        analysis["generation_engine"].as_string(), analysis[SOURCE_PINS],
    ).where(
        AIJob.id == job_id, AIJob.tenant_id == tenant_id,
    ))).first()
    if row is None or not isinstance(row[0], list):
        raise HTTPException(status_code=404, detail="Generation job not found")
    raw = row[0]
    required = review_enabled()
    if not raw or len(raw) > MULTI_DOCUMENT_MAX_SOURCES:
        return JobMaterials(items=[], review_required=required)
    # Keep the positions of unavailable entries. A missing source must never
    # silently turn a multi-document job into a one-document generation.
    ordered = [_document_id(value) for value in raw]
    ids = list(dict.fromkeys(doc_id for doc_id in ordered if doc_id is not None))
    accessible = {}
    if ids:
        documents = await db.execute(select(Document.id, Document.title, Document.index_status).where(
            Document.tenant_id == tenant_id, Document.id.in_(ids), Document.lifecycle_status == "active",
        ))
        accessible = {doc.id: doc for doc in documents}
    reviews = await statuses(db, tenant_id, list(accessible)) if required and accessible else {}
    items = [
        JobMaterial(document_id=doc.id, title=doc.title, index_status=doc.index_status,
                    review_status=reviews.get(str(doc.id)))
        if doc_id is not None and (doc := accessible.get(doc_id)) is not None else JobMaterial()
        for doc_id in ordered
    ]
    status, course_id, errors, engine, previous_pins = row[1:]
    same_approval = False
    if (status == "interrupted" and course_id is None and engine == CURRENT_GENERATION_ENGINE
            and isinstance(errors, list) and "source_reference_review_required" in errors
            and all(item.review_status == "approved" for item in items)):
        # The download and approval can change across these short read queries.
        # Make the UI wait for an updated snapshot if the approval disappeared.
        try:
            current_pins = await pin_reviews(db, tenant_id, ids)
        except HTTPException as error:
            if error.status_code != 409:
                raise
            same_approval = True
        else:
            same_approval = (isinstance(previous_pins, list) and len(current_pins) == len(previous_pins)
                             and all(pin in previous_pins for pin in current_pins))
    return JobMaterials(review_required=required, items=items, needs_new_approval=same_approval)
