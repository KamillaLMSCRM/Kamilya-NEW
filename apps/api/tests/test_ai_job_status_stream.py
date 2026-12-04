from contextlib import asynccontextmanager
from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.modules.ai import router as ai_router_module
from app.modules.ai.job_status_stream import JobStatusUpdates


def test_notification_connection_uses_driver_ssl_option():
    updates = JobStatusUpdates("postgresql+asyncpg://localhost/test?ssl=disable")
    _, kwargs = updates.engine.dialect.create_connect_args(updates.engine.url)
    assert kwargs["ssl"] == "disable"


@pytest.mark.asyncio
@pytest.mark.parametrize("review_trigger", [True, False])
async def test_status_channels_share_a_connection_and_fail_independently(monkeypatch, review_trigger):
    import asyncio
    from unittest.mock import AsyncMock

    from app.modules.source_editorial_review.status_stream import SourceReviewStatusUpdates

    url = "postgresql+asyncpg://localhost/test?ssl=disable"
    jobs, reviews = JobStatusUpdates(url), SourceReviewStatusUpdates(url)
    driver = SimpleNamespace(
        execute=AsyncMock(), add_listener=AsyncMock(),
        add_termination_listener=lambda _: None, fetchval=AsyncMock(side_effect=[True, review_trigger]),
    )
    connects = []

    async def raw():
        return SimpleNamespace(driver_connection=driver)

    @asynccontextmanager
    async def connect():
        connects.append(1)
        yield SimpleNamespace(get_raw_connection=raw)

    monkeypatch.setattr(jobs, "engine", SimpleNamespace(connect=connect, dispose=AsyncMock()))
    jobs.start(reviews)
    try:
        await asyncio.wait_for(jobs.ready.wait(), 1)
        await asyncio.sleep(0)
        assert connects == [1]
        assert [call.args[0] for call in driver.add_listener.await_args_list] == (
            [jobs.channel, reviews.channel] if review_trigger else [jobs.channel]
        )
        assert reviews.ready.is_set() is review_trigger
        assert reviews.listener is None
    finally:
        await jobs.close()
        await reviews.close()
    assert not jobs.ready.is_set() and not reviews.ready.is_set()


@pytest.mark.asyncio
async def test_stream_shares_only_identical_inflight_reads():
    import asyncio

    updates = JobStatusUpdates("postgresql+asyncpg://localhost/test")
    entered = asyncio.Event()
    release = asyncio.Event()
    reads = []
    value = SimpleNamespace(status="pending")

    async def read():
        reads.append(1)
        entered.set()
        await release.wait()
        return value

    first = asyncio.create_task(updates.snapshot("one", "job", read))
    await entered.wait()
    other_tab = asyncio.create_task(updates.snapshot("one", "job", read))
    other_actor = asyncio.create_task(updates.snapshot("two", "job", read))
    await asyncio.sleep(0)
    release.set()
    assert await asyncio.gather(first, other_tab, other_actor) == [value, value, value]
    assert len(reads) == 2
    assert not updates.in_flight


@pytest.mark.asyncio
@pytest.mark.parametrize(("enabled", "authenticated", "tenant", "status"), [
    (False, True, "owner", 404),
    (True, False, "owner", 401),
    (True, True, "foreign", 404),
])
async def test_stream_denies_before_registering(monkeypatch, enabled, authenticated, tenant, status):
    tenant_id = UUID("f8106567-5cf7-4b81-a9ca-051e946a5071")
    @asynccontextmanager
    async def session_factory():
        yield object()

    async def get_user(_credentials, _session):
        return SimpleNamespace(tenant_id=tenant_id)

    async def active(user, _session):
        return user

    async def require_role(user):
        return user

    async def get_job(_session, _job_id, *, tenant_id):
        assert tenant == "foreign"
        assert tenant_id == "f8106567-5cf7-4b81-a9ca-051e946a5071"
        return None

    monkeypatch.setattr(ai_router_module, "get_settings", lambda: SimpleNamespace(AI_JOB_STATUS_SSE_ENABLED=enabled, AI_OPERATION_STATUS_SSE_ENABLED=False))
    monkeypatch.setattr(ai_router_module, "async_session_factory", session_factory)
    monkeypatch.setattr(ai_router_module, "decode_token", lambda _: {"type": "access", "tenant_id": str(tenant_id)})
    monkeypatch.setattr(ai_router_module, "get_current_user", get_user)
    monkeypatch.setattr(ai_router_module, "get_current_active_user", active)
    monkeypatch.setattr(ai_router_module, "require_ai_job_access", require_role)
    monkeypatch.setattr(ai_router_module, "get_ai_job", get_job)
    updates = JobStatusUpdates("postgresql+asyncpg://localhost/test")
    updates.ready.set()
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(job_status_updates=updates)))
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test") if authenticated else None
    with pytest.raises(HTTPException) as error:
        await ai_router_module.job_status_events("job", request, credentials)
    assert error.value.status_code == status
    assert not updates.subscribers


@pytest.mark.asyncio
async def test_review_stream_route_does_not_inherit_document_session(monkeypatch):
    from httpx import ASGITransport, AsyncClient

    from app.core.db import get_db
    from app.main import app
    from app.modules.source_editorial_review import router as review_router

    def unexpected_session():
        pytest.fail("A streaming route must not pin a document request session")

    monkeypatch.setitem(app.dependency_overrides, get_db, unexpected_session)
    monkeypatch.setattr(review_router, "review_enabled", lambda: True)
    monkeypatch.setattr(review_router, "get_settings", lambda: SimpleNamespace(SOURCE_REVIEW_STATUS_SSE_ENABLED=False))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://review-test") as client:
        result = await client.get("/api/v1/documents/7a49abef-b29b-44aa-9c21-4ad907672101/editorial-review/events")
    assert result.status_code == 404
    assert result.json()["message"].endswith("Review status stream unavailable")


@pytest.mark.parametrize("job_type", [
    "document_reindex", "regenerate_lesson", "regenerate_module", "course_generation",
    "document_delete", "document_hash_backfill", "other",
])
@pytest.mark.parametrize(("generation", "operations"), [(False, False), (True, False), (False, True), (True, True)])
def test_job_type_stream_flags_are_independent(job_type, generation, operations):
    settings = SimpleNamespace(AI_JOB_STATUS_SSE_ENABLED=generation, AI_OPERATION_STATUS_SSE_ENABLED=operations)
    expected = {
        "course_generation": generation,
        "document_reindex": operations,
        "regenerate_lesson": operations,
        "regenerate_module": operations,
    }
    assert ai_router_module._job_stream_enabled(settings, job_type) is expected.get(job_type, False)
