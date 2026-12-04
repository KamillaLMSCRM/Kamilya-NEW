"""HTTP admission regressions for AI course generation."""

import json
import re
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.modules.ai import router
from app.modules.ai.job_service import AIJobAdmissionLimitReachedError
from app.modules.ai.schemas import AIGenerateRequest


def _lenient_db(rows=None, scalar=None):
    """A db stub tolerating any number of execute/first calls made by the
    generation endpoint's readiness/budget/idempotency helpers."""
    db = SimpleNamespace()
    db.execute = AsyncMock(return_value=SimpleNamespace(all=lambda: rows or [], first=lambda: scalar))
    db.first = None
    return db


@pytest.mark.asyncio
@pytest.mark.parametrize('qa_marker', [None, 'qa-managed-luna-diversity-v1',
    'qa-direct-luna-diversity-v3', 'qa-luna-pending-journal-v1'])
async def test_full_tenant_queue_maps_submission_limit_to_http_429(monkeypatch, qa_marker):
    tenant_id = uuid4()
    user = SimpleNamespace(id=uuid4(), tenant_id=tenant_id)
    document_id = uuid4()
    request = AIGenerateRequest(documents=[document_id], reference_decisions=[{
        "document_id": document_id, "source_revision": "document:" + "a" * 64,
        "converted_text_sha256": "b" * 64, "reference_start": 0, "reference_end": 3,
        "reference_exact": "ref", "target_start": 4, "target_end": 10, "target_exact": "target", "confirmed": True,
    }])
    analysis = SimpleNamespace(
        status="compatible",
        score=1.0,
        requires_decision=False,
        clusters=[],
    )

    analyze = AsyncMock(return_value=analysis)
    check_quota = AsyncMock()
    release_quota = AsyncMock()
    submit = AsyncMock(
        side_effect=AIJobAdmissionLimitReachedError(
            tenant_id=tenant_id,
            active_count=2,
            active_limit=2,
        )
    )

    monkeypatch.setattr("app.modules.ai.source_analysis.analyze_document_set", analyze)
    monkeypatch.setattr('app.modules.ai.v3.qa_luna_pending_policy.admission_marker', lambda **_kwargs: qa_marker)
    monkeypatch.setattr("app.core.demo_limits.check_ai_generation_quota", check_quota)
    monkeypatch.setattr("app.core.demo_limits.release_ai_generation_quota", release_quota)
    monkeypatch.setattr(router, "submit_ai_job", submit)
    monkeypatch.setattr(
        router,
        "resolve_tenant_ai_active_limit",
        AsyncMock(return_value=2),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )

    db = _lenient_db()
    with pytest.raises(HTTPException) as error:
        await router.generate_course(request, db=db, user=user)

    assert error.value.status_code == 429
    assert error.value.detail == {
        "code": "tenant_ai_job_limit_reached",
        "message": "Tenant AI job limit reached",
        "current": 2,
        "limit": 2,
        "retry_after_seconds": 510,
    }
    assert error.value.headers == {"Retry-After": "510"}
    check_quota.assert_awaited_once()
    release_quota.assert_awaited_once_with(db, user.id, tenant_id)
    saved_decision = submit.await_args.kwargs["params"]["reference_decisions"][0]
    assert saved_decision["approved_by"] == str(user.id) and saved_decision["tenant_id"] == str(tenant_id)
    assert saved_decision["authority"] == "methodologist_confirmed"
    from app.modules.ai.v3.revision_policy import (
        REVIEW_POLICY,
        SEPARATED_DOMAINS_PRACTICAL_REVIEW_POLICY,
        SIMPLE_COURSE_REVIEW_V12_POLICY,
    )

    expected = (SIMPLE_COURSE_REVIEW_V12_POLICY if qa_marker is None else
                SEPARATED_DOMAINS_PRACTICAL_REVIEW_POLICY if qa_marker == 'qa-managed-luna-diversity-v1'
                else REVIEW_POLICY)
    assert submit.await_args.kwargs['params']['source_analysis']['v3_review_policy'] == expected


@pytest.mark.asyncio
async def test_practical_admission_rejects_unused_extraction_parent_before_quota_or_dispatch(monkeypatch):
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4())
    request = AIGenerateRequest(documents=[uuid4()], completed_extraction_parent_job_id=uuid4())
    analysis = SimpleNamespace(status='compatible', score=1.0, requires_decision=False, clusters=[])
    monkeypatch.setattr('app.modules.ai.source_analysis.analyze_document_set', AsyncMock(return_value=analysis))
    monkeypatch.setattr('app.modules.ai.source_analysis.document_chunk_totals', AsyncMock(return_value={}))
    monkeypatch.setattr('app.modules.ai.v3.qa_luna_pending_policy.admission_marker',
                        lambda **_kwargs: 'qa-managed-luna-diversity-v1')
    quota, submit, reuse = AsyncMock(), AsyncMock(), AsyncMock()
    monkeypatch.setattr('app.core.demo_limits.check_ai_generation_quota', quota)
    monkeypatch.setattr(router, 'submit_ai_job', submit)
    monkeypatch.setattr('app.modules.ai.v3.completed_extraction_reuse.validate_parent_admission', reuse)
    with pytest.raises(HTTPException) as error:
        await router.generate_course(request, db=_lenient_db(), user=user)
    assert error.value.status_code == 422
    assert error.value.detail == 'completed_extraction_reuse_not_supported_for_practical_policy'
    quota.assert_not_awaited()
    submit.assert_not_awaited()
    reuse.assert_not_awaited()


@pytest.mark.asyncio
async def test_in_flight_query_scopes_documents_and_fences_unsafe_recovery():
    document_id = uuid4()
    tenant_id = uuid4()
    db = SimpleNamespace(
        execute=AsyncMock(return_value=SimpleNamespace(first=lambda: None)),
    )

    await router._in_flight_generation_for_documents(db, tenant_id, [document_id])

    statement = db.execute.await_args.args[0]
    sql = statement.text
    assert re.search(
        r"status\s+IN\s*\(\s*'pending'\s*,\s*'running'(?:\s*,\s*'interrupted')?\s*\)",
        sql,
    )
    assert re.search(
        r"status\s*=\s*'interrupted'|status\s+IN\s*\(\s*'interrupted'\s*\)",
        sql,
    )
    assert "course_id IS NOT NULL" in sql
    assert "COALESCE(params->'source_analysis'->>'analysis_mode', '') = 'direct_source'" in sql
    assert re.search(
        r"(?:params->'source_analysis'->>'generation_engine'|params\s*#>>\s*'\{source_analysis,generation_engine\}')(?:\s*,\s*''\))?\s*=\s*'evidence_v2'",
        sql,
    )
    assert "COALESCE(params->'completion'->>'outcome', '') = ANY(CAST(:assessment_errors AS text[]))" in sql
    assert "jsonb_typeof(params->'documents') = 'array'" in sql
    assert "tenant_id = :tenant_id" in sql
    assert "params->'documents' @> CAST(:documents AS jsonb)" in sql
    assert "params->'documents' <@ CAST(:documents AS jsonb)" in sql
    params = db.execute.await_args.args[1]
    assert params["tenant_id"] == str(tenant_id)
    assert params["documents"] == json.dumps([str(document_id)])
    assert params["assessment_errors"] == ["assessment_no_valid_questions", "assessment_coverage_incomplete"]
    assert params["approved_sources"] == "[]"
    assert "v3_pending_stages" in params["protected_keys"]


@pytest.mark.asyncio
async def test_unexpected_submission_failure_also_releases_demo_quota(monkeypatch):
    tenant_id = uuid4()
    user = SimpleNamespace(id=uuid4(), tenant_id=tenant_id)
    request = AIGenerateRequest(documents=[uuid4()])
    analysis = SimpleNamespace(
        status="compatible",
        score=1.0,
        requires_decision=False,
        clusters=[],
    )
    release_quota = AsyncMock()
    failure = RuntimeError("queue transport unavailable")

    monkeypatch.setattr(
        "app.modules.ai.source_analysis.analyze_document_set",
        AsyncMock(return_value=analysis),
    )
    monkeypatch.setattr("app.core.demo_limits.check_ai_generation_quota", AsyncMock())
    monkeypatch.setattr(
        "app.core.demo_limits.release_ai_generation_quota",
        release_quota,
    )
    monkeypatch.setattr(router, "submit_ai_job", AsyncMock(side_effect=failure))
    monkeypatch.setattr(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=2))
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )

    db = _lenient_db()
    with pytest.raises(RuntimeError, match="queue transport unavailable"):
        await router.generate_course(request, db=db, user=user)

    release_quota.assert_awaited_once_with(db, user.id, tenant_id)


@pytest.mark.asyncio
async def test_reused_source_requires_reason_and_returns_only_existing_course_projection(monkeypatch):
    tenant_id = uuid4()
    document_id = uuid4()
    existing_course_id = uuid4()
    request = AIGenerateRequest(documents=[document_id])
    analysis = SimpleNamespace(status="compatible", score=1.0, requires_decision=False, clusters=[])
    rows = SimpleNamespace(all=lambda: [(existing_course_id, "Existing course", "published")])

    monkeypatch.setattr("app.modules.ai.source_analysis.analyze_document_set", AsyncMock(return_value=analysis))
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )

    execute = AsyncMock(
        side_effect=[
            SimpleNamespace(scalar=lambda: None),  # advisory lock
            SimpleNamespace(first=lambda: None),   # in-flight probe
            rows,                                  # existing courses
        ]
    )

    class _DB:
        async def execute(self, *args, **kwargs):
            return await execute(*args, **kwargs)

    with pytest.raises(HTTPException) as error:
        await router.generate_course(
            request,
            db=_DB(),
            user=SimpleNamespace(id=uuid4(), tenant_id=tenant_id),
        )

    assert error.value.status_code == 409
    assert error.value.detail == {
        "code": "source_documents_already_used",
        "message": "Selected source documents are already linked to existing courses",
        "existing_courses": [{"id": str(existing_course_id), "title": "Existing course", "status": "published"}],
    }


@pytest.mark.asyncio
async def test_reuse_reason_is_persisted_and_starts_an_independent_draft(monkeypatch):
    tenant_id = uuid4()
    request = AIGenerateRequest(documents=[uuid4()], reuse_reason="different_audience")
    analysis = SimpleNamespace(status="compatible", score=1.0, requires_decision=False, clusters=[])
    submit = AsyncMock(return_value=(SimpleNamespace(), {}))
    db = SimpleNamespace(execute=AsyncMock())

    monkeypatch.setattr("app.modules.ai.source_analysis.analyze_document_set", AsyncMock(return_value=analysis))
    monkeypatch.setattr("app.core.demo_limits.check_ai_generation_quota", AsyncMock())
    monkeypatch.setattr(router, "submit_ai_job", submit)
    monkeypatch.setattr(router, "_job_response", AsyncMock(return_value={"id": "job-1"}))
    monkeypatch.setattr(
        router,
        "resolve_tenant_ai_active_limit",
        AsyncMock(return_value=2),
    )
    monkeypatch.setattr(
        router,
        "_in_flight_generation_for_documents",
        AsyncMock(return_value=None),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )

    response = await router.generate_course(request, db=db, user=SimpleNamespace(id=uuid4(), tenant_id=tenant_id))

    assert response == {"id": "job-1"}
    db.execute.assert_awaited_once()
    assert submit.await_args.kwargs["course_id"] is None
    assert submit.await_args.kwargs["params"]["reuse_reason"] == "different_audience"
    task_kwargs = submit.await_args.kwargs["task_kwargs"](SimpleNamespace(id="job-1"))
    assert task_kwargs["reuse_reason"] == "different_audience"
    assert task_kwargs["num_modules"] == 1
    assert task_kwargs["lessons_per_module"] == 1
    assert task_kwargs["max_total_lessons"] == 40
    assert submit.await_args.kwargs["params"]["course_structure"]["recommended_total_lessons"] == 1
    assert submit.await_args.kwargs["params"]["course_structure"]["generation_max_total_lessons"] == 40


@pytest.mark.asyncio
async def test_optional_course_intent_is_persisted_dispatched_and_resumed(monkeypatch):
    tenant_id = uuid4()
    request = AIGenerateRequest(
        documents=[uuid4()],
        course_intent="Teach consultants to compare collections; use SKU rows only as examples.",
    )
    analysis = SimpleNamespace(
        status="compatible",
        score=1.0,
        requires_decision=False,
        clusters=[],
    )
    submit = AsyncMock(return_value=(SimpleNamespace(), {}))
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.analyze_document_set",
        AsyncMock(return_value=analysis),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr("app.core.demo_limits.check_ai_generation_quota", AsyncMock())
    monkeypatch.setattr(router, "submit_ai_job", submit)
    monkeypatch.setattr(router, "_job_response", AsyncMock(return_value={"id": "job-1"}))
    monkeypatch.setattr(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=2))
    monkeypatch.setattr(router, "_in_flight_generation_for_documents", AsyncMock(return_value=None))
    monkeypatch.setattr(router, "_existing_courses_for_source_documents", AsyncMock(return_value=[]))

    await router.generate_course(
        request,
        db=SimpleNamespace(execute=AsyncMock()),
        user=SimpleNamespace(id=uuid4(), tenant_id=tenant_id),
    )

    assert submit.await_args.kwargs["params"]["course_intent"] == request.course_intent
    assert submit.await_args.kwargs["params"]["source_analysis"]["generation_engine"] in ("evidence_v3", "evidence_v2")
    dispatched = submit.await_args.kwargs["task_kwargs"](SimpleNamespace(id="job-1"))
    assert dispatched["guidance"] == request.course_intent
    assert dispatched["source_analysis"]["generation_engine"] in ("evidence_v3", "evidence_v2")


def test_empty_course_intent_is_valid_for_automatic_generation() -> None:
    request = AIGenerateRequest(documents=[uuid4()])

    assert request.course_intent == ""


@pytest.mark.asyncio
async def test_direct_source_multi_document_admission_detects_languages_from_verified_index(monkeypatch):
    tenant_id = uuid4()
    document_ids = [uuid4(), uuid4()]
    request = AIGenerateRequest(
        documents=document_ids,
        language="ru",
        source_strategy="intentional_combination",
        combination_goal="Combine the two policies into one course.",
    )
    analysis = SimpleNamespace(
        status="unverified",
        score=None,
        requires_decision=True,
        clusters=[],
        analysis_mode="direct_source",
        source_chunk_totals={document_id: 2 for document_id in document_ids},
        source_languages={document_id: None for document_id in document_ids},
        source_passport=None,
    )
    detect_languages = AsyncMock(
        return_value={document_ids[0]: "ru", document_ids[1]: "kk"}
    )

    monkeypatch.setattr(
        "app.modules.ai.source_analysis.analyze_document_set",
        AsyncMock(return_value=analysis),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        detect_languages,
    )

    with pytest.raises(HTTPException) as error:
        await router.generate_course(
            request,
            db=_lenient_db(),
            user=SimpleNamespace(id=uuid4(), tenant_id=tenant_id),
        )

    assert error.value.status_code == 409
    assert error.value.detail["code"] == "mixed_language_sources"
    assert set(error.value.detail["detected_languages"]) == {"ru", "kk"}
    detect_languages.assert_awaited_once()


def test_reuse_reason_cannot_silently_replace_an_existing_course_regeneration() -> None:
    with pytest.raises(ValueError, match="new independent course"):
        AIGenerateRequest(
            documents=[uuid4()],
            course_id=uuid4(),
            reuse_reason="different_audience",
        )


@pytest.mark.asyncio
async def test_existing_course_regeneration_does_not_enter_new_course_reuse_flow(monkeypatch):
    tenant_id = uuid4()
    existing_course_id = uuid4()
    request = AIGenerateRequest(documents=[uuid4()], course_id=existing_course_id)
    analysis = SimpleNamespace(status="compatible", score=1.0, requires_decision=False, clusters=[])
    submit = AsyncMock(return_value=(SimpleNamespace(), {}))
    db = SimpleNamespace(execute=AsyncMock())

    monkeypatch.setattr("app.modules.ai.source_analysis.analyze_document_set", AsyncMock(return_value=analysis))
    monkeypatch.setattr("app.core.demo_limits.check_ai_generation_quota", AsyncMock())
    monkeypatch.setattr(router, "submit_ai_job", submit)
    monkeypatch.setattr(router, "_job_response", AsyncMock(return_value={"id": "job-1"}))
    monkeypatch.setattr(
        router,
        "resolve_tenant_ai_active_limit",
        AsyncMock(return_value=2),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_chunk_totals",
        AsyncMock(return_value={}),
    )
    monkeypatch.setattr(
        "app.modules.ai.source_analysis.document_script_languages",
        AsyncMock(return_value={}),
    )

    response = await router.generate_course(
        request,
        db=db,
        user=SimpleNamespace(id=uuid4(), tenant_id=tenant_id),
    )

    assert response == {"id": "job-1"}
    assert submit.await_args.kwargs["course_id"] == existing_course_id
    assert submit.await_args.kwargs["reserve_course_generation"] is False


@pytest.mark.asyncio
async def test_resume_endpoint_requeues_same_job_with_persisted_adaptive_scope(monkeypatch):
    tenant_id = uuid4()
    user_id = uuid4()
    document_id = uuid4()
    job = SimpleNamespace(
        id="job-1",
        tenant_id=tenant_id,
        user_id=user_id,
        course_id=None,
        status="interrupted",
        params={
            "documents": [str(document_id)],
            "target_audience": "Sales team",
            "course_intent": "Teach branch sellers to compare collections.",
            "num_modules": 5,
            "course_structure": {
                "lessons_per_module": 5,
                "recommended_total_lessons": 25,
            },
            "language": "ru",
            "source_strategy": "single_topic",
            "source_analysis": {
                "analysis_mode": "direct_source",
                "generation_engine": "evidence_v2",
            },
        },
    )
    resumed = AsyncMock(return_value=(job, {"queue_position": 1}))
    monkeypatch.setattr(router, "get_ai_job", AsyncMock(return_value=job))
    monkeypatch.setattr(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=2))
    monkeypatch.setattr(router, "resume_interrupted_ai_job", resumed)
    monkeypatch.setattr(router, "_job_response", AsyncMock(return_value={"id": "job-1", "status": "pending"}))

    response = await router.resume_generation(
        "job-1",
        db=SimpleNamespace(),
        user=SimpleNamespace(id=user_id, tenant_id=tenant_id),
    )

    assert response == {"id": "job-1", "status": "pending"}
    kwargs = resumed.await_args.kwargs["task_kwargs"]
    assert kwargs["job_id"] == "job-1"
    assert kwargs["documents"] == [str(document_id)]
    assert kwargs["num_modules"] == 5
    assert kwargs["lessons_per_module"] == 5
    assert kwargs["max_total_lessons"] == 25
    assert kwargs["guidance"] == "Teach branch sellers to compare collections."


@pytest.mark.asyncio
async def test_resume_endpoint_requires_owned_retained_candidate_for_pending(monkeypatch):
    from fastapi import HTTPException
    tenant, actor, doc = uuid4(), uuid4(), uuid4()
    job = SimpleNamespace(id='job-1', tenant_id=tenant, user_id=actor, course_id=None, status='interrupted',
        errors=['generation_interrupted'], result={'v3_pending_stages': {'synthetic': True}}, params={
            'documents': [str(doc)], 'course_structure': {'lessons_per_module': 1},
            'source_analysis': {'analysis_mode': 'direct_source', 'generation_engine': 'evidence_v2'}})
    monkeypatch.setattr(router, 'get_ai_job', AsyncMock(return_value=job))
    candidate = AsyncMock(return_value=None)
    monkeypatch.setattr('app.modules.ai.v3.retained_author_replay.owned_candidate', candidate)
    resumed = AsyncMock(return_value=(job, {}))
    monkeypatch.setattr(router, 'resume_interrupted_ai_job', resumed)
    monkeypatch.setattr(router, 'resolve_tenant_ai_active_limit', AsyncMock(return_value=2))
    monkeypatch.setattr(router, '_job_response', AsyncMock(return_value={'status': 'pending'}))
    with pytest.raises(HTTPException) as error:
        await router.resume_generation('job-1', db=SimpleNamespace(), user=SimpleNamespace(id=actor, tenant_id=tenant))
    assert error.value.status_code == 409
    resumed.assert_not_awaited()
    candidate.return_value = {'stage': 'synthetic'}
    assert (await router.resume_generation('job-1', db=SimpleNamespace(),
                                           user=SimpleNamespace(id=actor, tenant_id=tenant)))['status'] == 'pending'
    resumed.assert_awaited_once()


@pytest.mark.asyncio
async def test_resume_endpoint_rejects_retired_generation_with_restart_action(monkeypatch):
    tenant_id = uuid4()
    user_id = uuid4()
    document_id = uuid4()
    job = SimpleNamespace(
        id="job-timeout",
        tenant_id=tenant_id,
        user_id=user_id,
        course_id=None,
        status="failed",
        message="SoftTimeLimitExceeded: generation failed",
        params={
            "documents": [str(document_id)],
            "num_modules": 1,
            "course_structure": {"lessons_per_module": 1, "recommended_total_lessons": 1},
        },
    )
    resumed = AsyncMock(return_value=(job, {"queue_position": 1}))
    monkeypatch.setattr(router, "get_ai_job", AsyncMock(return_value=job))
    monkeypatch.setattr(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=2))
    monkeypatch.setattr(router, "resume_interrupted_ai_job", resumed)
    monkeypatch.setattr(router, "_job_response", AsyncMock(return_value={"id": "job-timeout", "status": "pending"}))

    with pytest.raises(HTTPException) as exc_info:
        await router.resume_generation(
            "job-timeout",
            db=SimpleNamespace(),
            user=SimpleNamespace(id=user_id, tenant_id=tenant_id),
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == {
        "code": "generation_engine_retired",
        "message": router.RETIRED_GENERATION_ENGINE_MESSAGE,
        "action": "start_new_generation",
    }
    resumed.assert_not_awaited()
