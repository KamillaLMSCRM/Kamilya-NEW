"""Bounded, tenant-scoped projection for the generation activity screen."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import Select, case, cast, func, or_, select
from sqlalchemy.dialects.postgresql import JSONB, array
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_job import AIJob
from app.models.document import Document
from app.modules.ai.v3.final_save_contract import INTENT_KEY, RECEIPT_KEY, SOURCE_FIRST_KEYS
from app.modules.ai.v3.pending_stage_transactions import KEY as PENDING_KEY
from app.modules.ai.v3.pending_stage_transactions import pending_sql_predicate
from app.modules.ai.v3.retained_author_replay import AUTHORIZATION_KEY
from app.modules.courses.models import Course
from app.modules.lessons.models import Lesson, Module
from app.modules.source_editorial_review.service import review_enabled

OPERATION_TYPES = ("document_reindex", "regenerate_lesson", "regenerate_module")
RECENT_LIMIT = 20
COMMIT_KEYS = (INTENT_KEY, RECEIPT_KEY, *SOURCE_FIRST_KEYS)
VALID_STAGES = frozenset({
    "queued", "document_processing", "source_processing", "extraction", "indexing", "embedding",
    "architect", "content_generation", "quality_check", "assessment", "saving", "completed",
    "ingestion", "evidence_plan", "realization", "lesson_cycle", "quality",
})
SAFE_REASONS = frozenset({
    "generation_stage_outcome_unknown", "source_first_commit_pending_or_unknown",
    "embedding_providers_unavailable", "generation_failed", "generation_interrupted",
    "generation_provider_interrupted",
    "source_blob_missing", "ocr_required", "reindex_failed", "no_chunks", "no_embeddings",
    "source_reference_review_required",
})


class JobActivityItem(BaseModel):
    id: str
    kind: Literal["course_generation", "document_reindex", "regenerate_lesson", "regenerate_module"]
    status: str
    stage: str | None
    progress: int
    created_at: datetime | None
    title: str | None
    source_title: str | None
    source_id: UUID | None
    source_review_available: bool
    lesson_id: UUID | None
    course_title: str | None
    course_id: UUID | None
    reason: str | None


class JobActivity(BaseModel):
    jobs: list[JobActivityItem]
    stream_available: bool


def _uuid(value: object) -> UUID | None:
    if isinstance(value, UUID):
        return value
    if not isinstance(value, str):
        return None
    try:
        return UUID(value)
    except ValueError:
        return None


def _title(value: str | None) -> str | None:
    return (" ".join(value.split())[:160] or None) if value else None


def _job_projection(tenant_id: UUID) -> Select[Any]:
    params = AIJob.params
    result = AIJob.result
    # Deployed databases already use JSONB; older schemas used JSON.
    course_generation = func.jsonb_typeof(cast(params["documents"], JSONB)) == "array"
    needs_hold = (AIJob.status != "running") & pending_sql_predicate()
    has_stop_marker = or_(
        params["generation_abandonment"].as_string().is_not(None),
        params["generation_quarantine"].as_string().is_not(None),
    )
    # A list read needs only status metadata. Whole results can include
    # generated lessons, assessments and large model checkpoints.
    return (
        select(
            AIJob.id, AIJob.user_id, AIJob.course_id, AIJob.status, AIJob.stage,
            AIJob.progress, AIJob.created_at, AIJob.errors,
            case((course_generation, "course_generation"), else_=params["action"].as_string()).label("kind"),
            params["documents"].label("documents"),
            params["document_id"].label("document_id"),
            params["module_id"].label("module_id"),
            params["lesson_id"].label("lesson_id"),
            needs_hold.label("has_hold"),
            case((needs_hold, func.jsonb_typeof(cast(result[PENDING_KEY], JSONB)).is_not(None)), else_=False).label("has_marker"),
            case((needs_hold, result[PENDING_KEY]), else_=None).label("pending_marker"),
            case((needs_hold & (AIJob.status == "pending"), result["delivery_task_id"]), else_=None).label("delivery_id"),
            case((needs_hold & (AIJob.status == "pending"), params[AUTHORIZATION_KEY]), else_=None).label("replay"),
            case((needs_hold & has_stop_marker, params["generation_abandonment"]), else_=None).label("abandonment"),
            case((needs_hold & has_stop_marker, params["generation_quarantine"]), else_=None).label("quarantine"),
            case((needs_hold & has_stop_marker, params["source_analysis"]), else_=None).label("source_analysis"),
            case((needs_hold & has_stop_marker, cast(result, JSONB).has_any(
                array(COMMIT_KEYS)
            )), else_=False).label("has_commit"),
        )
        .where(AIJob.tenant_id == tenant_id,
               or_(course_generation, params["action"].as_string().in_(OPERATION_TYPES)))
        .order_by(AIJob.created_at.desc().nulls_last(), AIJob.id.desc())
        .limit(RECENT_LIMIT)
    )


def _source_ids(row: Any) -> list[UUID]:
    raw_ids = row.documents if row.kind == "course_generation" else [row.document_id]
    if not isinstance(raw_ids, list):
        return []
    return list(dict.fromkeys(value for raw in raw_ids[:20] if (value := _uuid(raw)) is not None))


def _state(row: Any, visible_status: Callable[[AIJob], str]) -> str:
    if not row.has_hold:
        return str(row.status)
    # The detail and list must agree about existing recovery and stop markers.
    result: Any = {PENDING_KEY: row.pending_marker, "delivery_task_id": row.delivery_id} if row.has_marker else []
    if row.has_marker and row.has_commit:
        result[INTENT_KEY] = True
    return visible_status(AIJob(
        status=row.status, stage=row.stage, user_id=row.user_id, course_id=row.course_id,
        result=result, errors=row.errors, params={
            AUTHORIZATION_KEY: row.replay, "generation_abandonment": row.abandonment,
            "generation_quarantine": row.quarantine, "source_analysis": row.source_analysis,
        },
    ))


def _reason(status: str, stage: str, errors: Any, document_error: str | None) -> str | None:
    if status in {"reconciliation_required", "abandoned"}:
        return "generation_stage_outcome_unknown"
    if status == "interrupted":
        for code in ("source_reference_review_required", "generation_provider_interrupted"):
            if isinstance(errors, list) and code in errors:
                return code
        return "generation_interrupted"
    if status != "failed":
        return None
    if stage == "quarantined":
        return "retained_review"
    for candidate in [*(errors if isinstance(errors, list) else []), document_error]:
        reason = candidate.get("code") if isinstance(candidate, dict) else candidate
        if isinstance(reason, str) and reason in SAFE_REASONS:
            return reason
    return "details_unavailable"


async def read_job_activity(
    db: AsyncSession,
    tenant_id: UUID,
    *,
    visible_status: Callable[[AIJob], str],
    stream_available: bool,
) -> JobActivity:
    rows = (await db.execute(_job_projection(tenant_id))).all()
    source_ids = {source for row in rows for source in _source_ids(row)}
    lesson_ids = {_uuid(row.lesson_id) for row in rows if row.kind == "regenerate_lesson"} - {None}
    module_ids = {_uuid(row.module_id) for row in rows if row.kind == "regenerate_module"} - {None}
    course_ids = {row.course_id for row in rows if row.course_id is not None}

    documents = {}
    if source_ids:
        documents = {entry.id: entry for entry in await db.execute(select(
            Document.id, Document.title, Document.index_error_code, Document.index_status,
        ).where(Document.tenant_id == tenant_id, Document.id.in_(source_ids),
                Document.lifecycle_status == "active"))}
    lessons = {}
    if lesson_ids:
        lessons = {entry.id: entry for entry in await db.execute(select(
            Lesson.id, Lesson.title, Module.course_id,
        ).join(Module, Module.id == Lesson.module_id).where(
            Lesson.tenant_id == tenant_id, Module.tenant_id == tenant_id, Lesson.id.in_(lesson_ids),
        ))}
        course_ids.update(entry.course_id for entry in lessons.values())
    modules = {}
    if module_ids:
        modules = {entry.id: entry for entry in await db.execute(select(
            Module.id, Module.title, Module.course_id,
        ).where(Module.tenant_id == tenant_id, Module.id.in_(module_ids)))}
        course_ids.update(entry.course_id for entry in modules.values())
    courses = {}
    if course_ids:
        courses = dict((await db.execute(select(Course.id, Course.title).where(
            Course.tenant_id == tenant_id, Course.id.in_(course_ids),
        ))).tuples().all())

    jobs = []
    review_available = review_enabled()
    for row in rows:
        source = next((documents[source_id] for source_id in _source_ids(row) if source_id in documents), None)
        target = lessons.get(_uuid(row.lesson_id)) if row.kind == "regenerate_lesson" else modules.get(_uuid(row.module_id))
        # Keep a stale or inconsistent reference from steering the methodologist
        # to another course, even within the same tenant.
        if target and row.course_id not in {None, target.course_id}:
            target = None
        course_id = target.course_id if target else row.course_id
        course_title = _title(courses.get(course_id))
        source_title = _title(source.title) if source else None
        title = _title(target.title) if target and course_id in courses else None
        status = _state(row, visible_status)
        jobs.append(JobActivityItem(
            id=row.id, kind=row.kind, status=status,
            stage=row.stage if row.stage in VALID_STAGES else None,
            progress=max(0, min(100, row.progress)), created_at=row.created_at,
            title=title or course_title or source_title, source_title=source_title,
            source_id=source.id if source else None,
            source_review_available=bool(review_available and source and source.index_status in {"ready", "partial"}),
            lesson_id=target.id if row.kind == "regenerate_lesson" and target and course_id in courses else None,
            course_title=course_title,
            course_id=course_id if course_id in courses else None,
            reason=_reason(status, row.stage, row.errors,
                           source.index_error_code if source and row.kind == "document_reindex" else None),
        ))
    return JobActivity(jobs=jobs, stream_available=stream_available)
