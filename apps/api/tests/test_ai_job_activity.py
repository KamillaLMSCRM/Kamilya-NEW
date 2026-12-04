from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.dialects.postgresql import dialect

from app.models.ai_job import AIJob
from app.modules.ai import router
from app.modules.ai.job_activity import (
    ActivityPosition,
    ActivityQuery,
    InvalidActivityCursorError,
    JobActivity,
    _job_projection,
    _page_rows,
    _reason,
    _resume_available,
)
from app.modules.ai.job_status_stream import JobStatusUpdates

TENANT = UUID("13fa56d1-d775-4c04-b369-04183b5e9580")


def test_activity_excludes_full_job_payloads():
    statement = str(_job_projection(TENANT).compile(dialect=dialect()))
    assert "ai_jobs.tenant_id =" in statement
    assert "ORDER BY ai_jobs.created_at DESC NULLS LAST" in statement
    assert "LIMIT" in statement
    assert "ai_jobs.params," not in statement
    assert "ai_jobs.result," not in statement
    assert "ai_jobs.message" not in statement
    assert "json_typeof(" not in statement
    assert "jsonb_typeof(CAST(" in statement



def test_activity_cursor_round_trip_for_new_and_legacy_jobs():
    for date in (None, datetime(2026, 12, 4, 13, tzinfo=UTC)):
        value = ActivityPosition(date, "job-with-legacy-id")
        assert ActivityPosition.decode(value.encode()) == value
        sql = str(_job_projection(TENANT, ActivityQuery(after=value)).compile(dialect=dialect()))
        assert "ai_jobs.id <" in sql
        assert "ai_jobs.created_at IS NULL" in sql
    for invalid in ("", "++++!", ActivityPosition(datetime(2026, 12, 4), "job").encode()):
        with pytest.raises(InvalidActivityCursorError):
            ActivityPosition.decode(invalid)


def test_activity_search_binds_scope_and_escapes_wildcards():
    statement = _job_projection(TENANT, ActivityQuery("attention", "J%_!"))
    compiled = statement.compile(dialect=dialect())
    assert str(compiled).count("EXISTS") == 4
    assert "%J!%!_!!%" in compiled.params.values()
    assert "failed" not in str(compiled)
    assert str(compiled).index("WHERE") < str(compiled).index("LIMIT")


@pytest.mark.asyncio
async def test_activity_filter_scans_past_unverified_pending_markers():
    def row(number, **changes):
        return SimpleNamespace(**dict({
            "id": f"job-{number:02d}", "status": "pending", "has_hold": True, "has_marker": False,
            "delivery_id": None, "has_commit": False, "stage": "queued", "user_id": None,
            "course_id": None, "errors": None, "replay": None, "abandonment": None,
            "quarantine": None, "source_analysis": None, "created_at": None,
        }, **changes))

    db = SimpleNamespace(execute=AsyncMock(side_effect=[
        SimpleNamespace(all=lambda: [row(i) for i in range(30, 9, -1)]),
        SimpleNamespace(all=lambda: [row(9, has_hold=False)]),
    ]))
    result = await _page_rows(db, TENANT, ActivityQuery("active"), router._activity_status)
    assert [(job.id, state) for job, state in result] == [("job-09", "pending")]
    assert db.execute.await_count == 2


def test_activity_resume_uses_existing_engine_and_source_gates():
    row = SimpleNamespace(kind="course_generation", status="interrupted", has_hold=False, has_structure=True,
                          documents=["source"], engine="evidence_v3", analysis_mode="direct_source", errors=[])
    assert _resume_available(row, "interrupted")
    row.errors = ["source_reference_review_required"]
    assert not _resume_available(row, "interrupted")
    row.errors = []
    row.has_hold = True
    assert not _resume_available(row, "interrupted")
    row.has_hold = False
    row.engine = "unsupported"
    assert not _resume_available(row, "interrupted")

@pytest.mark.asyncio
@pytest.mark.parametrize("error", ["assessment_coverage_incomplete", "assessment_no_valid_questions"])
@pytest.mark.parametrize("course_visible", [True, False])
async def test_activity_reports_assessment_draft_availability(error, course_visible):
    from app.modules.ai.job_activity import read_job_activity

    course_id = UUID("61c97630-f832-48ca-a242-33788a8f46b5")
    row = SimpleNamespace(
        id="draft-recovery", kind="course_generation", status="interrupted", stage="interrupted",
        errors=[error], course_id=course_id, documents=[], document_id=None, module_id=None,
        lesson_id=None, has_hold=False, has_structure=True, progress=75, created_at=None,
        analysis_mode="direct_source", engine="evidence_v3",
    )
    # A normal interruption with these parameters could be resumed. The saved
    # assessment draft takes precedence and remains a read-only next action.
    row.documents = ["legacy-source"]
    assert _resume_available(row, "interrupted")
    courses = [(course_id, "Assessment draft")] if course_visible else []
    course = SimpleNamespace(tuples=lambda: SimpleNamespace(all=lambda: courses))
    db = SimpleNamespace(execute=AsyncMock(side_effect=[SimpleNamespace(all=lambda: [row]), course]))
    activity = await read_job_activity(db, TENANT, visible_status=router._activity_status, stream_available=True)
    assert activity.jobs[0].reason == ("assessment_draft_review" if course_visible else "assessment_draft_unavailable")
    assert not activity.jobs[0].resume_available
    assert activity.jobs[0].course_id == (course_id if course_visible else None)


@pytest.mark.asyncio
@pytest.mark.parametrize("course_visible", [True, False])
async def test_assessment_draft_cannot_be_resumed(monkeypatch, course_visible):
    now = datetime.now(UTC)
    course = UUID("61c97630-f832-48ca-a242-33788a8f46b5")
    job = AIJob(
        id="unavailable-draft", tenant_id=TENANT, user_id=TENANT, course_id=course,
        status="interrupted", stage="interrupted", created_at=now, updated_at=now, progress=75,
        errors=["assessment_coverage_incomplete"], params={"documents": [str(course)]},
    )
    db = SimpleNamespace(scalar=AsyncMock(return_value=course if course_visible else None))
    monkeypatch.setattr(router, "get_ai_job", AsyncMock(return_value=job))
    dispatch = AsyncMock()
    monkeypatch.setattr(router, "resume_interrupted_ai_job", dispatch)

    detail = await router._job_response(db, job, queue_metadata={})
    assert detail.assessment_draft_unavailable == (not course_visible)
    assert detail.course_id == (course if course_visible else None)
    assert not detail.resume_available
    with pytest.raises(HTTPException) as blocked:
        await router.resume_generation(job.id, db, SimpleNamespace(tenant_id=TENANT, id=TENANT))
    assert blocked.value.status_code == 409
    assert blocked.value.detail == {"code": "assessment_draft_review" if course_visible else "assessment_draft_unavailable"}
    dispatch.assert_not_awaited()



def test_activity_reason_exposes_only_recognized_codes():
    assert _reason("failed", "failed", [{"code": "source_blob_missing", "message": "private URL"}], None) == "source_blob_missing"
    assert _reason("failed", "failed", ["private URL"], None) == "details_unavailable"
    assert _reason("interrupted", "interrupted", ["generation_provider_interrupted"], None) == "generation_provider_interrupted"
    assert _reason("reconciliation_required", "failed", ["private URL"], None) == "generation_stage_outcome_unknown"


@pytest.mark.asyncio
async def test_activity_stream_stays_open_for_new_jobs_and_releases_subscription(monkeypatch):
    monkeypatch.setattr(router, "COALESCE_SECONDS", 0)
    updates = JobStatusUpdates("postgresql+asyncpg://localhost/test")
    updates.ready.set()
    read = AsyncMock(side_effect=[JobActivity(jobs=[], stream_available=True), HTTPException(403)])
    response = await router._job_event_response(updates, TENANT, "bearer", "job-activity", read)
    first = await anext(response.body_iterator)
    assert first.startswith('data: {"jobs":[]')
    assert str(TENANT) in updates.subscribers
    updates.notify_tenant(str(TENANT))
    # Revoked role is checked on the next snapshot even when the list was empty.
    with pytest.raises(StopAsyncIteration):
        await anext(response.body_iterator)
    assert read.await_count == 2
    assert not updates.subscribers
    await updates.close()


@pytest.mark.asyncio
@pytest.mark.parametrize(("enabled", "credential", "tenant_matches", "status"), [
    (False, True, True, 404),
    (True, False, True, 401),
    (True, True, False, 404),
])
async def test_activity_event_gate(monkeypatch, enabled, credential, tenant_matches, status):
    @asynccontextmanager
    async def session():
        yield object()

    updates = JobStatusUpdates("postgresql+asyncpg://localhost/test")
    updates.ready.set()
    monkeypatch.setattr(router, "get_settings", lambda: SimpleNamespace(AI_JOB_ACTIVITY_SSE_ENABLED=enabled))
    monkeypatch.setattr(router, "async_session_factory", session)
    monkeypatch.setattr(router, "decode_token", lambda _: {"type": "access", "tenant_id": str(TENANT)})
    actor = SimpleNamespace(tenant_id=TENANT if tenant_matches else UUID(int=0))
    monkeypatch.setattr(router, "get_current_user", AsyncMock(return_value=actor))
    monkeypatch.setattr(router, "get_current_active_user", AsyncMock(return_value=actor))
    monkeypatch.setattr(router, "require_ai_job_access", AsyncMock(return_value=actor))
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(job_status_updates=updates)))
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test") if credential else None
    with pytest.raises(HTTPException) as error:
        await router.job_activity_events(request, credentials)
    assert error.value.status_code == status
    assert not updates.subscribers
    await updates.close()
