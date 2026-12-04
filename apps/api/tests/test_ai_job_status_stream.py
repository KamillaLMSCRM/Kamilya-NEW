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

    monkeypatch.setattr(ai_router_module, "get_settings", lambda: SimpleNamespace(AI_JOB_STATUS_SSE_ENABLED=enabled))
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
