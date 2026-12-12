import json
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import httpx
import pytest
from fastapi import HTTPException

from app.modules.admin.model_routing import queues, stage_admin
from app.modules.admin.runtime_configuration.catalog import RuntimeSnapshot
from app.modules.ai import llm_client as llm
from app.modules.ai.stage_queues import GENERATION, stage_client, stage_role
from app.modules.ai.v3.provider_profile import V3ProfiledClient


def client(routes):
    c = llm.ResilientLLMClient([
        llm.LLMProviderConfig(name, "https://example.invalid/v1", "dummy", name)
        for name in ("deepseek", "chatgpt-reserve")
    ])
    c.stage_orders = routes
    return c


@pytest.mark.parametrize("bad", [None, [], {"unknown": ["deepseek"]}, {"plan": []},
                                 {"plan": ["deepseek", "deepseek"]}, {"plan": [""]}, {"author": [1]}])
def test_no_invalid_routes(bad):
    with pytest.raises(ValueError):
        queues.normalize(bad)


def test_override_precedence(monkeypatch):
    monkeypatch.setenv("KAMILYA_QUEUE_ALL", "chatgpt_reserve")
    monkeypatch.setenv("KAMILYA_QUEUE_PLAN", "deepseek, chatgpt_reserve")
    o = queues.active_order(("deepseek",), {"author": ["deepseek"]})
    assert o.overrides["plan"] == ["deepseek", "chatgpt_reserve"]
    assert o.overrides["author"] == ["deepseek"]
    assert o.overrides["source_prepare"] == ["chatgpt_reserve"]
    assert set(o.overrides) == set(queues.STAGES)
    monkeypatch.setenv("KAMILYA_QUEUE_ALL", "")
    with pytest.raises(ValueError):
        queues.environment()


@pytest.mark.parametrize("model", sorted(queues.MODELS))
def test_single_model_all_stages(monkeypatch, model):
    monkeypatch.setenv("KAMILYA_ASUS_BASE_URL", "http://10.0.0.1/v1")
    c = client({k: [model] for k in queues.STAGES})
    for k in queues.STAGES:
        assert stage_client(c, k).provider_names == [model.replace("chatgpt_reserve", "chatgpt-reserve")]
    byok = client(None)
    assert stage_client(byok, "author", {"author": ["deepseek"]}) is byok


def test_skip_unconfigured_without_widening(monkeypatch):
    monkeypatch.delenv("KAMILYA_ASUS_BASE_URL", raising=False)
    c = client({"plan": ["asus_qwen", "chatgpt_reserve"], "author": ["asus_qwen"]})
    assert stage_client(c, "plan").provider_names == ["chatgpt-reserve"]
    assert stage_client(c, "editor") is c
    with pytest.raises(llm.AllProvidersFailedError):
        stage_client(c, "author")
    monkeypatch.setenv("KAMILYA_ASUS_BASE_URL", "https://8.8.8.8/v1")
    with pytest.raises(ValueError):
        stage_client(c, "author")


def fmt(action):
    group = f"practical:simple:{action}:v10:fingerprint:unit=abc"
    return {"json_schema": {"schema": {"properties": {"base_group": {"enum": [group]}}}}}


@pytest.mark.parametrize("action,expected", [("author-unit", "author"), ("review-bank", "recheck"),
        ("editor-joint", "editor"), ("review-unit", "unit_review"), ("review-content", "content_review"),
        ("branch-review", "repair"), ("plan-accounting", "plan")])
def test_stage_role_dispatch(action, expected):
    payload = {"assessment_scope": "lesson-recheck", "action": "review-bank", "note": "author-unit"}
    assert stage_role(fmt(action), [{}, {"content": json.dumps(payload)}]) == expected


def test_adversarial_markers_do_not_change_role():
    payload = {"source": {"assessment_scope": "lesson-recheck"}, "action": "author-unit"}
    assert stage_role(fmt("review-bank"), [{}, {"content": json.dumps(payload)}]) == "quiz_review"
    for schema in [fmt("injected"), {}, fmt("review-bank")]:
        with pytest.raises(ValueError):
            stage_role(schema, [{}, {"content": "not-json"}])


def test_pin_and_replay():
    def profile(order):
        return V3ProfiledClient(client(order), RuntimeSnapshot(1, {"provider.deepseek.timeout_seconds": 120}),
                                job_id=str(uuid4()))
    p = profile({"author": ["deepseek"], "translation": ["deepseek"]})
    saved = p.bind_stages({}, existing=False)
    assert set(saved) == {"author"} < GENERATION
    changed = profile({"author": ["chatgpt_reserve"]})
    changed.bind_stages(saved, existing=True)
    assert changed.cache_fingerprint() == p.cache_fingerprint()
    legacy = profile({"author": ["deepseek"]})
    before = legacy.cache_fingerprint()
    assert legacy.bind_stages({}, existing=True) == {}
    assert legacy.cache_fingerprint() == before != p.cache_fingerprint()


@pytest.mark.asyncio
async def test_live_transport_fallback(monkeypatch):
    seen = []

    async def request(self, payload):
        seen.append(self.name)
        if self.name == "asus_qwen":
            raise llm.ProviderFailedError(self.name, httpx.ConnectTimeout("synthetic"))
        return {"choices": [{"message": {"content": '{"ok":true}'}}]}

    monkeypatch.setenv("KAMILYA_ASUS_BASE_URL", "http://10.0.0.1/v1")
    monkeypatch.setattr(llm.LLMClient, "_request", request)
    c = client({"plan": ["asus_qwen", "deepseek", "chatgpt_reserve"]})
    reply = await stage_client(c, "plan").ainvoke("test")
    assert seen == ["asus_qwen", "deepseek"]
    assert reply.content == '{"ok":true}'


@pytest.mark.asyncio
async def test_admin_revision_and_unavailable(monkeypatch):
    row = SimpleNamespace(revision=4, ordered_model_ids=["deepseek"], stage_queues={})
    db = AsyncMock()
    monkeypatch.delenv("KAMILYA_ASUS_BASE_URL", raising=False)
    monkeypatch.setattr(stage_admin, "get_routing", AsyncMock(return_value=row))
    monkeypatch.setattr(stage_admin, "get_settings", lambda: SimpleNamespace(DEPLOYMENT_ENVIRONMENT="kz-production"))
    monkeypatch.setattr(stage_admin.GenerationModelRoutingService, "_deepseek_is_configured", AsyncMock(return_value=True))
    actor = uuid4()

    async def save(ids):
        update = stage_admin.StageUpdate(revision=4, overrides={"plan": ids})
        return await stage_admin.stage_settings(db, actor, update)

    with pytest.raises(HTTPException) as err:
        await save(["asus_qwen"])
    assert err.value.status_code == 422
    result = await save(["asus_qwen", "deepseek"])
    assert result["revision"] == 5
    assert row.updated_by == actor
    assert len(result["stages"]) == 12
    with pytest.raises(HTTPException) as err:
        await save(["deepseek"])
    assert err.value.status_code == 409
    db.commit.assert_awaited_once()
