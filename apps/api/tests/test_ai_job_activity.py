from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.dialects.postgresql import dialect

from app.modules.ai import router
from app.modules.ai.job_activity import JobActivity, _job_projection, _reason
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
