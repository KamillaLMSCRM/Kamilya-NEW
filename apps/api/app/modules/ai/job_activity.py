"""Bounded, tenant-scoped projection for the generation activity screen."""
from __future__ import annotations

import base64
import binascii
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import Select, String, and_, case, cast, func, or_, select
from sqlalchemy.dialects.postgresql import JSONB, array
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_job import AIJob
from app.models.document import Document
from app.modules.ai.job_service import generation_resume_parameters, is_resumable_generation_job
from app.modules.ai.v3.final_save_contract import INTENT_KEY, RECEIPT_KEY, SOURCE_FIRST_KEYS
from app.modules.ai.v3.pending_stage_transactions import KEY as PENDING_KEY
from app.modules.ai.v3.pending_stage_transactions import pending_sql_predicate
from app.modules.ai.v3.retained_author_replay import AUTHORIZATION_KEY
from app.modules.courses.models import Course
from app.modules.lessons.models import Lesson, Module
from app.modules.source_editorial_review.service import review_enabled

OPERATION_TYPES = ("document_reindex", "regenerate_lesson", "regenerate_module")
PAGE_SIZE = 20
ACTIVE = ("pending", "running")
DONE = ("completed", "cancelled", "abandoned")
ActivityFilter = Literal["all", "active", "attention", "done"]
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
    resume_available: bool
    review_source_id: UUID | None


class JobActivity(BaseModel):
    jobs: list[JobActivityItem]
    stream_available: bool
    next_cursor: str | None = None


class InvalidActivityCursorError(ValueError):
    pass


@dataclass(frozen=True)
class ActivityPosition:
    created_at: datetime | None
    id: str

    def encode(self) -> str:
        date = self.created_at.isoformat() if self.created_at else ""
        return base64.urlsafe_b64encode(f"{date}\n{self.id}".encode()).decode().rstrip("=")

    @classmethod
    def decode(cls, raw: str) -> ActivityPosition:
        if not 1 <= len(raw) <= 400:
            raise InvalidActivityCursorError
        try:
            encoded = raw.encode("ascii")
            decoded = base64.b64decode(encoded + b"=" * (-len(encoded) % 4), altchars=b"-_", validate=True)
            date, job_id = decoded.decode().split("\n", 1)
            created_at = datetime.fromisoformat(date) if date else None
            if created_at is not None and created_at.utcoffset() is None:
                raise ValueError("invalid timezone")
            if not job_id or len(job_id) > 200 or any(ord(c) < 32 for c in job_id):
                raise ValueError("invalid job id")
        except (ValueError, UnicodeError, binascii.Error):
            raise InvalidActivityCursorError from None
        return cls(created_at, job_id)


@dataclass(frozen=True)
class ActivityQuery:
    view: ActivityFilter = "all"
    search: str = ""
    after: ActivityPosition | None = None


DEFAULT_QUERY = ActivityQuery()


def _group(status: str) -> ActivityFilter:
    if status in ACTIVE:
        return "active"
    if status in DONE:
        return "done"
    return "attention"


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


def _job_projection(tenant_id: UUID, query: ActivityQuery = DEFAULT_QUERY) -> Select[Any]:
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
    statement = (
        select(
            AIJob.id, AIJob.user_id, AIJob.course_id, AIJob.status, AIJob.stage,
            AIJob.progress, AIJob.created_at, AIJob.errors,
            case((course_generation, "course_generation"), else_=params["action"].as_string()).label("kind"),
            params["documents"].label("documents"),
            params["document_id"].label("document_id"),
            params["module_id"].label("module_id"),
            params["lesson_id"].label("lesson_id"),
            case((AIJob.status == "interrupted", params["source_analysis"]["generation_engine"]), else_=None).label("engine"),
            case((AIJob.status == "interrupted", params["source_analysis"]["analysis_mode"]), else_=None).label("analysis_mode"),
            case((AIJob.status == "interrupted", func.jsonb_typeof(cast(params["course_structure"], JSONB)) == "object"),
                 else_=False).label("has_structure"),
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
    )
    if query.view == "active":
        statement = statement.where(AIJob.status.in_(ACTIVE))
    if query.view == "done":
        statement = statement.where(or_(AIJob.status.in_(DONE),
            and_(AIJob.status == "failed", params["generation_abandonment"].as_string().is_not(None))))
    if query.view == "attention":
        statement = statement.where(or_(AIJob.status.not_in((*ACTIVE, *DONE)), needs_hold))
    if query.search:
        statement = statement.where(_matches_search(tenant_id, query.search, course_generation))
    if query.after:
        position = query.after
        if position.created_at is None:
            statement = statement.where(AIJob.created_at.is_(None), AIJob.id < position.id)
        else:
            statement = statement.where(or_(
                AIJob.created_at < position.created_at, AIJob.created_at.is_(None),
                and_(AIJob.created_at == position.created_at, AIJob.id < position.id),
            ))
    return statement.limit(PAGE_SIZE + 1)


def _matches_search(tenant_id: UUID, search: str, course_generation: Any) -> Any:
    escaped = search.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    contains = f"%{escaped}%"
    params = AIJob.params
    source_ids = case((course_generation, cast(params["documents"], JSONB)),
                      else_=func.jsonb_build_array(params["document_id"].as_string()))
    action = params["action"].as_string()
    module_matches = and_(Module.tenant_id == tenant_id,
                          or_(AIJob.course_id.is_(None), AIJob.course_id == Module.course_id))
    return or_(
        AIJob.id.ilike(escaped + "%", escape="!"),
        select(Course.id).where(Course.tenant_id == tenant_id, Course.id == AIJob.course_id,
                                Course.title.ilike(contains, escape="!")).exists(),
        and_(action == "regenerate_module",
             select(Module.id).where(module_matches, cast(Module.id, String) == params["module_id"].as_string(),
                                     Module.title.ilike(contains, escape="!")).exists()),
        and_(action == "regenerate_lesson", select(Lesson.id).join(Module, Lesson.module_id == Module.id)
             .where(module_matches, Lesson.tenant_id == tenant_id,
                    cast(Lesson.id, String) == params["lesson_id"].as_string(),
                    Lesson.title.ilike(contains, escape="!")).exists()),
        select(Document.id).where(Document.tenant_id == tenant_id,
            Document.lifecycle_status == "active",
            cast(source_ids, JSONB).has_key(cast(Document.id, String)),
            Document.title.ilike(contains, escape="!")).exists(),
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


_ASSESSMENT_DRAFT_ERRORS = ("assessment_no_valid_questions", "assessment_coverage_incomplete")
ASSESSMENT_DRAFT_UNAVAILABLE = "assessment_draft_unavailable"


def is_assessment_draft_job(status: str, errors: Any, course_id: UUID | None) -> bool:
    return (status == "interrupted" and course_id is not None and isinstance(errors, list)
            and any(code in errors for code in _ASSESSMENT_DRAFT_ERRORS))


def _resume_available(row: Any, status: str) -> bool:
    return bool(
        row.kind == "course_generation" and status == "interrupted" and not row.has_hold
        and generation_resume_parameters({
            "documents": row.documents, "course_structure": {} if row.has_structure else None,
        }) is not None
        and is_resumable_generation_job(AIJob(
            status=row.status, errors=row.errors, params={"source_analysis": {
                "generation_engine": row.engine, "analysis_mode": row.analysis_mode,
            }},
        ))
    )


async def _page_rows(
    db: AsyncSession, tenant_id: UUID, query: ActivityQuery, visible_status: Callable[[AIJob], str],
) -> list[tuple[Any, str]]:
    selected: list[tuple[Any, str]] = []
    after = query.after
    # The SQL filter includes ambiguous recovery states. Apply the existing
    # verified marker rules before counting rows toward the visible page.
    while len(selected) <= PAGE_SIZE:
        rows = (await db.execute(_job_projection(
            tenant_id, ActivityQuery(query.view, query.search, after),
        ))).all()
        for row in rows:
            status = _state(row, visible_status)
            if query.view == "all" or query.view == _group(status):
                selected.append((row, status))
            if len(selected) > PAGE_SIZE:
                return selected
        if len(rows) <= PAGE_SIZE:
            break
        after = ActivityPosition(rows[-1].created_at, rows[-1].id)
    return selected


async def read_job_activity(
    db: AsyncSession,
    tenant_id: UUID,
    *,
    visible_status: Callable[[AIJob], str],
    stream_available: bool,
    query: ActivityQuery = DEFAULT_QUERY,
) -> JobActivity:
    matched = await _page_rows(db, tenant_id, query, visible_status)
    rows = [row for row, _ in matched[:PAGE_SIZE]]
    cursor = ActivityPosition(rows[-1].created_at, rows[-1].id).encode() if len(matched) > PAGE_SIZE else None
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
    for row, status in matched[:PAGE_SIZE]:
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
        assessment_draft = row.kind == "course_generation" and is_assessment_draft_job(
            status, row.errors, row.course_id,
        )
        reason = _reason(status, row.stage, row.errors,
                         source.index_error_code if source and row.kind == "document_reindex" else None)
        if assessment_draft:
            reason = "assessment_draft_review" if course_id in courses else ASSESSMENT_DRAFT_UNAVAILABLE
        source_review = bool(review_available and source and source.index_status in {"ready", "partial"})
        # A multi-source hold has no persisted identity for the exact conflicting
        # document. Keep the link to the job instead of guessing from the first source.
        review_source_id = source.id if (row.kind == "course_generation" and source and source_review
            and reason == "source_reference_review_required" and isinstance(row.documents, list)
            and len(row.documents) == 1) else None
        jobs.append(JobActivityItem(
            id=row.id, kind=row.kind, status=status,
            stage=row.stage if row.stage in VALID_STAGES else None,
            progress=max(0, min(100, row.progress)), created_at=row.created_at,
            title=title or course_title or source_title, source_title=source_title,
            source_id=source.id if source else None,
            source_review_available=source_review,
            lesson_id=target.id if row.kind == "regenerate_lesson" and target and course_id in courses else None,
            course_title=course_title,
            course_id=course_id if course_id in courses else None,
            reason=reason,
            resume_available=not assessment_draft and _resume_available(row, status),
            review_source_id=review_source_id,
        ))
    return JobActivity(jobs=jobs, stream_available=stream_available, next_cursor=cursor)
