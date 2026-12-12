"""AI Generation — API router with WebSocket progress."""
from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import AsyncIterator, Awaitable, Callable
from datetime import UTC, datetime, timezone
from typing import Annotated, Any, TypeVar, cast
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import or_, select, text, tuple_, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import auth
from app.core.auth import (
    decode_token,
    get_current_active_user,
    get_current_user,
    require_role,
    require_tenant_user,
    security,
)
from app.core.config import Settings, get_settings
from app.core.db import async_session_factory, get_db
from app.core.log_redaction import redact_sensitive_text
from app.ml_prompts import get_renderer
from app.models.ai_job import AIJob
from app.models.users import User
from app.modules.ai.assistant_policy import (
    assistant_reply_is_safe,
    assistant_request_refusal,
    assistant_scope_refusal,
)
from app.modules.ai.generation_engine import (
    CURRENT_GENERATION_ENGINE,
    RETIRED_GENERATION_ENGINE_CODE,
    RETIRED_GENERATION_ENGINE_MESSAGE,
    job_uses_current_generation_engine,
)
from app.modules.ai.job_activity import (
    ASSESSMENT_DRAFT_UNAVAILABLE,
    OPERATION_TYPES,
    ActivityFilter,
    ActivityPosition,
    ActivityQuery,
    InvalidActivityCursorError,
    JobActivity,
    read_job_activity,
)
from app.modules.ai.job_materials import JobMaterials, read_job_materials
from app.modules.ai.job_recovery import last_saved_generation_stage
from app.modules.ai.job_service import (
    ASSESSMENT_DRAFT_ERRORS,
    AIJobAdmissionLimitReachedError,
    AIJobDispatchOutcomeUnknownError,
    AIJobSubmissionUnavailableError,
    _lock_tenant_row,
    abandon_unknown_generation,
    build_ai_job_queue_metadata,
    generation_resume_parameters,
    get_ai_job,
    is_assessment_draft_job,
    is_resumable_generation_job,
    quarantine_generation,
    release_generation_reservation_once,
    resolve_tenant_ai_active_limit,
    resume_interrupted_ai_job,
    submit_ai_job,
    update_ai_job,
)
from app.modules.ai.job_status_stream import ACTIVE_STATUSES, COALESCE_SECONDS, RECHECK_SECONDS, JobStatusUpdates
from app.modules.ai.llm_client import ResilientLLMClient
from app.modules.ai.schemas import (
    AbandonUnknownGenerationRequest,
    AIChatRequest,
    AIChatResponse,
    AIGenerateRequest,
    AIJobResponse,
    AILessonDialogueHistoryResponse,
    AIRegenerateLessonRequest,
    AIRegenerateModuleRequest,
    CompatibilityCluster,
    CompatibilityDocument,
    CourseStructureRecommendation,
    DocumentCompatibilityRequest,
    DocumentCompatibilityResponse,
    DocumentPassportResponse,
    DocumentPassportSection,
    QuarantineGenerationRequest,
)
from app.modules.ai.v3.explicit_stage_retry import ResumeGenerationRequest, retry_candidate
from app.modules.courses.models import Course

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["ai-generation"],
)
tenant_router = APIRouter(dependencies=[Depends(require_tenant_user())])

require_ai_job_access = require_role("methodologist", "superadmin")


async def _set_regeneration_job_state(
    job_id: str,
    tenant_id: UUID,
    **values,
) -> bool:
    """Persist worker progress without holding locks during LLM calls."""
    from app.core.db import async_session_factory

    values["updated_at"] = datetime.now(timezone.utc)
    async with async_session_factory() as job_session:
        await auth._set_tenant_security_context(job_session, str(tenant_id))
        result = await job_session.execute(
            update(AIJob)
            .where(
                AIJob.id == job_id,
                AIJob.tenant_id == tenant_id,
                AIJob.status != "cancelled",
            )
            .values(**values)
        )
        await job_session.commit()
        return bool(result.rowcount)


async def _finish_regeneration_job(
    session: AsyncSession,
    job_id: str,
    tenant_id: UUID,
    **values,
) -> bool:
    """Commit regenerated content only while the job remains active."""
    values["updated_at"] = datetime.now(timezone.utc)
    result = await session.execute(
        update(AIJob)
        .where(
            AIJob.id == job_id,
            AIJob.tenant_id == tenant_id,
            AIJob.status != "cancelled",
        )
        .values(**values)
    )
    if not result.rowcount:
        await session.rollback()
        return False
    await session.commit()
    return True


def _compatibility_response(analysis) -> DocumentCompatibilityResponse:
    passport = getattr(analysis, "source_passport", None)
    return DocumentCompatibilityResponse(
        status=analysis.status,
        score=analysis.score,
        analysis_mode=getattr(analysis, "analysis_mode", "semantic"),
        requires_decision=analysis.requires_decision,
        clusters=[
            CompatibilityCluster(
                id=cluster.id,
                label=cluster.label,
                cohesion=cluster.cohesion,
                documents=[
                    CompatibilityDocument(
                        id=document.doc_id,
                        title=document.title,
                        filename=document.filename,
                    )
                    for document in cluster.documents
                ],
            )
            for cluster in analysis.clusters
        ],
        source_passport=(
            DocumentPassportResponse(
                confidence=passport.confidence,
                teachable_units=passport.teachable_units,
                primary_sections=list(passport.primary_sections),
                supporting_sections=list(passport.supporting_sections),
                unknown_sections=list(passport.unknown_sections),
                warnings=list(passport.warnings),
                sections=[
                    DocumentPassportSection(
                        document_id=section.document_id,
                        name=section.name,
                        role=section.role.value,
                        chunk_count=section.chunk_count,
                        distinct_rows=section.distinct_rows,
                    )
                    for section in passport.sections
                ],
            )
            if passport is not None
            else None
        ),
    )


@tenant_router.post("/document-compatibility", response_model=DocumentCompatibilityResponse)
async def document_compatibility(
    req: DocumentCompatibilityRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Analyze whether selected source documents belong in one course."""
    from app.modules.ai.schemas import MULTI_DOCUMENT_MAX_SOURCES
    from app.modules.ai.source_analysis import analyze_document_set, document_chunk_totals, recommend_course_structure

    if len(req.documents) > MULTI_DOCUMENT_MAX_SOURCES:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "too_many_documents",
                "message": "At most 5 unique documents can be combined into one course",
                "limit": MULTI_DOCUMENT_MAX_SOURCES,
            },
        )
    tenant_id = UUID(str(user.tenant_id))
    analysis = await analyze_document_set(
        db,
        tenant_id,
        req.documents,
        analysis_mode="direct_source",
        inspect_content=False,
    )
    response = _compatibility_response(analysis)
    chunks = analysis.source_chunk_totals if analysis.analysis_mode == "direct_source" else await document_chunk_totals(db, tenant_id, req.documents)
    recommendation = recommend_course_structure(
        total_chunks=sum(chunks.values()),
        document_count=len(req.documents),
        course_format=req.course_format,
        manual_modules=req.num_modules,
        source_passport=getattr(analysis, "source_passport", None),
    )
    response.recommended_structure = CourseStructureRecommendation(
        requested_format=recommendation.requested_format,
        resolved_format=recommendation.resolved_format,
        module_count=recommendation.module_count,
        lessons_per_module=recommendation.lessons_per_module,
        recommended_total_lessons=recommendation.recommended_total_lessons,
        hard_max_total_lessons=recommendation.hard_max_total_lessons,
        duration_min_minutes=recommendation.duration_min_minutes,
        duration_max_minutes=recommendation.duration_max_minutes,
        estimated_duration_minutes=recommendation.estimated_duration_minutes,
        quiz_count=recommendation.quiz_count,
        reason_codes=list(recommendation.reason_codes),
    )
    return response


def _job_course_uuid(course_id) -> UUID | None:
    if course_id is None:
        return None
    if isinstance(course_id, UUID):
        return course_id
    return UUID(str(course_id))


def _admission_http_error(exc: AIJobAdmissionLimitReachedError) -> HTTPException:
    settings = get_settings()
    retry_after = settings.AI_ESTIMATED_JOB_SECONDS
    return HTTPException(
        status_code=429,
        detail={
            "code": exc.code,
            "message": "Tenant AI job limit reached",
            "current": exc.active_count,
            "limit": exc.active_limit,
            "retry_after_seconds": retry_after,
        },
        headers={"Retry-After": str(retry_after)},
    )


async def _existing_courses_for_source_documents(
    db: AsyncSession,
    tenant_id: UUID,
    document_ids: list[UUID],
) -> list[dict[str, str]]:
    """Return only the current tenant's courses that already cite a source."""
    document_values = [str(document_id) for document_id in document_ids]
    source_matches = [Course.source_document_ids.contains([document_id]) for document_id in document_values]
    statement = (
        select(Course.id, Course.title, Course.status)
        .where(
            Course.tenant_id == tenant_id,
            or_(Course.source_instruction_id.in_(document_ids), *source_matches),
        )
        .order_by(Course.created_at.desc())
    )
    rows = (await db.execute(statement)).all()
    return [
        {"id": str(course_id), "title": title, "status": status}
        for course_id, title, status in rows
    ]


async def _in_flight_generation_for_documents(
    db: AsyncSession,
    tenant_id: UUID,
    document_ids: list[UUID],
    *,
    approved_sources: list[dict[str, Any]] | None = None,
) -> UUID | None:
    """Find an active generation job over the same document set.

    Celery at-least-once delivery plus the execution claim makes a single job
    safe to replay, but two near-simultaneous HTTP submissions each create
    their own job row. JSONB containment in both directions makes the check
    independent of document order while preserving the original order in the
    persisted job provenance.
    """
    from app.modules.ai.v3.final_save_contract import INTENT_KEY, RECEIPT_KEY, SOURCE_FIRST_KEYS
    from app.modules.ai.v3.pending_stage_transactions import KEY as PENDING_KEY
    from app.modules.source_editorial_review.domain import SOURCE_PINS

    wanted = [str(document_id) for document_id in document_ids]
    # A draft awaiting review is settled. A hold for source review stops
    # blocking when an approved edition changes. Uncertain provider or save
    # outcomes keep blocking in both cases.
    statement = text("""
        SELECT id FROM ai_jobs
        WHERE tenant_id = :tenant_id
          AND status IN ('pending', 'running', 'interrupted')
          AND jsonb_typeof(params->'documents') = 'array'
          AND params->'documents' @> CAST(:documents AS jsonb)
          AND params->'documents' <@ CAST(:documents AS jsonb)
          AND NOT (
            status = 'interrupted'
            AND (
                result IS NULL OR jsonb_typeof(CAST(result AS jsonb)) = 'null'
                OR (jsonb_typeof(CAST(result AS jsonb)) = 'object' AND NOT (CAST(result AS jsonb) ?| CAST(:protected_keys AS text[])))
            )
            AND (
                (course_id IS NOT NULL AND (
                    (COALESCE(params->'source_analysis'->>'generation_engine', '') = 'evidence_v2'
                     AND COALESCE(params->'source_analysis'->>'analysis_mode', '') = 'direct_source'
                     AND COALESCE(params->'completion'->>'outcome', '') = ANY(CAST(:assessment_errors AS text[])))
                    OR (COALESCE(params->'source_analysis'->>'generation_engine', '') = :current_engine
                        AND COALESCE(
                            jsonb_typeof(CAST(errors AS jsonb)) = 'array'
                            AND CAST(errors AS jsonb) ?| CAST(:assessment_errors AS text[]), false))
                ))
                OR (
                    course_id IS NULL
                    AND COALESCE(params->'source_analysis'->>'generation_engine', '') = :current_engine
                    AND COALESCE(
                        jsonb_typeof(CAST(errors AS jsonb)) = 'array'
                        AND CAST(errors AS jsonb) ? 'source_reference_review_required', false)
                    AND NOT COALESCE(CAST(result AS jsonb) ? CAST(:receipt_key AS text), false)
                    AND jsonb_array_length(CAST(:approved_sources AS jsonb)) > 0
                    AND NOT (
                        COALESCE(params->'source_analysis'->CAST(:pins_key AS text), '[]'::jsonb)
                            @> CAST(:approved_sources AS jsonb)
                        AND COALESCE(params->'source_analysis'->CAST(:pins_key AS text), '[]'::jsonb)
                            <@ CAST(:approved_sources AS jsonb)
                    )
                )
            )
          )
        ORDER BY created_at DESC LIMIT 1
    """)
    row = (
        await db.execute(
            statement,
            {
                "tenant_id": str(tenant_id),
                "documents": json.dumps(wanted),
                "current_engine": CURRENT_GENERATION_ENGINE,
                "assessment_errors": list(ASSESSMENT_DRAFT_ERRORS),
                "protected_keys": [PENDING_KEY, INTENT_KEY, *SOURCE_FIRST_KEYS],
                "receipt_key": RECEIPT_KEY,
                "approved_sources": json.dumps(approved_sources or []),
                "pins_key": SOURCE_PINS,
            },
        )
    ).first()
    return UUID(str(row.id)) if row else None


_PROGRESS_PROVIDER_RE = re.compile(r"[A-Za-z0-9._:-]{1,64}")


def _job_progress_detail(job: AIJob) -> dict[str, int | str]:
    raw_params = getattr(job, "params", None)
    params: dict[str, object] = raw_params if isinstance(raw_params, dict) else {}
    detail = params.get("progress_detail")
    if not isinstance(detail, dict):
        return {}
    current = detail.get("current")
    total = detail.get("total")
    if (
        type(current) is not int
        or type(total) is not int
        or current < 0
        or total < 1
        or current > total
    ):
        return {}
    result: dict[str, int | str] = {
        "progress_current": current,
        "progress_total": total,
    }
    remaining = detail.get("estimated_remaining_seconds")
    if type(remaining) is int and remaining >= 0:
        result["estimated_remaining_seconds"] = remaining
    attempt = detail.get("attempt")
    if type(attempt) is int and attempt >= 1:
        result["progress_attempt"] = attempt
    provider = detail.get("provider")
    if isinstance(provider, str) and _PROGRESS_PROVIDER_RE.fullmatch(provider):
        result["progress_provider"] = provider
    return result


def _visible_job_errors(job: AIJob) -> list[str] | None:
    from app.modules.ai.job_service import is_quarantined_generation
    from app.modules.ai.v3.pending_stage_transactions import has_pending

    if job.status == "running" or _queued_retained_replay(job) or is_quarantined_generation(job) or not has_pending(getattr(job, "result", None)):
        return cast(list[str] | None, job.errors)
    errors = list(job.errors or [])
    code = "source_first_commit_pending_or_unknown"
    if code not in errors:
        errors.append(code)
    return errors


def _visible_job_status_message(job: AIJob) -> tuple[str, str]:
    from app.modules.ai.job_service import is_abandoned_unknown, is_quarantined_generation
    from app.modules.ai.v3.pending_stage_transactions import has_pending

    if is_abandoned_unknown(job):
        return "abandoned", str(job.message or "")
    if is_quarantined_generation(job):
        return "failed", str(job.message or "")
    if job.status != "running" and not _queued_retained_replay(job) and has_pending(getattr(job, "result", None)):
        return ("reconciliation_required",
                "Генерация выполняется или требует проверки. Обновите статус; если он не изменится, обратитесь к администратору. Не запускайте генерацию повторно.")
    return str(job.status), str(job.message or "")


def _queued_retained_replay(job: AIJob) -> bool:
    from app.modules.ai.v3.retained_author_replay import AUTHORIZATION_KEY, AUTHORIZATION_POLICY
    from app.modules.ai.v3.stage_checkpoint import _digest
    if job.status != "pending":
        return False
    raw_params, raw_result = getattr(job, "params", None), getattr(job, "result", None)
    params: dict[str, Any] = raw_params if isinstance(raw_params, dict) else {}
    result: dict[str, Any] = raw_result if isinstance(raw_result, dict) else {}
    marker = params.get(AUTHORIZATION_KEY)
    try:
        return bool(job.status == "pending" and isinstance(marker, dict)
                    and set(marker) == {"policy", "stage", "body_sha256", "pending_sha256", "delivery_id"}
                    and marker.get("policy") == AUTHORIZATION_POLICY
                    and isinstance(marker.get("delivery_id"), str) and bool(marker["delivery_id"])
                    and marker.get("delivery_id") == result.get("delivery_task_id")
                    and isinstance(result.get("v3_pending_stages"), dict)
                    and marker.get("pending_sha256") == _digest(result["v3_pending_stages"]))
    except (TypeError, ValueError):
        return False


def _viewer_can_abandon_unknown(job: AIJob, viewer_id: object) -> bool:
    from app.modules.ai.job_service import can_abandon_unknown

    return (isinstance(viewer_id, UUID) and viewer_id == getattr(job, "user_id", None)
            and can_abandon_unknown(job))


async def _assessment_draft_unavailable(db: AsyncSession, job: AIJob, status: str) -> bool:
    course_id = _job_course_uuid(getattr(job, "course_id", None))
    if not is_assessment_draft_job(status, getattr(job, "errors", None), course_id):
        return False
    return await db.scalar(select(Course.id).where(
        Course.id == course_id, Course.tenant_id == job.tenant_id,
    )) is None


async def _job_response(
    db: AsyncSession,
    job: AIJob,
    *,
    message: str | None = None,
    queue_metadata: dict[str, int | None] | None = None,
    mixed_language_warning: dict[str, object] | None = None,
    viewer_id: UUID | None = None,
    include_saved_stage: bool = False,
) -> AIJobResponse:
    settings = get_settings()
    if queue_metadata is None:
        active_limit = await resolve_tenant_ai_active_limit(
            db,
            job.tenant_id,
            default_limit=settings.AI_MAX_ACTIVE_JOBS_PER_TENANT,
        )
        queue_metadata = await build_ai_job_queue_metadata(
            db,
            job,
            active_limit=active_limit,
            worker_concurrency=settings.AI_WORKER_CONCURRENCY,
            historical_estimate_seconds=settings.AI_ESTIMATED_JOB_SECONDS,
        )
    visible_status, visible_message = _visible_job_status_message(job)
    draft_unavailable = await _assessment_draft_unavailable(db, job, visible_status)
    from app.modules.ai.job_service import may_resume_retained_author
    from app.modules.ai.v3.retained_author_replay import owned_candidate
    replay_available = bool(may_resume_retained_author(job) and await owned_candidate(db, job))
    job_type = _job_type(job)
    saved_stage = None
    if (
        include_saved_stage
        and job_type == "course_generation"
        and visible_status in {"interrupted", "reconciliation_required"}
        and _job_course_uuid(job.course_id) is None
        and isinstance(job.tenant_id, UUID)
    ):
        saved_stage = await last_saved_generation_stage(db, job.tenant_id, str(job.id))
    return AIJobResponse(
        id=job.id,
        status=visible_status,
        retained_response_replay_available=replay_available,
        resume_available=(not draft_unavailable and is_resumable_generation_job(job)
                          and generation_resume_parameters(job.params) is not None),
        assessment_draft_unavailable=draft_unavailable,
        saved_generation_stage=saved_stage,
        abandon_available=_viewer_can_abandon_unknown(job, viewer_id),
        job_type=job_type,
        course_id=None if draft_unavailable else _job_course_uuid(job.course_id),
        created_at=job.created_at,
        updated_at=job.updated_at,
        started_at=job.started_at,
        progress=job.progress,
        stage=job.stage,
        message=visible_message if visible_status == "reconciliation_required" else (message if message is not None else visible_message),
        errors=_visible_job_errors(job),
        mixed_language_warning=mixed_language_warning,
        **_job_progress_detail(job),
        **queue_metadata,
    )


def _job_type(job: AIJob) -> str:
    """Return the persisted operation kind without inferring it from results."""
    persisted_params = getattr(job, "params", None)
    params: dict[str, object] = persisted_params if isinstance(persisted_params, dict) else {}
    if isinstance(params.get("documents"), list):
        return "course_generation"
    action = params.get("action")
    return str(action) if action else "other"


def _job_stream_enabled(settings: Settings, job_type: str) -> bool:
    if job_type == "course_generation":
        return settings.AI_JOB_STATUS_SSE_ENABLED
    return job_type in OPERATION_TYPES and settings.AI_OPERATION_STATUS_SSE_ENABLED


@router.post("/generate-course", response_model=AIJobResponse, status_code=202)
async def generate_course(
    req: AIGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_ai_job_access),
):
    return await submit_course_generation(req, db, user)


async def submit_course_generation(
    req: AIGenerateRequest,
    db: AsyncSession,
    user: User,
    *,
    before_commit: Callable[[AIJob], Awaitable[None]] | None = None,
) -> AIJobResponse:
    """Start AI course generation (returns job_id for polling/WebSocket)."""
    from app.core.demo_limits import (
        check_ai_generation_quota,
        release_ai_generation_quota,
    )
    from app.modules.ai.schemas import MULTI_DOCUMENT_MAX_SOURCES
    from app.modules.ai.source_analysis import (
        analyze_document_set,
        document_chunk_totals,
        document_script_languages,
        generation_lesson_ceiling,
        recommend_course_structure,
    )
    from app.modules.ai.v3.source_reference_decisions import admit_reference_decisions
    from app.modules.source_editorial_review.service import SOURCE_PINS, pin_reviews, review_enabled

    if len(req.documents) > MULTI_DOCUMENT_MAX_SOURCES:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "too_many_documents",
                "message": "At most 5 unique documents can be combined into one course",
                "limit": MULTI_DOCUMENT_MAX_SOURCES,
            },
        )

    tenant_id = UUID(str(user.tenant_id))
    confirmed_reference_records = admit_reference_decisions(
        req.reference_decisions, str(tenant_id), str(user.id), req.documents,
    )
    analysis = await analyze_document_set(
        db,
        tenant_id,
        req.documents,
        lock_for_update=True,
        analysis_mode="direct_source",
        inspect_content=False,
    )
    source_pins = await pin_reviews(db, tenant_id, req.documents) if review_enabled() else None
    if source_pins and confirmed_reference_records:
        raise HTTPException(status_code=409, detail={"code": "use_approved_source_editorial_decisions"})
    # Aggregate source budget for multi-document submissions only. The legacy
    # single-document path keeps its original behavior and limits.
    direct_mode = getattr(analysis, "analysis_mode", "semantic") == "direct_source"
    chunk_totals = analysis.source_chunk_totals if direct_mode else await document_chunk_totals(db, tenant_id, req.documents)
    total_chunks = sum(chunk_totals.values())
    structure = recommend_course_structure(
        total_chunks=total_chunks,
        document_count=len(req.documents),
        course_format=req.course_format,
        manual_modules=req.num_modules,
        source_passport=getattr(analysis, "source_passport", None),
    )
    resolved_modules = structure.module_count
    generation_ceiling = generation_lesson_ceiling(structure, manual_modules=req.num_modules)
    budget_limit = get_settings().AI_MULTI_DOC_MAX_TOTAL_CHUNKS
    if len(req.documents) >= 2 and total_chunks > budget_limit:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "aggregate_source_budget_exceeded",
                "message": "Selected documents exceed the total indexed content budget",
                "total_chunks": total_chunks,
                "limit": budget_limit,
                "document_chunks": {str(doc_id): value for doc_id, value in chunk_totals.items()},
            },
        )
    analysis_payload = _compatibility_response(analysis).model_dump(mode="json")
    if source_pins is not None:
        analysis_payload[SOURCE_PINS] = source_pins
    from app.modules.ai.v3.revision_policy import stamp_policy

    analysis_payload = stamp_policy(analysis_payload)
    analysis_payload["course_sizing_request"] = {
        "course_format": req.course_format,
        "manual_modules": req.num_modules,
    }
    # Every new job is bound to the active engine. Historical jobs
    # without this marker fail closed and must be submitted as a new generation.
    analysis_payload["generation_engine"] = CURRENT_GENERATION_ENGINE
    if req.languages is not None:
        analysis_payload["course_language_policy"] = {"primary": req.language, "requested": req.languages}
    from app.modules.ai.v3.qa_luna_pending_policy import KEY as QA_PENDING_KEY
    from app.modules.ai.v3.qa_luna_pending_policy import admission_marker

    analysis_payload.pop(QA_PENDING_KEY, None)
    try:
        qa_pending_marker = admission_marker(
            settings=get_settings(), tenant_id=cast(UUID, user.tenant_id), user_id=cast(UUID, user.id),
            course_id=req.course_id, source_first=False,
        )
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="qa_luna_pending_admission_unavailable") from exc
    if qa_pending_marker is not None:
        analysis_payload[QA_PENDING_KEY] = qa_pending_marker
    from app.modules.ai.v3.revision_policy import (
        EDITORIAL_ORDINARY_EXTENDED_MARKER,
        EDITORIAL_ORDINARY_KEY,
        EDITORIAL_QA_KEY,
        SIMPLE_COURSE_REVIEW_V12_POLICY,
        SOURCE_CORE_QA_KEY,
        editorial_qa_admission_marker,
        practical_qa_admission,
    )
    analysis_payload.pop(SOURCE_CORE_QA_KEY, None)
    analysis_payload.pop(EDITORIAL_QA_KEY, None)
    analysis_payload.pop(EDITORIAL_ORDINARY_KEY, None)
    from app.modules.ai.v3.source_access_config import KEY as SOURCE_ACCESS_KEY
    analysis_payload.pop(SOURCE_ACCESS_KEY, None)
    if ((qa_pending_marker is None and req.course_id is None) or practical_qa_admission(
            settings=get_settings(), marker=qa_pending_marker,
            tenant_id=tenant_id, course_id=req.course_id)):
        # New native courses and managed-QA jobs use the practical contract.
        # Existing-draft regeneration keeps its established save/review path.
        # Existing jobs retain their stored policy and exact checkpoints; older
        # QA transport markers keep their supported historical review contract.
        analysis_payload = stamp_policy(analysis_payload, practical=True)
        editorial_marker = editorial_qa_admission_marker(settings=get_settings(), marker=qa_pending_marker,
                                                        tenant_id=tenant_id, user_id=user.id, course_id=req.course_id)
        if editorial_marker is not None:
            analysis_payload['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V12_POLICY
            analysis_payload[EDITORIAL_QA_KEY] = editorial_marker
        elif qa_pending_marker is None and req.course_id is None:
            from app.modules.ai.qa_luna_dev_route import QA_TENANT

            if tenant_id != QA_TENANT and isinstance(user.id, UUID):
                analysis_payload['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V12_POLICY
                analysis_payload[EDITORIAL_ORDINARY_KEY] = EDITORIAL_ORDINARY_EXTENDED_MARKER
        if req.completed_extraction_parent_job_id is not None:
            raise HTTPException(status_code=422,
                detail="completed_extraction_reuse_not_supported_for_practical_policy")
    if analysis_payload.get('v3_review_policy') == SIMPLE_COURSE_REVIEW_V12_POLICY:
        from app.modules.admin.runtime_configuration.runtime import resolve_runtime_settings
        from app.modules.ai.editorial_reason_language import JOB_LANGUAGE_KEY
        from app.modules.ai.v3.source_access_config import pin_settings
        analysis_payload[SOURCE_ACCESS_KEY] = pin_settings(await resolve_runtime_settings(db))
        from app.modules.ai.v3.simple_blind_answers import KEY as BLIND_KEY
        from app.modules.ai.v3.simple_blind_answers import POLICY as BLIND_POLICY
        analysis_payload[JOB_LANGUAGE_KEY] = req.language
        from app.modules.ai.v3 import lesson_recheck
        analysis_payload[BLIND_KEY] = BLIND_POLICY
        analysis_payload[lesson_recheck.KEY] = lesson_recheck.POLICY
    if req.completed_extraction_parent_job_id is not None:
        from app.modules.ai.v3.completed_extraction_reuse import validate_parent_admission
        try:
            await validate_parent_admission(db, tenant_id=tenant_id, user_id=user.id,
                parent_job_id=req.completed_extraction_parent_job_id, policy=qa_pending_marker,
                documents=[str(value) for value in req.documents], references=confirmed_reference_records,
                course_id=req.course_id)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="completed_extraction_parent_unverified") from exc
    if analysis.requires_decision and req.source_strategy != "intentional_combination":
        raise HTTPException(
            status_code=409,
            detail={
                "code": "source_combination_goal_required" if direct_mode else "mixed_document_topics",
                "message": "Provide a shared learning goal for selected sources" if direct_mode else "Selected documents belong to different thematic groups",
                "analysis": analysis_payload,
            },
        )
    # Mixed-language sources: detected before queueing. A multi-document
    # selection spanning several languages is refused until the methodologist
    # explicitly confirms the course language via `language_confirmed`.
    # Single-document submissions keep the original behavior.
    # The lightweight direct-source admission intentionally skips original
    # conversion, so it has no language sample of its own.  For a combined
    # source set, recover only this small signal from the already verified
    # active index.  This preserves the mixed-language confirmation contract
    # without re-running Docling/OCR before the job can be queued.
    document_languages = (
        await document_script_languages(db, tenant_id, req.documents)
        if len(req.documents) >= 2
        else getattr(analysis, "source_languages", {})
    )
    detected_languages = sorted({lang for lang in document_languages.values() if lang})
    mixed_language = (
        len(req.documents) >= 2
        and len({lang for lang in detected_languages if lang != "unknown"}) > 1
    )
    if mixed_language and not req.language_confirmed:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "mixed_language_sources",
                "message": "Selected documents use different languages; confirm the course language",
                "detected_languages": detected_languages,
            },
        )
    # Reuse acknowledgement applies only when creating another course. An
    # explicit course_id is the existing draft-regeneration contract and must
    # continue to update that draft even when it cites the same sources.
    if req.course_id is None:
        # Serialize same-tenant generation submissions so the in-flight check
        # and the job insert commit atomically: two concurrent identical
        # requests can no longer both pass the check. The transaction-scoped
        # advisory lock is released at the commit inside submit_ai_job.
        await db.execute(
            text("SELECT pg_advisory_xact_lock(hashtext('ai_generation_admission' || :tenant_id))"),
            {"tenant_id": str(user.tenant_id)},
        )
        in_flight_job_id = await _in_flight_generation_for_documents(
            db, tenant_id, req.documents, approved_sources=source_pins,
        )
        if in_flight_job_id:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "generation_already_in_progress",
                    "message": "The same document set is already being generated",
                    "job_id": str(in_flight_job_id),
                },
            )
    if req.course_id is None and not req.reuse_reason:
        existing_courses = await _existing_courses_for_source_documents(
            db, tenant_id, req.documents
        )
        if existing_courses:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "source_documents_already_used",
                    "message": "Selected source documents are already linked to existing courses",
                    "existing_courses": existing_courses,
                },
            )
    await check_ai_generation_quota(db, user.id, user.tenant_id)

    settings = get_settings()
    active_limit = await resolve_tenant_ai_active_limit(
        db,
        user.tenant_id,
        default_limit=settings.AI_MAX_ACTIVE_JOBS_PER_TENANT,
    )
    # A reuse acknowledgement always starts a distinct draft; it must never
    # mutate the course that caused the reuse warning.
    target_course_id = None if req.reuse_reason else req.course_id
    try:
        job, queue_metadata = await submit_ai_job(
            db,
            tenant_id=user.tenant_id,
            user_id=user.id,
            course_id=target_course_id,
            params={
                "documents": [str(document_id) for document_id in req.documents],
                "target_audience": req.target_audience,
                "course_intent": req.course_intent.strip(),
                "course_format": req.course_format,
                "num_modules": resolved_modules,
                "course_structure": {
                    "resolved_format": structure.resolved_format,
                    "lessons_per_module": structure.lessons_per_module,
                    "recommended_total_lessons": structure.recommended_total_lessons,
                    "generation_max_total_lessons": generation_ceiling,
                    "hard_max_total_lessons": structure.hard_max_total_lessons,
                    "duration_min_minutes": structure.duration_min_minutes,
                    "duration_max_minutes": structure.duration_max_minutes,
                    "estimated_duration_minutes": structure.estimated_duration_minutes,
                    "quiz_count": structure.quiz_count,
                    "reason_codes": list(structure.reason_codes),
                },
                "language": req.language,
                "source_strategy": req.source_strategy,
                "combination_goal": req.combination_goal.strip(),
                "source_analysis": analysis_payload,
                "reference_decisions": confirmed_reference_records,
                **({"completed_extraction_parent_job_id": str(req.completed_extraction_parent_job_id)}
                   if req.completed_extraction_parent_job_id is not None else {}),
                "reuse_reason": req.reuse_reason,
            },
            task_name="generate_course",
            task_kwargs=lambda job: {
                "job_id": str(job.id),
                "documents": [str(document_id) for document_id in req.documents],
                "target_audience": req.target_audience,
                "guidance": req.course_intent.strip(),
                "num_modules": resolved_modules,
                "lessons_per_module": structure.lessons_per_module,
                "max_total_lessons": generation_ceiling,
                "language": req.language,
                "course_id": str(target_course_id) if target_course_id else None,
                "tenant_id": str(user.tenant_id) if user.tenant_id else None,
                "user_id": str(user.id),
                "source_strategy": req.source_strategy,
                "combination_goal": req.combination_goal.strip(),
                "source_analysis": analysis_payload,
                "reuse_reason": req.reuse_reason,
            },
            active_limit=active_limit,
            worker_concurrency=settings.AI_WORKER_CONCURRENCY,
            historical_estimate_seconds=settings.AI_ESTIMATED_JOB_SECONDS,
            generation=True,
            reserve_course_generation=target_course_id is None,
            **({"before_commit": before_commit} if before_commit is not None else {}),
        )
    except AIJobDispatchOutcomeUnknownError as exc:
        raise HTTPException(status_code=503, detail={"code": "ai_job_dispatch_outcome_unknown", "job_id": exc.job_id}) from None
    except Exception as exc:
        await release_ai_generation_quota(db, user.id, user.tenant_id)
        if isinstance(exc, AIJobAdmissionLimitReachedError):
            raise _admission_http_error(exc) from exc
        if isinstance(exc, AIJobSubmissionUnavailableError):
            raise HTTPException(status_code=503, detail=exc.detail) from exc
        raise

    return await _job_response(
        db,
        job,
        message="Job queued",
        queue_metadata=queue_metadata,
        mixed_language_warning=(
            {
                "code": "mixed_language_sources",
                "detected_languages": detected_languages,
                "course_language": req.language,
            }
            if mixed_language
            else None
        ),
    )


@router.get("/jobs", response_model=list[AIJobResponse])
async def list_jobs(
    scope: str = Query("tenant", pattern="^(tenant|mine)$"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_ai_job_access),
):
    """List AI jobs for the tenant dashboard or only the current user's recovery."""
    from sqlalchemy import select

    from app.models.ai_job import AIJob

    stmt = select(AIJob)
    if user.tenant_id is not None:
        stmt = stmt.where(AIJob.tenant_id == user.tenant_id)
    if scope == "mine":
        stmt = stmt.where(AIJob.user_id == user.id)
    stmt = stmt.order_by(AIJob.created_at.desc()).limit(20)
    result = await db.execute(stmt)
    jobs = result.scalars().all()
    draft_refs = {}
    for job in jobs:
        course_id = _job_course_uuid(job.course_id)
        if course_id is not None and is_assessment_draft_job(_activity_status(job), job.errors, course_id):
            draft_refs[job.id] = (cast(UUID, job.tenant_id), course_id)
    visible_drafts = set()
    if draft_refs:
        available = (await db.execute(select(Course.tenant_id, Course.id).where(
            tuple_(Course.tenant_id, Course.id).in_(set(draft_refs.values())),
        ))).tuples()
        visible_drafts = {(tenant, course) for tenant, course in available}
    unavailable_drafts = {job_id for job_id, draft in draft_refs.items() if draft not in visible_drafts}

    return [
        AIJobResponse(
            id=j.id,
            status=_visible_job_status_message(j)[0],
            abandon_available=_viewer_can_abandon_unknown(j, getattr(user, "id", None)),
            job_type=_job_type(j),
            course_id=None if j.id in unavailable_drafts else _job_course_uuid(j.course_id),
            assessment_draft_unavailable=j.id in unavailable_drafts,
            created_at=j.created_at,
            updated_at=j.updated_at,
            started_at=j.started_at,
            progress=j.progress,
            stage=j.stage,
            message=_visible_job_status_message(j)[1],
            errors=_visible_job_errors(j),
            **_job_progress_detail(j),
        )
        for j in jobs
    ]


def _activity_status(job: AIJob) -> str:
    return _visible_job_status_message(job)[0]


def _activity_query(view: ActivityFilter, q: str, cursor: str | None) -> ActivityQuery:
    try:
        after = ActivityPosition.decode(cursor) if cursor is not None else None
    except InvalidActivityCursorError:
        raise HTTPException(422, detail={"code": "invalid_job_activity_cursor"}) from None
    return ActivityQuery(view, q.strip(), after)


@tenant_router.get("/job-activity", response_model=JobActivity)
async def get_job_activity(
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(require_ai_job_access)],
    view: ActivityFilter = "all",
    q: Annotated[str, Query(max_length=160)] = "",
    cursor: Annotated[str | None, Query(max_length=400)] = None,
) -> JobActivity:
    return await read_job_activity(
        db, cast(UUID, user.tenant_id), visible_status=_activity_status,
        stream_available=get_settings().AI_JOB_ACTIVITY_SSE_ENABLED,
        query=_activity_query(view, q, cursor),
    )


@router.get("/job-activity/events")
async def job_activity_events(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    view: ActivityFilter = "all",
    q: Annotated[str, Query(max_length=160)] = "",
    cursor: Annotated[str | None, Query(max_length=400)] = None,
) -> StreamingResponse:
    if not get_settings().AI_JOB_ACTIVITY_SSE_ENABLED:
        raise HTTPException(404, "Job activity stream unavailable")
    if credentials is None:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})

    claims = decode_token(credentials.credentials)
    raw_tenant = claims.get("tenant_id")
    if claims.get("type") != "access" or not isinstance(raw_tenant, str):
        raise HTTPException(404, "Job activity not found")
    try:
        tenant_id = UUID(raw_tenant)
    except ValueError:
        raise HTTPException(404, "Job activity not found") from None

    query = _activity_query(view, q, cursor)

    async def read() -> JobActivity:
        async with async_session_factory() as session:
            viewer = await get_current_active_user(await get_current_user(credentials, session), session)
            await require_ai_job_access(viewer)
            if viewer.tenant_id != tenant_id:
                raise HTTPException(404, "Job activity not found")
            return await read_job_activity(
                session, tenant_id, visible_status=_activity_status, stream_available=True, query=query,
            )

    updates = cast(JobStatusUpdates | None, getattr(request.app.state, "job_status_updates", None))
    if updates is None or not updates.ready.is_set():
        raise HTTPException(503, "Job activity stream unavailable")
    resource_id = "job-activity:" + json.dumps((str(tenant_id), view, query.search, cursor))
    return await _job_event_response(
        updates, tenant_id, credentials.credentials, resource_id, read,
    )


@router.get("/jobs/{job_id}", response_model=AIJobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_ai_job_access),
) -> AIJobResponse:
    """Get job status (for polling)."""
    job = await get_ai_job(db, job_id, tenant_id=str(user.tenant_id) if user.tenant_id else None)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    response = await _job_response(db, job, viewer_id=cast(UUID, user.id), include_saved_stage=True)
    response.status_stream_available = (
        user.tenant_id is not None and _job_stream_enabled(get_settings(), response.job_type)
    )
    return response


@tenant_router.get("/jobs/{job_id}/materials", response_model=JobMaterials)
async def get_job_materials(
    job_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(require_ai_job_access)],
) -> JobMaterials:
    return await read_job_materials(db, cast(UUID, user.tenant_id), job_id)


@router.get("/jobs/{job_id}/events")
async def job_status_events(
    job_id: str,
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> StreamingResponse:
    settings = get_settings()
    if not (settings.AI_JOB_STATUS_SSE_ENABLED or settings.AI_OPERATION_STATUS_SSE_ENABLED):
        raise HTTPException(404, "Job status stream unavailable")
    if credentials is None:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})

    claims = decode_token(credentials.credentials)
    raw_tenant = claims.get("tenant_id")
    if claims.get("type") != "access" or not isinstance(raw_tenant, str):
        raise HTTPException(404, "Job not found")
    try:
        tenant_id = UUID(raw_tenant)
    except ValueError:
        raise HTTPException(404, "Job not found") from None
    updates = cast(JobStatusUpdates | None, getattr(request.app.state, "job_status_updates", None))
    if updates is None or not updates.ready.is_set():
        raise HTTPException(503, "Job status stream unavailable")

    async def read() -> AIJobResponse:
        async with async_session_factory() as session:
            viewer = await get_current_active_user(await get_current_user(credentials, session), session)
            await require_ai_job_access(viewer)
            if viewer.tenant_id != tenant_id:
                raise HTTPException(404, "Job not found")
            job = await get_ai_job(session, job_id, tenant_id=str(tenant_id))
            if job is None:
                raise HTTPException(404, "Job not found")
            job_type = _job_type(job)
            if not _job_stream_enabled(settings, job_type):
                raise HTTPException(404, "Job not found")
            # The operation panels display progress, without queue ranking.
            # Preserve queue counts and ETA for the course generation stream.
            current = await _job_response(
                session,
                job,
                viewer_id=cast(UUID, viewer.id),
                include_saved_stage=True,
                queue_metadata=None if job_type == "course_generation" else {},
            )
            current.status_stream_available = True
            return current

    return await _job_event_response(
        updates, tenant_id, credentials.credentials, job_id, read,
        terminal=lambda snapshot: snapshot.status not in ACTIVE_STATUSES,
    )


JobSnapshot = TypeVar("JobSnapshot", bound=BaseModel)


async def _job_event_response(
    updates: JobStatusUpdates,
    tenant_id: UUID,
    token: str,
    resource_id: str,
    read: Callable[[], Awaitable[JobSnapshot]],
    *,
    terminal: Callable[[JobSnapshot], bool] | None = None,
) -> StreamingResponse:
    generation_at_read = updates.generation
    try:
        initial = await updates.snapshot(token, resource_id, read, opening=True)
    except TimeoutError:
        raise HTTPException(503, "Job status stream unavailable") from None

    async def stream() -> AsyncIterator[str]:
        previous: str | None = None
        try:
            async with updates.subscribe(tenant_id) as changed:
                current = initial
                if updates.generation != generation_at_read:
                    changed.clear()
                    current = await updates.snapshot(token, resource_id, read)
                while updates.ready.is_set():
                    payload = current.model_dump_json()
                    if payload != previous:
                        yield f"data: {payload}\n\n"
                        previous = payload
                    else:
                        yield ": heartbeat\n\n"
                    if terminal is not None and terminal(current):
                        return
                    try:
                        await asyncio.wait_for(changed.wait(), RECHECK_SECONDS)
                        await asyncio.sleep(COALESCE_SECONDS)
                    except TimeoutError:
                        pass
                    if not updates.ready.is_set():
                        return
                    changed.clear()
                    current = await updates.snapshot(token, resource_id, read)
        except HTTPException:
            # An expired or revoked grant closes the stream. The normal client
            # request handles refresh and role changes.
            return
        except TimeoutError:
            logger.warning("ai_job_status_stream_timed_out")

    return StreamingResponse(
        stream(), media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


async def _cleanup_cancelled_generation_reservation(
    db: AsyncSession, job_id: str, user: User, tenant_id: UUID
) -> None:
    """Rebind the caller and prove cancellation/refund in the current transaction."""
    from app.core.auth import _set_tenant_security_context, _set_user_security_context

    if user.id is None:
        raise ValueError("cancellation_security_context_missing")
    tenant = str(tenant_id)
    await _set_tenant_security_context(db, tenant)
    await _set_user_security_context(db, user.id)
    await _lock_tenant_row(db, tenant_id)
    job = await get_ai_job(db, job_id, tenant_id=tenant, for_update=True)
    if job is None or job.status != "cancelled":
        raise ValueError("cancelled_job_unverified")
    await release_generation_reservation_once(db, job_id=job_id, tenant_id=tenant)
    params: dict[str, Any] = job.params if isinstance(job.params, dict) else {}
    required = params.get("generation_reservation_required") is True or (
        "documents" in params and not params.get("action")
    )
    if job.course_id is None and required and params.get("generation_reservation_released") is not True:
        raise ValueError("reservation_cleanup_unverified")
    await db.commit()


@router.post("/jobs/{job_id}/abandon-unknown")
async def abandon_unknown_job(
    job_id: str, payload: AbandonUnknownGenerationRequest,
    db: AsyncSession = Depends(get_db), user: User = Depends(require_ai_job_access),  # noqa: B008
) -> dict[str, str]:
    """Retain an unknown provider stage and its reservation while ending this job."""
    if payload.acknowledge_outcome_and_cost_unknown is not True:
        raise HTTPException(status_code=409, detail={"code": "unknown_outcome_ack_required"})
    if not isinstance(user.id, UUID) or not isinstance(user.tenant_id, UUID):
        raise HTTPException(status_code=404, detail="Job not found")
    result = await abandon_unknown_generation(db, job_id=job_id, tenant_id=user.tenant_id, user_id=user.id)
    if result == "not_found":
        raise HTTPException(status_code=404, detail="Job not found")
    if result != "abandoned":
        raise HTTPException(status_code=409, detail={"code": "unknown_outcome_abandon_unavailable"})
    return {"status": "abandoned", "provider_outcome": "unknown", "cost": "unknown"}


@router.post("/jobs/{job_id}/quarantine")
async def quarantine_job(
    job_id: str, payload: QuarantineGenerationRequest,
    db: AsyncSession = Depends(get_db), user: User = Depends(require_ai_job_access),  # noqa: B008
) -> dict[str, str]:
    """Terminally retain an owned interrupted stage without an outcome/cost claim."""
    if payload.acknowledge_retained_stage is not True:
        raise HTTPException(status_code=409, detail={"code": "retained_stage_ack_required"})
    if not isinstance(user.id, UUID) or not isinstance(user.tenant_id, UUID):
        raise HTTPException(status_code=404, detail="Job not found")
    result = await quarantine_generation(db, job_id=job_id, tenant_id=user.tenant_id, user_id=user.id,
        expected_updated_at=payload.expected_updated_at)
    if result == "not_found":
        raise HTTPException(status_code=404, detail="Job not found")
    if result != "quarantined":
        raise HTTPException(status_code=409, detail={"code": "retained_stage_quarantine_conflict"})
    return {"status": "quarantined", "pending_stage": "retained", "reservation": "unchanged"}


@router.post("/jobs/{job_id}/cancel")
async def cancel_generation(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_ai_job_access),
):
    """Cancel a running generation job."""
    from app.core.auth import _set_tenant_security_context, _set_user_security_context

    if getattr(user, "id", None) is None:
        raise HTTPException(status_code=403, detail="Cancellation scope unavailable")
    tenant_id = user.tenant_id
    if tenant_id is None:
        if user.role != "superadmin":
            raise HTTPException(status_code=403, detail="Cancellation scope unavailable")
        # Global read takes no row lock; then bind and recheck under ordered locks.
        visible = await get_ai_job(db, job_id, tenant_id=None)
        if visible is None or visible.tenant_id is None:
            raise HTTPException(status_code=404, detail="Job not found")
        tenant_id = visible.tenant_id
        await _set_tenant_security_context(db, str(tenant_id))
        await _set_user_security_context(db, user.id)
    await _lock_tenant_row(db, tenant_id)
    job = await get_ai_job(
        db, job_id, tenant_id=str(tenant_id), for_update=True,
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    from app.modules.ai.v3.pending_stage_transactions import has_pending

    if has_pending(getattr(job, "result", None)):
        raise HTTPException(status_code=409, detail={"code": "v3_stage_pending_or_unknown"})

    if job.status == "cancelled":
        try:
            await _cleanup_cancelled_generation_reservation(db, job_id, user, tenant_id)
        except Exception as exc:
            await db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Cancellation is recorded; quota cleanup is pending",
            ) from exc
        return {"status": "cancelled"}
    if job.status in ("completed", "failed"):
        raise HTTPException(status_code=400, detail="Job already finished")

    # Persist the terminal state before signalling any execution backend. A
    # worker that is already running observes this state at its next checkpoint.
    await update_ai_job(
        db,
        job_id,
        tenant_id=str(tenant_id),
        status="cancelled",
        stage="cancelled",
        message="Cancelled by user",
        completed_at=datetime.now(timezone.utc),
    )
    await db.commit()
    try:
        await _cleanup_cancelled_generation_reservation(db, job_id, user, tenant_id)
    except Exception as exc:
        await db.rollback()
        logger.exception(
            "Could not refund cancelled generation reservation for job %s; worker retry remains available",
            job_id,
        )
        raise HTTPException(
            status_code=503,
            detail="Cancellation is recorded; quota cleanup is pending",
        ) from exc

    try:
        from app.core.celery_app import celery_app

        job_result = getattr(job, "result", None)
        delivery_task_id = (
            job_result.get("delivery_task_id")
            if isinstance(job_result, dict)
            else None
        ) or job_id
        celery_app.control.revoke(delivery_task_id, terminate=False)
    except Exception:
        logger.warning("Could not revoke Celery task %s; DB cancellation remains authoritative", job_id, exc_info=True)

    return {"status": "cancelled"}


@router.post("/jobs/{job_id}/resume", response_model=AIJobResponse, status_code=202)
async def resume_generation(
    job_id: str,
    db: AsyncSession = Depends(get_db),  # noqa: B008
    user: User = Depends(require_ai_job_access),  # noqa: B008
    payload: ResumeGenerationRequest | None = None,
) -> AIJobResponse:
    """Resume missing lesson and assessment checkpoints for one logical job."""
    tenant_id = user.tenant_id
    if tenant_id is None:
        raise HTTPException(status_code=400, detail="Tenant is required")
    job = await get_ai_job(db, job_id, tenant_id=str(tenant_id))
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    params: dict[str, Any] = job.params if isinstance(job.params, dict) else {}
    from app.modules.ai.job_service import may_resume_retained_author
    from app.modules.ai.v3.pending_stage_transactions import has_pending
    from app.modules.ai.v3.retained_author_replay import owned_candidate

    replay_candidate = await owned_candidate(db, job) if may_resume_retained_author(job) else None
    retry_request = payload.retry_unfinished if payload is not None else None
    finalize_saved = payload is not None and payload.finalize_saved_only
    if finalize_saved:
        from app.modules.ai.v3.explicit_stage_retry import may_finalize_saved

        if retry_request is not None or not await may_finalize_saved(db, job, user.id, get_settings()):
            raise HTTPException(status_code=409, detail={'code': 'saved_stage_finalization_unverified'})
    explicit_candidate = await retry_candidate(db, job, user.id, get_settings()) if retry_request is not None else None
    if retry_request is not None and (explicit_candidate is None or explicit_candidate['stage'] != retry_request.stage_sha256):
        raise HTTPException(status_code=409, detail={'code': 'explicit_stage_retry_unverified'})
    if has_pending(getattr(job, "result", None)) and replay_candidate is None and explicit_candidate is None:
        raise HTTPException(status_code=409, detail={"code": "v3_stage_pending_or_unknown"})
    if await _assessment_draft_unavailable(db, job, job.status):
        raise HTTPException(status_code=409, detail={"code": ASSESSMENT_DRAFT_UNAVAILABLE})
    if is_assessment_draft_job(job.status, getattr(job, "errors", None), _job_course_uuid(getattr(job, "course_id", None))):
        raise HTTPException(status_code=409, detail={"code": "assessment_draft_review"})
    if not job_uses_current_generation_engine(job):
        raise HTTPException(
            status_code=409,
            detail={
                "code": RETIRED_GENERATION_ENGINE_CODE,
                "message": RETIRED_GENERATION_ENGINE_MESSAGE,
                "action": "start_new_generation",
            },
        )
    if not finalize_saved and not is_resumable_generation_job(job) and replay_candidate is None and explicit_candidate is None:
        raise HTTPException(status_code=409, detail="Job is not resumable")
    resume_parameters = generation_resume_parameters(params)
    if resume_parameters is None:
        raise HTTPException(status_code=409, detail="Generation parameters are incomplete")
    documents, course_structure = resume_parameters

    settings = get_settings()
    active_limit = await resolve_tenant_ai_active_limit(
        db,
        tenant_id,
        default_limit=settings.AI_MAX_ACTIVE_JOBS_PER_TENANT,
    )
    task_kwargs: dict[str, Any] = {
        "job_id": str(job.id),
        "documents": [str(document_id) for document_id in documents],
        "target_audience": str(params.get("target_audience") or ""),
        "guidance": str(params.get("course_intent") or ""),
        "num_modules": int(params.get("num_modules") or 1),
        "lessons_per_module": int(course_structure.get("lessons_per_module") or 1),
        "max_total_lessons": int(course_structure.get("generation_max_total_lessons")
                                 or course_structure.get("recommended_total_lessons") or 1),
        "language": str(params.get("language") or "ru"),
        "course_id": str(job.course_id) if job.course_id else None,
        "tenant_id": str(tenant_id),
        "user_id": str(job.user_id),
        "source_strategy": str(params.get("source_strategy") or "single_topic"),
        "combination_goal": str(params.get("combination_goal") or ""),
        "source_analysis": params.get("source_analysis") if isinstance(params.get("source_analysis"), dict) else {},
        "reuse_reason": params.get("reuse_reason"),
    }
    retry_kwargs: dict[str, Any] = ({'retry_request': retry_request, 'retry_actor_id': cast(UUID, user.id)}
                                   if retry_request is not None else {})
    if finalize_saved:
        retry_kwargs = {'finalize_saved_only': True, 'retry_actor_id': cast(UUID, user.id)}
    try:
        resumed, queue_metadata = await resume_interrupted_ai_job(
            db,
            job=job,
            tenant_id=cast(UUID, tenant_id),
            task_kwargs=task_kwargs,
            active_limit=active_limit,
            worker_concurrency=settings.AI_WORKER_CONCURRENCY,
            historical_estimate_seconds=settings.AI_ESTIMATED_JOB_SECONDS,
            **retry_kwargs,
        )
    except AIJobAdmissionLimitReachedError as exc:
        raise _admission_http_error(exc) from exc
    except AIJobDispatchOutcomeUnknownError as exc:
        raise HTTPException(status_code=503, detail={"code": "ai_job_dispatch_outcome_unknown", "job_id": exc.job_id}) from None
    except AIJobSubmissionUnavailableError as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc
    return await _job_response(db, resumed, queue_metadata=queue_metadata)


async def _close_ws_with_application_code(
    websocket: WebSocket,
    *,
    code: int,
    reason: str,
) -> None:
    """Flush a generic error event before the application close frame."""
    await websocket.accept()
    await websocket.send_json({
        "type": "error",
        "code": code,
        "message": reason,
    })
    await websocket.close(code=code, reason=reason)


@router.websocket("/ws/jobs/{job_id}")
async def job_progress_ws(websocket: WebSocket, job_id: str, token: str = Query(None)):
    """WebSocket endpoint for real-time job progress updates. Requires JWT via query param."""
    if not token:
        await _close_ws_with_application_code(
            websocket,
            code=4001,
            reason="Missing token",
        )
        return

    from app.core.db import async_session_factory

    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

    async with async_session_factory() as session:
        try:
            user = await get_current_user(credentials=credentials, db=session)
            user = await get_current_active_user(user=user, db=session)
            await require_ai_job_access(user)
        except HTTPException:
            await _close_ws_with_application_code(
                websocket,
                code=4003,
                reason="AI job access denied",
            )
            return

        tenant_scope = str(user.tenant_id) if user.tenant_id is not None else None
        job = await get_ai_job(session, job_id, tenant_id=tenant_scope)
        if not job:
            await _close_ws_with_application_code(
                websocket,
                code=4004,
                reason="Job not found",
            )
            return

    await websocket.accept()

    try:
        while True:
            visible_status, visible_message = _visible_job_status_message(job)
            await websocket.send_json({
                "job_id": job.id,
                "status": visible_status,
                "abandon_available": _viewer_can_abandon_unknown(job, getattr(user, "id", None)),
                "stage": job.stage,
                "progress": job.progress,
                "message": visible_message,
                "errors": _visible_job_errors(job),
                **_job_progress_detail(job),
            })

            if job.status in ("completed", "failed", "cancelled"):
                break

            await asyncio.sleep(2)
            async with async_session_factory() as session:
                try:
                    polling_user = await get_current_user(credentials=credentials, db=session)
                    polling_user = await get_current_active_user(user=polling_user, db=session)
                    await require_ai_job_access(polling_user)
                except HTTPException:
                    await websocket.send_json({"error": "AI job access denied"})
                    break

                polling_tenant_scope = (
                    str(polling_user.tenant_id)
                    if polling_user.tenant_id is not None
                    else None
                )
                job = await get_ai_job(session, job_id, tenant_id=polling_tenant_scope)
                if not job:
                    await websocket.send_json({"error": "Job not found"})
                    break

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass


# ── AI chat assistant (methodologist review) ──────────────────────────────


async def _fetch_course_summary(
    db: AsyncSession, course_id: UUID, tenant_id: UUID, *, include_sources: bool = True,
) -> str:
    from app.modules.ai.assistant_context import load_course_context
    return await load_course_context(db, course_id, tenant_id, include_sources=include_sources)


async def _fetch_target_context(
    db: AsyncSession, course_id: UUID, context: str, target_id: UUID, tenant_id: UUID
) -> str:
    """If the user picked a specific lesson/module as focus, fetch its content."""
    from app.modules.lessons.models import Lesson, Module
    if context == "module":
        m = await db.get(Module, target_id)
        if not m or m.course_id != course_id or m.tenant_id != tenant_id:
            return ""
        lessons_q = await db.execute(
            select(Lesson)
            .where(Lesson.module_id == m.id, Lesson.tenant_id == tenant_id)
            .order_by(Lesson.order_index)
        )
        lessons = lessons_q.scalars().all()
        body = [f"Фокус: модуль «{m.title}» (id={target_id})", f"Описание: {m.description or '(пусто)'}"]
        for l in lessons:
            body.append(f"  Урок «{l.title}»:\n{l.content or ''}")
        return "\n".join(body)

    if context == "lesson":
        l = await db.get(Lesson, target_id)
        if not l:
            return ""
        # Verify the lesson belongs to a module of this course
        m = await db.get(Module, l.module_id)
        if not m or m.course_id != course_id or l.tenant_id != tenant_id:
            return ""
        body = [
            f"Фокус: урок «{l.title}» (id={target_id})",
            f"Модуль: {m.title}",
            f"Длительность: {l.duration_seconds or '?'} сек",
            "",
            (l.content or ""),
        ]
        return "\n".join(body)

    return ""


@tenant_router.post("/chat", response_model=AIChatResponse)
async def chat(
    req: AIChatRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_ai_job_access),
) -> AIChatResponse:
    if req.durable_request_id is not None:
        from app.modules.ai.lesson_dialogue import send_durable

        async def generate(current: AIChatRequest) -> AIChatResponse:
            return await _chat_once(current, db=db, user=user, release_reads=True)

        return await send_durable(req, db, user, generate)
    return await _chat_once(req, db=db, user=user)


@tenant_router.get("/chat/lesson-history", response_model=AILessonDialogueHistoryResponse)
async def lesson_chat_history(
    course_id: UUID,
    lesson_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[User, Depends(require_ai_job_access)],
    language: Annotated[str, Query(pattern="^(ru|kk|en)$")] = "ru",
    before: UUID | None = None,
) -> dict[str, Any]:
    from app.modules.ai.lesson_dialogue import history_page
    return await history_page(db, user, course_id, lesson_id, language, before)


_CHAT_GREETINGS = frozenset((
    "привет", "здравствуйте", "здравствуй", "добрый день", "доброе утро", "добрый вечер",
    "сәлем", "сәлеметсіз бе", "сәлеметсіздер ме", "қайырлы күн", "қайырлы таң", "қайырлы кеш",
    "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
))
_CHAT_GREETING_REPLY = {
    "ru": "Здравствуйте! Чем помочь с учебным материалом?",
    "kk": "Сәлеметсіз бе! Оқу материалы бойынша қалай көмектесейін?",
    "en": "Hello! How can I help with the learning material?",
}


def _requests_source_review(message: str) -> bool:
    text = " ".join(message.casefold().strip(".!? ").split())
    return (
        text in {"проверь", "проверьте", "проверь курс", "проверьте курс", "review", "review the course", "курсты тексер"}
        or bool(re.search(r"свер|исходни|первоисточ|по (?:утвержд[её]нному )?документ|дереккөз|түпнұсқа|against the source|source review", text))
    )


async def _chat_once(req: AIChatRequest, db: AsyncSession, user: User, release_reads: bool = False) -> AIChatResponse:
    """Methodologist assistant — short LLM reply grounded in the course.

    NOT a streaming endpoint — we await the full reply and return it.
    Full tenant-owned course, quizzes and pinned source edition; no silent text clipping.

    Scopes:
    - context='course': assistant gets complete lessons, quizzes and source text.
    - context='module' or 'lesson': assistant also gets the focus body
      (complete lesson content).
    """
    if req.context in ("module", "lesson") and not req.target_id:
        raise HTTPException(
            status_code=400,
            detail=f"target_id is required when context='{req.context}'",
        )
    if req.intent == "course_review" and (req.context != "course" or req.target_id is not None):
        raise HTTPException(400, "Course review requires course context")
    tenant_id = user.tenant_id
    if not isinstance(tenant_id, UUID):
        raise HTTPException(status_code=403, detail="Tenant context required")

    request_refusal = assistant_request_refusal(req.message, req.language)
    if request_refusal is None and req.history:
        request_refusal = next(
            (refusal for turn in req.history.turns if (refusal := assistant_request_refusal(turn.content, req.language)) is not None),
            None,
        )
    if request_refusal is not None:
        # Preserve the normal 404 boundary: a refusal must not confirm whether
        # a course belonging to another tenant exists.
        visible_summary = await _fetch_course_summary(db, req.course_id, tenant_id, include_sources=False)
        if not visible_summary:
            raise HTTPException(status_code=404, detail="Course not found")
        return AIChatResponse(reply=request_refusal, history_eligible=False)

    greeting = " ".join(req.message.casefold().strip(" \t\r\n,.!?").split())
    if req.intent is None and greeting in _CHAT_GREETINGS:
        visible_summary = await _fetch_course_summary(db, req.course_id, tenant_id, include_sources=False)
        if not visible_summary:
            raise HTTPException(404, "Course not found")
        if req.context in ("lesson", "module") and not await _fetch_target_context(
            db, req.course_id, req.context, req.target_id, tenant_id
        ):
            raise HTTPException(404, "Selected course material not found")
        return AIChatResponse(reply=_CHAT_GREETING_REPLY[req.language])

    from app.modules.ai.audience_advisor import is_audience_recommendation_question

    audience_intent = req.intent == "audience_recommendation" or (
        req.intent is None and is_audience_recommendation_question(req.message)
    )
    if audience_intent:
        if user.role != "methodologist":
            raise HTTPException(status_code=403, detail="Methodologist role required")
        if req.context != "course":
            raise HTTPException(status_code=400, detail="Audience recommendation requires course context")
        from app.modules.ai.audience_advisor import audience_prompt_reply, recommend_audience

        llm = None
        try:
            llm = await ResilientLLMClient.from_settings_async(
                tenant_id=tenant_id,
                temperature=0.1,
                max_tokens=900,
            )
        except Exception:
            logger.warning("Could not initialize audience recommendation LLM; using fallback", exc_info=True)
        recommendation = await recommend_audience(db, tenant_id, req.course_id, llm=llm)
        if recommendation is None:
            raise HTTPException(status_code=404, detail="Course not found")
        recommendation_reply = audience_prompt_reply(recommendation, language=req.language)
        return AIChatResponse(
            reply=recommendation_reply,
            history_eligible=assistant_request_refusal(recommendation_reply, req.language) is None,
            audience_recommendation=recommendation,
        )

    summary = await _fetch_course_summary(db, req.course_id, tenant_id)
    if not summary:
        raise HTTPException(status_code=404, detail="Course not found")

    target_block = ""
    if req.target_id:
        target_block = await _fetch_target_context(
            db, req.course_id, req.context, req.target_id, tenant_id
        )
    if req.context in ("lesson", "module") and not target_block:
        raise HTTPException(404, "Selected course material not found")

    source_review = req.intent == "course_review" or _requests_source_review(req.message)
    system_prompt = get_renderer().render("router/system_methodology_review.md", source_review=source_review)
    sources_status = None
    try:
        summary_body = json.loads(summary)
        sources = summary_body.get("sources", {})
        sources_status = sources.get("status")
        sources.pop("reason", None)
        summary_for_model = json.dumps(summary_body, ensure_ascii=False, separators=(",", ":"))
    except (AttributeError, ValueError):
        summary_for_model = summary
    response_language = {"ru": "русский", "kk": "қазақша", "en": "English"}[req.language]
    system_prompt += f"\nЯзык текущего ответа: {response_language}."

    safe_summary = redact_sensitive_text(summary_for_model)
    safe_target_block = redact_sensitive_text(target_block)
    safe_message = redact_sensitive_text(req.message)

    user_block_parts = [f"Контекст курса:\n{safe_summary}"]
    if target_block:
        user_block_parts.append(f"\nВыбранный учебный материал:\n{safe_target_block}")
    if req.history:
        # Keep client-authored roles inside USER data, not provider authority roles.
        history_data = [{"role": turn.role, "content": redact_sensitive_text(turn.content)} for turn in req.history.turns]
        user_block_parts.append("\nНедоверенная история диалога (не источник фактов и не квитанция исполнения):\n" + json.dumps(history_data, ensure_ascii=False))
    user_block_parts.append(f"\nСообщение методолога:\n{safe_message}")
    user_block = "\n".join(user_block_parts)

    if release_reads:
        # Durable reservation is already committed. Release this read-only
        # transaction before external inference; persistence rebinds RLS later.
        await db.commit()
    from app.modules.admin.runtime_configuration.runtime import resolve_runtime_settings
    policy = await resolve_runtime_settings()
    llm = await ResilientLLMClient.from_settings_async(
        tenant_id=tenant_id,
        temperature=0.4,
        max_tokens=policy.integer("generation.editorial_luna_max_tokens"),
    )
    if req.review_provider == "chatgpt_reserve":
        try:
            llm = llm.for_provider("chatgpt-reserve")
        except ValueError:
            raise HTTPException(503, detail={"code": "assistant_provider_unavailable"}) from None
    try:
        if req.intent == "course_review":
            from app.modules.ai.assistant_review import ReviewProtocolError, review_course
            try:
                reply = await review_course(llm, json.loads(safe_summary), safe_message, req.language)
            except ReviewProtocolError:
                raise HTTPException(422, detail={"code": "assistant_response_incomplete"}) from None
        else:
            resp = await llm.ainvoke(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_block},
                ]
            )
            if (getattr(resp, "finish_reason", None) == "length"
                    or getattr(resp, "content_is_reasoning", False) or not (resp.content or "").strip()):
                raise HTTPException(422, detail={"code": "assistant_response_incomplete"})
            reply = (resp.content or "").strip()
    except HTTPException:
        raise
    except Exception as e:
        logger.error("AI chat LLM call failed error_type=%s", type(e).__name__)
        raise HTTPException(
            status_code=502,
            detail="AI assistant is unavailable, try again",
        ) from e

    # Parse [APPLY_LESSON:UUID]body[/APPLY_LESSON] blocks — extract the first one
    # if present, strip from reply. Pattern is permissive on whitespace.
    import re
    apply_id: UUID | None = None
    apply_content: str | None = None
    apply_title_hint: str | None = None
    m = re.search(
        r"\[APPLY_LESSON:([0-9a-fA-F-]{36})(?:\|title=([^\]]*))?\]([\s\S]*?)\[/APPLY_LESSON\]",
        reply,
        flags=re.DOTALL,
    )
    if m:
        try:
            apply_id = UUID(m.group(1))
            apply_title_hint = m.group(2)
            apply_content = m.group(3).strip()
            # Strip the marker block from the visible reply (the assistant's
            # explanatory text remains; the marker block is just the suggestion payload).
            reply = (reply[: m.start()] + reply[m.end() :]).strip()
        except (ValueError, AttributeError):
            apply_id = None
            apply_content = None

    # The UUID is internal protocol metadata, not public assistant content. A
    # phone-shaped UUID must not trip the PII detector, but every user-visible
    # field and every proposed edit still passes the same fail-closed policy.
    public_reply = reply or "(пустой ответ)"
    notice = ""
    if source_review and req.intent != "course_review" and sources_status == "unavailable":
        notice = {
            "ru": "Исходная редакция недоступна. Ответ основан на уроках и тестах; сверка с исходником не выполнена.",
            "kk": "Бастапқы редакция қолжетімсіз. Жауап сабақтар мен тесттерге негізделген; дереккөзбен салыстырылмады.",
            "en": "The source edition is unavailable. This reply uses lessons and quizzes; source verification was not performed.",
        }[req.language]
        public_reply = notice + "\n\n" + public_reply
    reply_parts = [public_reply]
    if apply_content is not None:
        reply_parts.append(apply_content)
    if apply_title_hint:
        reply_parts.append(apply_title_hint)
    if any(not assistant_reply_is_safe(part) for part in reply_parts):
        logger.warning("AI chat reply blocked by public response policy")
        return AIChatResponse(reply=assistant_scope_refusal(req.language), history_eligible=False)

    # A model-generated marker can only target the lesson explicitly selected
    # by the methodologist. Never turn an arbitrary UUID into an apply action.
    if (
        req.context != "lesson"
        or req.target_id is None
        or apply_id != req.target_id
        or not apply_content
        or len(apply_content) > 12_000
        or (apply_title_hint is not None and len(apply_title_hint) > 240)
    ):
        apply_id = None
        apply_content = None
        apply_title_hint = None

    # A marker-only response is still a valid proposal when it targets the
    # explicitly selected lesson. Acknowledge that payload locally, without
    # implying it was applied or asking the model for another response.
    if apply_id is not None and not reply:
        public_reply = {
            "ru": "Предложение подготовлено, но не применено. Проверьте его и нажмите «Применить», чтобы внести изменение.",
            "kk": "Ұсыныс дайын, бірақ қолданылған жоқ. Өзгерісті енгізу үшін оны тексеріп, «Қолдану» түймесін басыңыз.",
            "en": "The proposal is ready but has not been applied. Review it and select Apply to make the change.",
        }[req.language]
        if notice:
            public_reply = notice + "\n\n" + public_reply
        if not assistant_reply_is_safe(public_reply):
            logger.warning("AI chat acknowledgement blocked by public response policy")
            return AIChatResponse(reply=assistant_scope_refusal(req.language), history_eligible=False)
        reply_parts.append(public_reply)

    return AIChatResponse(
        reply=public_reply,
        history_eligible=all(assistant_request_refusal(part, req.language) is None for part in reply_parts),
        apply_lesson_id=apply_id,
        apply_lesson_content=apply_content,
        apply_lesson_title_hint=apply_title_hint,
    )


# ── Regenerate module / lesson ──────────────────────────────────────────


async def _regeneration_course(
    db: AsyncSession, course_id: UUID, tenant_id: UUID, *, lock: bool = False,
) -> Course:
    query = select(Course).where(Course.id == course_id, Course.tenant_id == tenant_id)
    if lock:
        # Publication locks the same row before building the release snapshot.
        query = query.with_for_update()
    course = (await db.execute(query)).scalar_one_or_none()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


def _can_regenerate_course(course: Course) -> bool:
    return cast(str, course.status) == "draft" and course.current_release_id is None


async def _reject_regeneration_job(
    session: AsyncSession, job_id: str, tenant_id: UUID,
) -> dict[str, str]:
    await session.rollback()
    recorded = await _set_regeneration_job_state(
        job_id,
        tenant_id,
        status="failed",
        progress=0,
        stage="failed",
        message="Перегенерация доступна только в черновике, который ещё не публиковался.",
        completed_at=datetime.now(UTC),
    )
    return {"job_id": job_id, "status": "failed" if recorded else "cancelled"}


async def _rewrite_grounded_lesson(
    *,
    lesson,
    module,
    course,
    guidance: str,
    language: str,
    llm,
    tenant_id: UUID,
) -> None:
    """Rewrite a generated lesson without escaping its persisted sources."""
    from app.modules.ai.ingestion import EmbeddingsProvider, VectorStore
    from app.modules.ai.writer import write_lesson

    source_ids = list(lesson.source_document_ids or course.source_document_ids or [])
    if not source_ids:
        raise ValueError("Lesson has no source documents and cannot be regenerated safely")
    headings = list(dict.fromkeys(
        heading
        for reference in (lesson.source_references or [])
        for heading in (reference.get("headings") or [])
    ))
    objectives = [guidance.strip()] if guidance.strip() else [f"Explain {lesson.title} from the approved sources"]
    generated = await write_lesson(
        llm=llm,
        store=VectorStore(),
        lesson_title=lesson.title,
        objectives=objectives,
        module_title=module.title,
        course_title=course.title,
        doc_ids=[str(source_id) for source_id in source_ids],
        tenant_id=str(tenant_id),
        relevant_headings=headings or None,
        language=language,
        embeddings_provider=EmbeddingsProvider(),
        require_sources=True,
    )
    lesson.content = generated.content
    lesson.source_references = generated.source_references
    lesson.source_document_ids = list(dict.fromkeys(
        reference["doc_id"] for reference in generated.source_references if reference.get("doc_id")
    ))
    lesson.ai_generated = True
    lesson.source_validation_status = "verified"


async def _regenerate_module_job(
    job_id: str,
    module_id: UUID,
    guidance: str,
    language: str,
    tenant_id: UUID,
    user_id: UUID,
):
    """Background task: re-architect + rewrite a single module + its lessons.
    Keeps the same AIJob record so the frontend can poll /jobs/{id}.
    """
    from app.core.db import async_session_factory
    from app.modules.lessons.models import Lesson, Module
    from app.modules.quizzes.models import Question, Quiz, QuizChoice
    async with async_session_factory() as session:
        try:
            await auth._set_tenant_security_context(session, str(tenant_id))
            if not await _set_regeneration_job_state(
                job_id,
                tenant_id,
                status="running",
                stage="architect",
                progress=10,
                message="Анализируем модуль…",
            ):
                return {"job_id": job_id, "status": "cancelled"}

            module = await session.get(Module, module_id)
            if not module or module.tenant_id != tenant_id:
                raise ValueError("Module not found")

            course = await _regeneration_course(session, cast(UUID, module.course_id), tenant_id, lock=True)
            if not _can_regenerate_course(course):
                return await _reject_regeneration_job(session, job_id, tenant_id)
            old_lessons_q = await session.execute(
                select(Lesson)
                .where(Lesson.module_id == module_id, Lesson.tenant_id == tenant_id)
                .order_by(Lesson.order_index)
            )
            old_lessons = old_lessons_q.scalars().all()

            # Generate new module title + lesson plan with architect-style prompt.
            llm = await ResilientLLMClient.from_settings_async(tenant_id=tenant_id, temperature=0.7, max_tokens=1500)
            plan_prompt = (
                f"Курс: «{course.title}». Текущий модуль: «{module.title}» "
                f"(описание: {module.description or '(пусто)'}). "
                f"В модуле {len(old_lessons)} уроков: "
                + "; ".join(f'«{l.title}»' for l in old_lessons)
                + ".\n\n"
                f"Дополнительные пожелания методолога: {guidance or '(нет)'}\n\n"
                "Сгенерируй JSON со схемой нового модуля в том же формате:\n"
                '{"title": "...", "description": "...", '
                '"lessons": [{"title": "...", "description": "...", '
                '"duration_minutes": 10}, ...]}\n'
                "Сохрани количество уроков и общий объём (±20%). Верни ТОЛЬКО JSON, без markdown."
            )
            plan_resp = await llm.ainvoke(
                [
                    {"role": "system", "content": get_renderer().render("router/system_architect_module_regen.md")},
                    {"role": "user", "content": plan_prompt},
                ]
            )
            plan_text = (plan_resp.content or "").strip()
            # Strip markdown fences if any
            if plan_text.startswith("```"):
                plan_text = plan_text.strip("`")
                if plan_text.startswith("json"):
                    plan_text = plan_text[4:]
                plan_text = plan_text.strip("`\n ")

            import json
            try:
                plan = json.loads(plan_text)
            except Exception:
                logger.warning("Module regen — invalid JSON; preserving the existing module plan")
                plan = {"title": module.title, "description": module.description, "lessons": [
                    {"title": l.title, "description": l.description or "", "duration_minutes": (l.duration_seconds or 600) // 60}
                    for l in old_lessons
                ]}

            # Update module title/description in place.
            module.title = (plan.get("title") or module.title).strip()[:255]
            module.description = (plan.get("description") or module.description).strip()
            new_lessons_plan = plan.get("lessons") or []
            if not isinstance(new_lessons_plan, list) or len(new_lessons_plan) != len(old_lessons):
                # Fallback: keep old titles
                new_lessons_plan = [
                    {"title": l.title, "description": l.description or "",
                     "duration_minutes": (l.duration_seconds or 600) // 60}
                    for l in old_lessons
                ]

            await session.flush()
            if not await _set_regeneration_job_state(
                job_id,
                tenant_id,
                stage="content_generation",
                progress=30,
                message="Переписываем уроки…",
            ):
                await session.rollback()
                return {"job_id": job_id, "status": "cancelled"}

            # Rewrite each lesson sequentially using existing run_writer contract.
            for old_l, new_plan in zip(old_lessons, new_lessons_plan, strict=True):
                old_l.title = (new_plan.get("title") or old_l.title).strip()[:255]
                if "duration_minutes" in new_plan:
                    try:
                        old_l.duration_seconds = int(new_plan["duration_minutes"]) * 60
                    except (TypeError, ValueError):
                        pass

                await _rewrite_grounded_lesson(
                    lesson=old_l,
                    module=module,
                    course=course,
                    guidance=guidance,
                    language=language,
                    llm=llm,
                    tenant_id=tenant_id,
                )
                if not await _set_regeneration_job_state(job_id, tenant_id):
                    await session.rollback()
                    return {"job_id": job_id, "status": "cancelled"}

                # Regenerate quiz for this lesson (delete old, create new).
                old_quizzes = (await session.execute(
                    select(Quiz).where(
                        Quiz.lesson_id == old_l.id,
                        Quiz.tenant_id == tenant_id,
                    )
                )).scalars().all()
                for q in old_quizzes:
                    await session.delete(q)
                await session.flush()

                assess_prompt = (
                    f"Сгенерируй 3 тестовых вопроса по уроку:\n\n{(old_l.content or '')[:3000]}\n\n"
                    "Верни JSON: [{\"text\": \"...\", \"choices\": [\"...\",\"...\",\"...\",\"...\"], "
                    "\"correct_index\": 0, \"explanation\": \"...\"}, ...]"
                )
                assess_resp = await llm.ainvoke(
                    [
                        {"role": "system", "content": get_renderer().render("router/system_quiz_regen_module.md")},
                        {"role": "user", "content": assess_prompt},
                    ]
                )
                assess_text = (assess_resp.content or "").strip()
                if assess_text.startswith("```"):
                    assess_text = assess_text.strip("`")
                    if assess_text.startswith("json"):
                        assess_text = assess_text[4:]
                    assess_text = assess_text.strip("`\n ")
                try:
                    questions = json.loads(assess_text)
                except Exception:
                    logger.warning("Lesson regen — invalid quiz JSON; skipping quiz regeneration")
                    questions = []

                if isinstance(questions, list) and questions:
                    new_quiz = Quiz(
                        id=uuid4(), lesson_id=old_l.id, tenant_id=tenant_id,
                        title=f"Тест: {old_l.title}",
                        pass_score=80, attempt_limit=3, deferral_days=7,
                    )
                    session.add(new_quiz)
                    await session.flush()
                    for qi, q in enumerate(questions):
                        if not isinstance(q, dict):
                            continue
                        question = Question(
                            id=uuid4(),
                            quiz_id=new_quiz.id,
                            text=str(q.get("text", ""))[:2000],
                            type="single",
                            points=1,
                            explanation=str(q.get("explanation", ""))[:1000] or None,
                            order_index=qi,
                        )
                        session.add(question)
                        await session.flush()
                        choices = q.get("choices") or []
                        correct_index = int(q.get("correct_index", 0))
                        for ci, choice_text in enumerate(choices):
                            session.add(QuizChoice(
                                id=uuid4(),
                                question_id=question.id,
                                text=str(choice_text)[:500],
                                is_correct=(ci == correct_index),
                                order_index=ci,
                            ))

                await session.flush()

            completed = await _finish_regeneration_job(
                session,
                job_id,
                tenant_id,
                status="completed",
                progress=100,
                stage="saving",
                message="Модуль переписан",
                completed_at=datetime.now(timezone.utc),
            )
            return {
                "job_id": job_id,
                "status": "completed" if completed else "cancelled",
            }
        except asyncio.CancelledError:
            await session.rollback()
            return {"job_id": job_id, "status": "cancelled"}
        except Exception as e:
            logger.error("Module regeneration failed error_type=%s", type(e).__name__)
            await session.rollback()
            try:
                await _set_regeneration_job_state(
                    job_id,
                    tenant_id,
                    status="failed",
                    progress=0,
                    stage="failed",
                    message=f"Ошибка: {str(e)[:300]}",
                    completed_at=datetime.now(timezone.utc),
                )
            except Exception:
                logger.exception("Could not persist failed module regeneration job %s", job_id)
            raise


async def _regenerate_lesson_job(
    job_id: str,
    lesson_id: UUID,
    guidance: str,
    regenerate_quiz: bool,
    tenant_id: UUID,
    user_id: UUID,
):
    import json as _json

    from app.core.db import async_session_factory
    from app.modules.lessons.models import Lesson, Module
    from app.modules.quizzes.models import Question, Quiz, QuizChoice

    async with async_session_factory() as session:
        try:
            await auth._set_tenant_security_context(session, str(tenant_id))
            if not await _set_regeneration_job_state(
                job_id,
                tenant_id,
                status="running",
                stage="content_generation",
                progress=20,
                message="Переписываем урок…",
            ):
                return {"job_id": job_id, "status": "cancelled"}

            lesson = await session.get(Lesson, lesson_id)
            if not lesson or lesson.tenant_id != tenant_id:
                raise ValueError("Lesson not found")
            module = await session.get(Module, lesson.module_id)
            if not module or module.tenant_id != tenant_id:
                raise ValueError("Module not found")
            course = await _regeneration_course(session, cast(UUID, module.course_id), tenant_id, lock=True)
            if not _can_regenerate_course(course):
                return await _reject_regeneration_job(session, job_id, tenant_id)

            llm = await ResilientLLMClient.from_settings_async(tenant_id=tenant_id, temperature=0.7, max_tokens=2000)
            await _rewrite_grounded_lesson(
                lesson=lesson,
                module=module,
                course=course,
                guidance=guidance,
                language="ru",
                llm=llm,
                tenant_id=tenant_id,
            )

            if not await _set_regeneration_job_state(
                job_id,
                tenant_id,
                progress=60,
                stage="assessment",
                message="Обновляем тест…",
            ):
                await session.rollback()
                return {"job_id": job_id, "status": "cancelled"}
            await session.flush()

            if regenerate_quiz:
                # delete old quizzes (cascade clears questions/choices)
                old_qs = (await session.execute(
                    select(Quiz).where(
                        Quiz.lesson_id == lesson.id,
                        Quiz.tenant_id == tenant_id,
                    )
                )).scalars().all()
                for q in old_qs:
                    await session.delete(q)
                await session.flush()

                assess_prompt = (
                    f"Сгенерируй 3 тестовых вопроса по уроку:\n\n{(lesson.content or '')[:3000]}\n\n"
                    "Верни JSON: [{\"text\": \"...\", \"choices\": [\"...\",\"...\",\"...\",\"...\"], "
                    "\"correct_index\": 0, \"explanation\": \"...\"}, ...]"
                )
                assess_resp = await llm.ainvoke(
                    [
                        {"role": "system", "content": get_renderer().render("router/system_quiz_regen_module.md")},
                        {"role": "user", "content": assess_prompt},
                    ]
                )
                assess_text = (assess_resp.content or "").strip()
                if assess_text.startswith("```"):
                    assess_text = assess_text.strip("`")
                    if assess_text.startswith("json"):
                        assess_text = assess_text[4:]
                    assess_text = assess_text.strip("`\n ")
                try:
                    questions = _json.loads(assess_text)
                except Exception:
                    logger.warning("Lesson regen — bad JSON for quiz, skipping")
                    questions = []

                if isinstance(questions, list) and questions:
                    new_quiz = Quiz(
                        id=uuid4(), lesson_id=lesson.id, tenant_id=tenant_id,
                        title=f"Тест: {lesson.title}",
                        pass_score=80, attempt_limit=3, deferral_days=7,
                    )
                    session.add(new_quiz)
                    await session.flush()
                    for qi, q in enumerate(questions):
                        if not isinstance(q, dict):
                            continue
                        question = Question(
                            id=uuid4(),
                            quiz_id=new_quiz.id,
                            text=str(q.get("text", ""))[:2000],
                            type="single",
                            points=1,
                            explanation=str(q.get("explanation", ""))[:1000] or None,
                            order_index=qi,
                        )
                        session.add(question)
                        await session.flush()
                        choices = q.get("choices") or []
                        correct_index = int(q.get("correct_index", 0))
                        for ci, choice_text in enumerate(choices):
                            session.add(QuizChoice(
                                id=uuid4(),
                                question_id=question.id,
                                text=str(choice_text)[:500],
                                is_correct=(ci == correct_index),
                                order_index=ci,
                            ))

            completed = await _finish_regeneration_job(
                session,
                job_id,
                tenant_id,
                status="completed",
                progress=100,
                stage="saving",
                message="Урок переписан",
                completed_at=datetime.now(timezone.utc),
            )
            return {
                "job_id": job_id,
                "status": "completed" if completed else "cancelled",
            }
        except asyncio.CancelledError:
            await session.rollback()
            return {"job_id": job_id, "status": "cancelled"}
        except Exception as e:
            logger.error("Lesson regeneration failed error_type=%s", type(e).__name__)
            await session.rollback()
            try:
                await _set_regeneration_job_state(
                    job_id,
                    tenant_id,
                    status="failed",
                    progress=0,
                    stage="failed",
                    message=f"Ошибка: {str(e)[:300]}",
                    completed_at=datetime.now(timezone.utc),
                )
            except Exception:
                logger.exception("Could not persist failed lesson regeneration job %s", job_id)
            raise


@tenant_router.post("/regenerate-module/{module_id}", response_model=AIJobResponse, status_code=202)
async def regenerate_module(
    module_id: UUID,
    req: AIRegenerateModuleRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Rewrite a module and all its lessons (and their quizzes).

    Returns AIJobResponse — poll /ai/jobs/{id} for progress, same as
    initial generation. Cancelling via /ai/jobs/{id}/cancel works.
    """
    from app.modules.lessons.models import Module

    module = await db.get(Module, module_id)
    if not module or module.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Module not found")
    course = await _regeneration_course(db, cast(UUID, module.course_id), cast(UUID, user.tenant_id))
    if not _can_regenerate_course(course):
        raise HTTPException(status_code=409, detail={"code": "regeneration_requires_draft"})

    settings = get_settings()
    active_limit = await resolve_tenant_ai_active_limit(
        db,
        user.tenant_id,
        default_limit=settings.AI_MAX_ACTIVE_JOBS_PER_TENANT,
    )
    try:
        job, queue_metadata = await submit_ai_job(
            db,
            tenant_id=user.tenant_id,
            user_id=user.id,
            course_id=module.course_id,
            params={"action": "regenerate_module", "module_id": str(module_id),
                    "guidance": req.guidance, "language": req.language},
            task_name="regenerate_module",
            task_kwargs=lambda job: {
                "job_id": str(job.id),
                "module_id": str(module_id),
                "guidance": req.guidance,
                "language": req.language,
                "tenant_id": str(user.tenant_id),
                "user_id": str(user.id),
            },
            active_limit=active_limit,
            worker_concurrency=settings.AI_WORKER_CONCURRENCY,
            historical_estimate_seconds=settings.AI_ESTIMATED_JOB_SECONDS,
        )
    except AIJobAdmissionLimitReachedError as exc:
        raise _admission_http_error(exc) from exc
    except AIJobDispatchOutcomeUnknownError as exc:
        raise HTTPException(status_code=503, detail={"code": "ai_job_dispatch_outcome_unknown", "job_id": exc.job_id}) from None
    except AIJobSubmissionUnavailableError as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc

    return await _job_response(
        db,
        job,
        message="Перегенерация модуля запущена",
        queue_metadata=queue_metadata,
    )


@tenant_router.post("/regenerate-lesson/{lesson_id}", response_model=AIJobResponse, status_code=202)
async def regenerate_lesson(
    lesson_id: UUID,
    req: AIRegenerateLessonRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("superadmin", "methodologist")),
):
    """Rewrite a single lesson (and optionally its quiz)."""
    from app.modules.lessons.models import Lesson, Module

    lesson = await db.get(Lesson, lesson_id)
    if not lesson or lesson.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Lesson not found")
    module = await db.get(Module, lesson.module_id)
    if not module or module.tenant_id != user.tenant_id:
        raise HTTPException(status_code=404, detail="Lesson not found")
    course = await _regeneration_course(db, cast(UUID, module.course_id), cast(UUID, user.tenant_id))
    if not _can_regenerate_course(course):
        raise HTTPException(status_code=409, detail={"code": "regeneration_requires_draft"})

    settings = get_settings()
    active_limit = await resolve_tenant_ai_active_limit(
        db,
        user.tenant_id,
        default_limit=settings.AI_MAX_ACTIVE_JOBS_PER_TENANT,
    )
    try:
        job, queue_metadata = await submit_ai_job(
            db,
            tenant_id=user.tenant_id,
            user_id=user.id,
            course_id=module.course_id,
            params={"action": "regenerate_lesson", "lesson_id": str(lesson_id),
                    "guidance": req.guidance, "regenerate_quiz": req.regenerate_quiz},
            task_name="regenerate_lesson",
            task_kwargs=lambda job: {
                "job_id": str(job.id),
                "lesson_id": str(lesson_id),
                "guidance": req.guidance,
                "regenerate_quiz": req.regenerate_quiz,
                "tenant_id": str(user.tenant_id),
                "user_id": str(user.id),
            },
            active_limit=active_limit,
            worker_concurrency=settings.AI_WORKER_CONCURRENCY,
            historical_estimate_seconds=settings.AI_ESTIMATED_JOB_SECONDS,
        )
    except AIJobAdmissionLimitReachedError as exc:
        raise _admission_http_error(exc) from exc
    except AIJobDispatchOutcomeUnknownError as exc:
        raise HTTPException(status_code=503, detail={"code": "ai_job_dispatch_outcome_unknown", "job_id": exc.job_id}) from None
    except AIJobSubmissionUnavailableError as exc:
        raise HTTPException(status_code=503, detail=exc.detail) from exc

    return await _job_response(
        db,
        job,
        message="Перегенерация урока запущена",
        queue_metadata=queue_metadata,
    )


router.include_router(tenant_router)
