"""Resolve server-defined roles against an immutable managed provider snapshot."""
from __future__ import annotations

import json
import os
from dataclasses import replace
from typing import Any

from app.modules.admin.model_routing.queues import ASUS, STAGES, endpoint, normalize

GENERATION = frozenset(STAGES) - {"source_prepare", "source_editor", "source_review", "translation"}
BINDING = "v3_stage_routes_v1"
ROLES = {
    "plan": "plan", "plan-accounting": "plan", "author-unit": "author", "review-unit": "unit_review",
    "review-content": "content_review", "editor-joint": "editor", "repair-address": "editor",
    "repair-evidence": "editor", "branch-review": "repair", "repair-cards": "repair",
    "review-bank": "quiz_review",
}


def stage_role(fmt: Any, messages: Any) -> str:
    # Only the application-built schema and envelope select a role. Never interpret lesson text.
    try:
        base = fmt["json_schema"]["schema"]["properties"]["base_group"]["enum"][0]
        prefix, family, action, _ = base.split(":", 3)
        if (prefix, family) != ("practical", "simple") or len(fmt["json_schema"]["schema"]["properties"]["base_group"]["enum"]) != 1:
            raise ValueError
        role = ROLES[action]
        if action == "review-bank" and json.loads(messages[1]["content"]).get("assessment_scope") == "lesson-recheck":
            return "recheck"
        return role
    except (AttributeError, KeyError, TypeError, IndexError, ValueError):
        raise ValueError("stage_queue_role_unknown") from None


def stage_client(client: Any, role: str, queues: dict[str, list[str]] | None = None) -> Any:
    from app.modules.ai.llm_client import AllProvidersFailedError, LLMProviderConfig, ResilientLLMClient

    if role not in STAGES:
        raise ValueError("stage_queue_role_unknown")
    if type(client) is not ResilientLLMClient or client.stage_orders is None:
        return client
    orders = client.stage_orders if queues is None else queues
    if role not in orders:
        return client
    order = normalize({role: orders[role]})[role]
    names = {"deepseek": "deepseek", "chatgpt-reserve": "chatgpt_reserve"}
    configs = {names[c.name]: replace(c.config, max_retries=0) for c in client._clients if c.name in names}
    selected = []
    for key in order:
        if key in ASUS:
            url = endpoint()
            if url:
                name = os.getenv("KAMILYA_MODEL_" + key.upper(), ASUS[key])
                if not name or len(name) > 160 or any(c.isspace() for c in name):
                    raise ValueError("invalid_asus_model")
                selected.append(LLMProviderConfig(
                    name=key, model=name, base_url=url, api_key="local", trust_env=False, max_retries=0,
                    timeout=120, connect_timeout=2,
                    extra_body=({"reasoning_effort": "low"} if key == "asus_deepseek" else
                                {"chat_template_kwargs": {"enable_thinking": False}}),
                ))
        elif key in configs:
            selected.append(configs[key])
    if not selected:
        raise AllProvidersFailedError("stage_queue_unavailable")
    return ResilientLLMClient(selected, temperature=client.temperature, max_tokens=client.max_tokens,
                              max_retries_per_provider=0)
