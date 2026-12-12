"""LLM Client — OpenAI-compatible adapters with automatic failover chain.

Chain architecture (September 2026):

  LLM chain:
    1. DeepSeek v4-flash (when configured)
       → managed primary/reliability provider
    2. Qwen 3.8 Flash Next (private vLLM)
       → approved fallback
    3. GLM 5.3 Flash (private vLLM)
       → approved fallback

  The global enabled order is read when each asynchronous client is created.
  DeepSeek remains first. Endpoints and model IDs remain server-owned settings.

  Embeddings chain: Voyage V4 family → three private ASUS Qwen replicas → Cohere.
  Tenant BYOK overrides may instead select its explicitly configured provider
  and never use globals.

Failover semantics
------------------
- Each provider has its own retry loop (configurable, defaults to 2).
- If all retries fail on provider N, we move to provider N+1.
- If provider N+1 also fails after retries, we raise
  AllProvidersFailedError. We do NOT silently loop forever.
- A failed primary is logged at WARNING level (provider name + last
  exception class + status code if HTTP) so on-call can spot outages.
  We do NOT log tenant_id, prompt text, or response bodies.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import math
import re
from collections.abc import Awaitable, Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field, replace
from enum import StrEnum
from typing import Any, Generic, Literal, TypeVar, cast

import httpx

from app.core.config import LUNA6_MODEL, get_settings
from app.modules.admin.model_routing.catalog import (
    CHATGPT_RESERVE_ROUTE_ID,
    DEEPSEEK_ROUTE_ID,
    DEFAULT_GENERATION_MODEL_ORDER,
    GLM53_ROUTE_ID,
    QWEN38_ROUTE_ID,
    allowed_generation_model_ids,
)
from app.modules.admin.model_routing.chatgpt_reserve import configuration_blocker
from app.modules.admin.model_routing.runtime import resolve_runtime_generation_model_order
from app.modules.admin.runtime_configuration.runtime import resolve_runtime_settings
from app.modules.ai import timeout_context
from app.modules.ai.embedding_space import EmbeddingSpace

RequestProfile = Literal["evidence_low", "course_generation", "course_generation_extended", "course_generation_autonomous"]
_COURSE_REQUEST_PROFILES = ("course_generation", "course_generation_extended", "course_generation_autonomous")
_REQUEST_PROFILES = (None, "evidence_low", *_COURSE_REQUEST_PROFILES)
COURSE_GENERATION_MAX_TOKENS = 16384
EXTENDED_COURSE_GENERATION_MAX_TOKENS = 65536
EXTENDED_COURSE_GENERATION_SECONDS = 240

EmbeddingProviderProgressCallback = Callable[[int, int, str], Awaitable[None]]
EmbeddingProgressCallback = Callable[[int, int, str, int], Awaitable[None]]

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------


class LLMError(Exception):
    """Base error for LLM/embedding operations."""


class ValidatedCallFailureReason(StrEnum):
    """Closed, non-sensitive reasons for a failed validated provider attempt."""

    PROVIDER_TIMEOUT = "provider_timeout"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_OUTPUT_UNPARSEABLE = "provider_output_unparseable"
    CONTRACT_VIOLATION = "contract_violation"
    VALIDATION_BLOCKED = "validation_blocked"
    REJECTED_OUT_OF_SCOPE = "rejected_out_of_scope"
    SOURCE_EVIDENCE_UNAVAILABLE = "source_evidence_unavailable"


class ProviderFailedError(LLMError):
    """A single provider failed after exhausting its retries."""

    def __init__(self, provider_name: str, last_exc: BaseException):
        super().__init__(f"{provider_name} failed: {type(last_exc).__name__}: {last_exc}")
        self.provider_name = provider_name
        self.last_exc = last_exc


class ProviderOutcomeUnknownError(LLMError):
    """A v33 inference may have run; another provider must not be invoked."""

    def __init__(self, provider_name: str, cause: BaseException):
        super().__init__("autonomous_provider_outcome_unknown")
        self.provider_name = provider_name
        self.cause_type = type(cause).__name__


def _autonomous_failover_is_safe(cause: BaseException) -> bool:
    if isinstance(cause, httpx.ConnectError | httpx.ConnectTimeout | httpx.PoolTimeout):
        return True
    return (isinstance(cause, httpx.HTTPStatusError)
            and cause.response.status_code in {400, 401, 402, 403, 404, 405, 413, 415, 422, 429})


class AllProvidersFailedError(LLMError):
    """All providers in the chain failed without retaining sensitive details."""

    _MAX_REASONS = 32

    def __init__(
        self,
        message: str,
        reasons: Iterable[ValidatedCallFailureReason | str] = (),
    ) -> None:
        normalized: list[ValidatedCallFailureReason] = []
        for value in tuple(reasons):
            try:
                reason = ValidatedCallFailureReason(value)
            except (TypeError, ValueError):
                raise ValueError("invalid_validated_failure_reason") from None
            normalized.append(reason)
            if len(normalized) > self._MAX_REASONS:
                raise ValueError("too_many_validated_failure_reasons")
        super().__init__(message)
        self._reasons = tuple(normalized)

    @property
    def reasons(self) -> tuple[ValidatedCallFailureReason, ...]:
        """Immutable closed-vocabulary reasons, in first-seen order."""

        return self._reasons


def _validated_parser_failure_reason(exc: BaseException) -> ValidatedCallFailureReason:
    """Read only a closed, bounded reason attribute from a parser exception."""

    try:
        value = getattr(exc, "validated_failure_reason", None)
        if not isinstance(value, str):
            return ValidatedCallFailureReason.CONTRACT_VIOLATION
        return ValidatedCallFailureReason(value)
    except (AttributeError, TypeError, ValueError):
        return ValidatedCallFailureReason.CONTRACT_VIOLATION


def _provider_validated_failure_reason(exc: ProviderFailedError) -> ValidatedCallFailureReason:
    if isinstance(exc.last_exc, TimeoutError | httpx.TimeoutException):
        return ValidatedCallFailureReason.PROVIDER_TIMEOUT
    return ValidatedCallFailureReason.PROVIDER_UNAVAILABLE


_JSON_SYNTAX_CORRECTION_PROMPT = (
    "Your preceding response is not valid JSON because of JSON syntax only. "
    "Return only that same response as valid JSON. Preserve its meaning, values, "
    "and structure; do not add, remove, or reinterpret content."
)


def _json_syntax_correction_messages(
    messages: str | list[dict[str, Any]],
    invalid_response: str,
) -> list[dict[str, Any]]:
    """Ask the current provider for one syntax-only correction without mutating input."""

    original_messages = [{"role": "user", "content": messages}] if isinstance(messages, str) else list(messages)
    return [
        *original_messages,
        {"role": "assistant", "content": invalid_response},
        {"role": "user", "content": _JSON_SYNTAX_CORRECTION_PROMPT},
    ]


# ---------------------------------------------------------------------------
# Provider config
# ---------------------------------------------------------------------------


def _prompt_json_forbidden_extra(extra: dict[str, Any]) -> bool:
    return any(
        isinstance(key, str)
        and (
            key.casefold() in {"response_format", "structured_output_policy"}
            or key.casefold().startswith(("guided_", "structured_outputs"))
        )
        for key in extra
    )


@dataclass(frozen=True)
class LLMProviderConfig:
    """Static config for one LLM/embedding provider."""

    name: str  # human-readable, used in logs and metrics
    base_url: str  # e.g. https://api.deepseek.com/v1
    api_key: str  # empty string for local endpoints that don't need a key
    model: str
    timeout: float = 600.0  # per-request timeout, seconds
    connect_timeout: float = 10.0
    # None inherits the chain-wide retry budget. Private free providers use
    # zero retries so an unavailable WireGuard node cannot stall a user flow.
    max_retries: int | None = None
    extra_body: dict = field(default_factory=dict)  # vendor-specific extras
    # OpenAI-compatible endpoint path. Default = chat/completions (LLM).
    # EmbeddingsClient overrides this to /embeddings.
    # Bug 2026-06-26: previously hardcoded in _request, which meant
    # POST /v1/embeddings was being sent to /v1/chat/completions on
    # both Qwen-embed and Voyage, both of which responded with an
    # HTTP 4xx/5xx — every ingestion silently fell back to the
    # hash-based embedding and was effectively non-semantic.
    endpoint: str = "/chat/completions"
    trust_env: bool = True
    # Embedding-only bounds and provenance. They are intentionally provider
    # config, rather than chat-Qwen settings, so semantic spaces cannot drift.
    embedding_max_input_bytes: int | None = None
    embedding_batch_size: int | None = None
    embedding_max_batch_bytes: int | None = None
    embedding_revision: str | None = None
    embedding_space_provider: str | None = None
    embedding_space_model: str | None = None
    embedding_native_dimensions: int | None = None
    embedding_query_prefix: str | None = None
    embedding_l2_normalize: bool = False
    # Capability set only by the global managed DeepSeek builders. It gates all
    # server-owned request profiles; tenant overrides with the same display name
    # retain their own inference policy. The field name is retained for API
    # compatibility with the original evidence_low profile.
    managed_evidence_profile: bool = False
    structured_output_mode: Literal["native", "prompt_json"] = "native"

    def __post_init__(self) -> None:
        if self.structured_output_mode not in ("native", "prompt_json"):
            raise ValueError("structured_output_mode_invalid")
        if self.structured_output_mode == "prompt_json":
            if self.name == "chatgpt-reserve" or _prompt_json_forbidden_extra(self.extra_body):
                raise ValueError("prompt_json_provider_config_invalid")


def _managed_profile_attempt(
    config: LLMProviderConfig,
    policy: Any,
    request_profile: RequestProfile,
) -> tuple[LLMProviderConfig, int, float]:
    """Return one request-local managed DeepSeek attempt configuration."""
    if request_profile == "course_generation_autonomous":
        deadline = float(EXTENDED_COURSE_GENERATION_SECONDS)
        max_tokens = policy.integer("generation.editorial_deepseek_max_tokens")
    elif request_profile == "course_generation_extended":
        deadline = float(EXTENDED_COURSE_GENERATION_SECONDS)
        max_tokens = EXTENDED_COURSE_GENERATION_MAX_TOKENS
    elif request_profile == "course_generation":
        deadline = policy.number("provider.deepseek.timeout_seconds")
        max_tokens = COURSE_GENERATION_MAX_TOKENS
    else:
        deadline = policy.number(f"{request_profile}.deepseek_seconds")
        max_tokens = policy.integer(f"{request_profile}.max_tokens")
    transport_timeout = max(config.timeout, deadline) if request_profile in _COURSE_REQUEST_PROFILES else config.timeout
    return (
        replace(
            config,
            timeout=transport_timeout,
            max_retries=0,
            extra_body={
                **config.extra_body,
                "thinking": {"type": "enabled"},
                "reasoning_effort": "low",
            },
        ),
        max_tokens,
        deadline,
    )


def _openai_base_url(value: str) -> str:
    """Return a normalized OpenAI-compatible base URL including `/v1`."""
    normalized = value.rstrip("/")
    return normalized if normalized.endswith("/v1") else f"{normalized}/v1"


def _free_llm_providers() -> list[LLMProviderConfig]:
    """Build the owner-approved private fallback pair when enabled."""
    s = get_settings()
    if not s.FREE_LLM_POOL_ENABLED:
        return []

    common: dict[str, Any] = {
        "api_key": s.LLM_API_KEY or "not-needed",
        "timeout": s.FREE_LLM_REQUEST_TIMEOUT_SECONDS,
        "connect_timeout": s.FREE_LLM_CONNECT_TIMEOUT_SECONDS,
        "max_retries": 0,
        "extra_body": {"chat_template_kwargs": {"enable_thinking": False}},
    }
    return [
        LLMProviderConfig(
            name="gx10-17-18-qwen38-27b-nvfp4",
            base_url=_openai_base_url(s.FREE_LLM_QWEN38_URL),
            model=s.FREE_LLM_QWEN38_MODEL,
            **common,
        ),
        LLMProviderConfig(
            name="gx10-18-qwen35-4b-fp8",
            base_url=_openai_base_url(s.FREE_LLM_QWEN4_URL),
            model=s.FREE_LLM_QWEN4_MODEL,
            **common,
        ),
    ]


def _qwen38_flash_llm_provider() -> LLMProviderConfig:
    """Return the owner-selected fast ASUS fallback."""
    s = get_settings()
    return LLMProviderConfig(
        name="custom:qwen38-flash-next",
        base_url=_openai_base_url(s.QWEN38_FLASH_URL),
        api_key=s.LLM_API_KEY or "not-needed",
        model=s.QWEN38_FLASH_MODEL,
        timeout=s.FREE_LLM_REQUEST_TIMEOUT_SECONDS,
        connect_timeout=s.FREE_LLM_CONNECT_TIMEOUT_SECONDS,
        max_retries=0,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )


def _glm53_flash_llm_provider() -> LLMProviderConfig:
    """Return the last-resort ASUS GLM provider."""
    s = get_settings()
    return LLMProviderConfig(
        name="glm53-flash-asus",
        base_url=_openai_base_url(s.GLM53_FLASH_URL),
        api_key=s.LLM_API_KEY or "not-needed",
        model=s.GLM53_FLASH_MODEL,
        timeout=s.FREE_LLM_REQUEST_TIMEOUT_SECONDS,
        connect_timeout=s.FREE_LLM_CONNECT_TIMEOUT_SECONDS,
        max_retries=0,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )


def _generation_fallback_providers(
    route_ids: Iterable[str] = DEFAULT_GENERATION_MODEL_ORDER,
) -> list[LLMProviderConfig]:
    """Build approved fallback providers in the requested persisted order."""
    factories = {
        QWEN38_ROUTE_ID: _qwen38_flash_llm_provider,
        GLM53_ROUTE_ID: _glm53_flash_llm_provider,
    }
    settings = get_settings()
    allowed = allowed_generation_model_ids(getattr(settings, "DEPLOYMENT_ENVIRONMENT", "local"))
    providers: list[LLMProviderConfig] = []
    for route_id in route_ids:
        if route_id not in allowed:
            continue
        if route_id in factories:
            providers.append(factories[route_id]())
        elif route_id == CHATGPT_RESERVE_ROUTE_ID:
            s = get_settings()
            if configuration_blocker(s) is None:
                providers.append(LLMProviderConfig(
                    name="chatgpt-reserve",
                    base_url=_openai_base_url(s.CHATGPT_RESERVE_URL),
                    api_key=s.CHATGPT_RESERVE_TOKEN,
                    model=s.CHATGPT_RESERVE_MODEL,
                    timeout=s.CHATGPT_RESERVE_TIMEOUT_SECONDS,
                    connect_timeout=3.0,
                    max_retries=0,
                    trust_env=False,
                ))
    return providers


def _deepseek_llm_provider() -> LLMProviderConfig | None:
    """Return DeepSeek provider only if API key is configured."""
    s = get_settings()
    if not s.DEEPSEEK_API_KEY:
        return None
    # deepseek-v4-flash supports thinking mode but for our use-cases
    # (structured course generation) we want deterministic JSON output —
    # disable thinking to save tokens and reduce latency.
    # deepseek-v4-pro supports thinking — keep it on for the quality
    # tier (when/if we add one). For v1-flash we always disable.
    extra: dict[str, Any] = {"thinking": {"type": "disabled"}}
    return LLMProviderConfig(
        name="deepseek",
        base_url=_openai_base_url(s.DEEPSEEK_BASE_URL),
        api_key=s.DEEPSEEK_API_KEY,
        model=s.DEEPSEEK_MODEL,
        timeout=120.0,  # DeepSeek p95 ~30s, but cold start can be longer
        extra_body=extra,
        managed_evidence_profile=True,
    )


def _response_format_for_provider(
    provider_name: str,
    response_format: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Map structured-output requests to each provider's supported dialect."""
    from app.modules.ai.v3.response_contracts import response_contract
    if response_contract(response_format) is not None:
        # LLMClient keeps the declared contract for validation and chooses the wire dialect.
        return response_format
    if provider_name == "deepseek" and response_format and response_format.get("type") == "json_schema":
        return {"type": "json_object"}
    return response_format


async def _resolve_db_key(provider: str, env_key: str) -> str:
    """Resolve an API key: prefer env, otherwise look up the active global
    key from `provider_keys` table.

    The env value is checked first so an operator can always override
    without touching the DB. If neither has a key, the empty string is
    returned and the provider should be skipped by the caller.

    This is intentionally called only when a provider would actually be
    used (i.e. as part of building the chain), so it adds zero DB calls
    on the hot path.
    """
    if env_key:
        return env_key
    # Avoid circular import at module load.
    from app.core.db import async_session_factory
    from app.modules.admin.provider_keys.service import ProviderKeyService

    try:
        async with async_session_factory() as session:
            svc = ProviderKeyService(session)
            return await svc.get_active_key_value(provider) or ""
    except Exception as e:  # pragma: no cover — defensive
        logger.warning(
            "[KEY_RESOLVE] failed to read provider key for %s: %s",
            provider,
            type(e).__name__,
        )
        return ""


_VOYAGE_V4_MODELS = ("voyage-4-lite", "voyage-4", "voyage-4-large")


def _voyage_model_order(configured_model: str) -> tuple[str, ...]:
    """Return the compatible V4 family with the configured model first."""
    if configured_model not in _VOYAGE_V4_MODELS:
        return (configured_model,)
    return (configured_model, *tuple(model for model in _VOYAGE_V4_MODELS if model != configured_model))


def _voyage_provider_configs(api_key: str) -> list[LLMProviderConfig]:
    """Build Voyage V4 routes sharing the vendor-declared compatible space."""
    s = get_settings()
    return [
        LLMProviderConfig(
            name=model,
            base_url=s.VOYAGE_BASE_URL,
            api_key=api_key,
            model=model,
            timeout=30.0,
            # Voyage accepts up to 1,000 items. UTF-8 bytes are a conservative
            # upper bound for tokens, so byte packing avoids tokenizer coupling
            # while still using one request for many short source facts.
            embedding_batch_size=1000,
            embedding_max_batch_bytes={
                "voyage-4-large": 120_000,
                "voyage-4": 320_000,
                "voyage-4-lite": 1_000_000,
            }.get(model),
            embedding_space_provider="voyage-v4",
            embedding_space_model="voyage-4-series",
            embedding_revision=f"compatible-v1:input-type-v1:storage{s.EMBEDDING_DIMENSIONS}",
            embedding_l2_normalize=True,
        )
        for model in _voyage_model_order(s.VOYAGE_MODEL)
    ]


def _voyage_embed_providers() -> list[LLMProviderConfig]:
    """Return the Voyage family only when the environment key is configured."""
    s = get_settings()
    return _voyage_provider_configs(s.VOYAGE_API_KEY) if s.VOYAGE_API_KEY else []


def _voyage_embed_provider() -> LLMProviderConfig | None:
    """Compatibility accessor for the first configured Voyage route."""
    providers = _voyage_embed_providers()
    return providers[0] if providers else None


_QWEN_QUERY_PREFIX = (
    "Instruct: Given a user question, retrieve relevant passages that answer the question\n"
    "Query: "
)


def _asus_qwen_embed_providers() -> list[LLMProviderConfig]:
    """Return the ordered private replica pool, never any chat route."""
    s = get_settings()
    if not s.ASUS_EMBEDDINGS_ENABLED:
        return []
    # Large real-world workbooks exposed two unsafe production assumptions:
    # a 32-item request can exceed the private vLLM server's stable processing
    # window, and one 12-second tail-latency spike previously discarded every
    # vector already produced for the document. Keep each request bounded and
    # retry the failing request in the same embedding space before failover.
    stable_batch_size = min(s.ASUS_EMBEDDINGS_MAX_BATCH_SIZE, 16)
    stable_request_timeout = max(s.ASUS_EMBEDDINGS_REQUEST_TIMEOUT_SECONDS, 30.0)
    common: dict[str, Any] = {
        "api_key": "not-needed",
        "timeout": stable_request_timeout,
        "connect_timeout": s.ASUS_EMBEDDINGS_CONNECT_TIMEOUT_SECONDS,
        "max_retries": 2,
        "embedding_max_input_bytes": s.ASUS_EMBEDDINGS_MAX_INPUT_BYTES,
        "embedding_batch_size": stable_batch_size,
        # Preserve the historical storage-space identity so existing vectors
        # remain searchable after adding replica-specific route names.
        "embedding_space_provider": "asus-qwen-embedding-8b",
        "embedding_space_model": "Qwen/Qwen3-Embedding-8B",
        "embedding_revision": (
            "Qwen-Qwen3-Embedding-8B:"
            f"qprefix-v1:l2:storage{s.EMBEDDING_DIMENSIONS}"
        ),
        "embedding_query_prefix": _QWEN_QUERY_PREFIX,
        "embedding_l2_normalize": True,
    }
    return [
        LLMProviderConfig(
            name="asus-qwen-embedding-gx10-12",
            base_url=_openai_base_url(s.ASUS_EMBEDDINGS_GX10_12_URL),
            model=s.ASUS_EMBEDDINGS_GX10_12_MODEL,
            **common,
        ),
        LLMProviderConfig(
            name="asus-qwen-embedding-gx10-2",
            base_url=_openai_base_url(s.ASUS_EMBEDDINGS_URL),
            model=s.ASUS_EMBEDDINGS_MODEL,
            **common,
        ),
        LLMProviderConfig(
            name="asus-qwen-embedding-gx10-4",
            base_url=_openai_base_url(s.ASUS_EMBEDDINGS_GX10_4_URL),
            model=s.ASUS_EMBEDDINGS_GX10_4_MODEL,
            **common,
        ),
    ]


def _asus_qwen_embed_provider() -> LLMProviderConfig | None:
    """Compatibility accessor for the first private Qwen replica."""
    providers = _asus_qwen_embed_providers()
    return providers[0] if providers else None


def _cohere_embed_provider() -> LLMProviderConfig | None:
    """Return Cohere provider only if API key is configured."""
    s = get_settings()
    if not s.COHERE_API_KEY:
        return None
    return LLMProviderConfig(
        name="cohere",
        base_url=s.COHERE_BASE_URL,
        api_key=s.COHERE_API_KEY,
        model=s.COHERE_EMBED_MODEL,
        timeout=30.0,
        endpoint="/embed",
        embedding_batch_size=96,
    )


def _bge_embedding_provider() -> LLMProviderConfig | None:
    base_url = getattr(get_settings(), "BGE_EMBEDDINGS_BASE_URL", "").strip()
    if not base_url:
        return None
    return LLMProviderConfig(
        name="local-bge-m3",
        base_url=_openai_base_url(base_url),
        api_key="",
        model="bge-m3",
        timeout=25.0,
        connect_timeout=1.0,
        max_retries=0,
        trust_env=False,
        embedding_max_input_bytes=4096,
        embedding_batch_size=8,
        embedding_native_dimensions=1024,
        embedding_revision="xenova-4de13258:sentence-transformers-int8:1024",
        embedding_l2_normalize=True,
    )


def _pack_embedding_batches(
    texts: list[str],
    *,
    max_items: int,
    max_bytes: int | None,
) -> list[tuple[int, list[str]]]:
    """Pack embeddings by item count and conservative aggregate UTF-8 size."""
    if max_items < 1:
        raise ValueError("invalid_embedding_batch_size")
    batches: list[tuple[int, list[str]]] = []
    current: list[str] = []
    current_bytes = 0
    offset = 0
    for text in texts:
        text_bytes = len(text.encode("utf-8"))
        if max_bytes is not None and text_bytes > max_bytes:
            raise ValueError("embedding_batch_input_too_large")
        if current and (
            len(current) >= max_items
            or (max_bytes is not None and current_bytes + text_bytes > max_bytes)
        ):
            batches.append((offset, current))
            offset += len(current)
            current = []
            current_bytes = 0
        current.append(text)
        current_bytes += text_bytes
    if current:
        batches.append((offset, current))
    return batches


# ---------------------------------------------------------------------------
# Low-level provider client
# ---------------------------------------------------------------------------


@dataclass
class TransportObservation:
    """Native post invocations observed in this scope, not confirmed wire sends.

    Coverage remains partial: other client implementations, process loss and
    provider-side billing cannot be observed by this in-memory instrument.
    Escaped child tasks are omitted after scope exit. Nested scopes observe
    exclusively: their POST entries do not accumulate in the enclosing scope.
    """

    observed_post_invocations: int = 0
    coverage: Literal["partial"] = "partial"
    _closed: bool = field(default=False, init=False, repr=False)


_transport_observation: ContextVar[TransportObservation | None] = ContextVar(
    "llm_transport_observation", default=None,
)


class NativePostReservationError(RuntimeError):
    """Opt-in reservation denied; never convert to provider fallback."""


class _NativeReservationScope:
    def __init__(self, reserve: Callable[[], Awaitable[object]]) -> None:
        self.reserve = reserve
        self.closed = False

    async def before_post(self) -> None:
        if self.closed:
            raise NativePostReservationError("native_post_reservation_scope_closed")
        await self.reserve()
        if self.closed:
            raise NativePostReservationError("native_post_reservation_scope_closed")


_native_post_reservation: ContextVar[_NativeReservationScope | None] = ContextVar(
    "native_post_reservation", default=None,
)


@contextmanager
def native_post_reservation_scope(reserve: Callable[[], Awaitable[object]]) -> Iterator[None]:
    """Opt-in current-task reservation; inherited tasks fail closed after exit."""
    if _native_post_reservation.get() is not None:
        raise RuntimeError("native_post_reservation_scope_nested")
    scope = _NativeReservationScope(reserve)
    token = _native_post_reservation.set(scope)
    try:
        yield
    finally:
        scope.closed = True
        _native_post_reservation.reset(token)


@contextmanager
def observe_native_transport() -> Iterator[TransportObservation]:
    """Observe native POST entries within the current async context only."""
    observation = TransportObservation()
    token = _transport_observation.set(observation)
    try:
        yield observation
    finally:
        observation._closed = True
        _transport_observation.reset(token)


class _BaseProviderClient:
    """Single-provider client with internal retry loop. No failover logic."""

    def __init__(self, config: LLMProviderConfig, max_retries: int = 2):
        self.config = config
        self.max_retries = max_retries

    @property
    def name(self) -> str:
        return self.config.name

    async def _request(self, payload: dict) -> dict:
        """POST and return parsed JSON. Raises ProviderFailedError after retries."""
        last_exc: BaseException | None = None
        for attempt in range(self.max_retries + 1):
            try:
                timeout = httpx.Timeout(
                    self.config.timeout,
                    connect=self.config.connect_timeout,
                )
                client_options: dict[str, Any] = {"timeout": timeout}
                if not self.config.trust_env:
                    client_options["trust_env"] = False
                async with httpx.AsyncClient(**client_options) as client:
                    reservation = _native_post_reservation.get()
                    if reservation is not None:
                        await reservation.before_post()
                    observation = _transport_observation.get()
                    if observation is not None and not observation._closed:
                        observation.observed_post_invocations += 1
                    try:
                        resp = await client.post(
                            f"{self.config.base_url}{self.config.endpoint}",
                            json=payload,
                            headers=({"Authorization": f"Bearer {self.config.api_key}"}
                                     if self.config.api_key else {}),
                        )
                    except (TimeoutError, httpx.TimeoutException):
                        timeout_context.emit(logger, "provider_http_post")
                        raise
            except httpx.TimeoutException as e:
                last_exc = e
                wait = min(2**attempt, 8)
                logger.warning(
                    f"[{self.config.name}] timeout attempt {attempt+1}/{self.max_retries+1}, " f"retrying in {wait}s"
                )
                if attempt < self.max_retries:
                    await asyncio.sleep(wait)
                continue
            except httpx.ConnectError as e:
                # A concurrent source-map batch can hit a short-lived socket,
                # DNS, or connection-pool failure while sibling calls to the
                # same provider succeed. Honour the provider retry budget
                # before abandoning that batch and the whole generation job.
                last_exc = e
                wait = min(2**attempt, 8)
                logger.warning(
                    f"[{self.config.name}] connect error attempt "
                    f"{attempt+1}/{self.max_retries+1}, retrying in {wait}s"
                )
                if attempt < self.max_retries:
                    await asyncio.sleep(wait)
                continue
            except httpx.HTTPError as e:
                # Other HTTP client errors are not safe to retry here.
                raise ProviderFailedError(self.config.name, e) from e

            if resp.status_code == 429:
                last_exc = httpx.HTTPStatusError("429", request=resp.request, response=resp)
                retry_after = resp.headers.get("retry-after")
                try:
                    server_wait = float(retry_after) if retry_after else 0.0
                except ValueError:
                    server_wait = 0.0
                wait = max(server_wait, min(2**attempt, 60))
                logger.warning(f"[{self.config.name}] 429 rate limited, waiting {wait}s")
                if attempt < self.max_retries:
                    await asyncio.sleep(wait)
                continue
            if resp.status_code in (502, 503, 504):
                last_exc = httpx.HTTPStatusError(str(resp.status_code), request=resp.request, response=resp)
                wait = min(2**attempt, 8)
                logger.warning(f"[{self.config.name}] {resp.status_code} server error, retrying in {wait}s")
                if attempt < self.max_retries:
                    await asyncio.sleep(wait)
                continue
            if resp.status_code != 200:
                # 4xx (auth, bad request, etc.) is NOT retryable — fail fast.
                raise ProviderFailedError(
                    self.config.name,
                    httpx.HTTPStatusError(
                        f"{resp.status_code}: {resp.text[:500]}",
                        request=resp.request,
                        response=resp,
                    ),
                )

            return resp.json()

        # Exhausted retries
        raise ProviderFailedError(self.config.name, last_exc or RuntimeError("retries exhausted with no error"))


def _structured_output_messages(
    messages: list[dict[str, Any]], response_format: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    """Express a declared JSON-object format in trusted transport instructions.

    Source/user content is never consulted for format authority or rewritten.
    This supplies a provider precondition, not schema or semantic approval.
    """
    if not response_format or response_format.get("type") != "json_object":
        return messages
    if any(row.get("role") == "system" and isinstance(row.get("content"), str)
           and re.search(r"\bjson\b", row["content"], re.IGNORECASE) for row in messages):
        return messages
    result = [dict(row) for row in messages]
    instruction = "Return the required response as JSON."
    for row in result:
        if row.get("role") == "system" and isinstance(row.get("content"), str):
            row["content"] += "\n" + instruction
            return result
    return [{"role": "system", "content": instruction}, *result]


class LLMClient(_BaseProviderClient):
    """Single-provider LLM client (chat completions).

    Use ResilientLLMClient for the production fallback chain. This class
    is the building block — one instance per provider.
    """

    def __init__(
        self,
        config: LLMProviderConfig | None = None,
        *,
        temperature: float = 0.7,
        max_tokens: int = 8192,
        max_retries: int = 2,
    ):
        if config is None:
            config = _qwen38_flash_llm_provider()
        super().__init__(config=config, max_retries=max_retries)
        self.temperature = temperature
        self.max_tokens = max_tokens

    async def ainvoke(
        self,
        messages: str | list[dict[str, Any]],
        config: dict[str, Any] | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> _LLMResponse:
        """Send completion request. Returns object with .content attribute."""
        if isinstance(messages, str):
            messages = [{"role": "user", "content": messages}]

        request_max_tokens = self.max_tokens
        if config is not None and "max_tokens" in config:
            configured_max_tokens = config["max_tokens"]
            if (
                isinstance(configured_max_tokens, bool)
                or not isinstance(configured_max_tokens, int)
                or configured_max_tokens <= 0
                or configured_max_tokens > self.max_tokens
            ):
                raise ValueError(
                    "config.max_tokens must be a positive integer no greater than the client maximum"
                )
            request_max_tokens = configured_max_tokens

        from app.modules.ai.v3.response_contracts import (
            matches_transport_contract,
            response_contract,
            response_contract_hash,
        )
        contract = response_contract(response_format)
        prompt_json = self.config.structured_output_mode == "prompt_json"
        if prompt_json and _prompt_json_forbidden_extra(self.config.extra_body):
            raise ValueError("prompt_json_provider_config_invalid")
        if prompt_json and response_format is not None and contract is None:
            raise ValueError("prompt_json_response_format_unregistered")
        structured_reserve = contract is not None and self.config.name == "chatgpt-reserve"
        wire_format = (
            None if prompt_json else
            {"type": "json_object"} if contract is not None and not structured_reserve else response_format
        )
        hint_format = {"type": "json_object"} if prompt_json and contract is not None else wire_format
        request_messages = _structured_output_messages(messages, hint_format)
        if contract is not None and not structured_reserve:
            # The native JSON-object dialect needs the exact schema in trusted instructions.
            assert response_format is not None
            suffix = "Required response JSON schema:\n" + json.dumps(response_format["json_schema"]["schema"],
                ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            request_messages = [dict(row) for row in request_messages]
            for row in request_messages:
                if row.get("role") == "system" and isinstance(row.get("content"), str):
                    row["content"] += "\n" + suffix
                    break
            else:
                request_messages = [{"role": "system", "content": suffix}, *request_messages]
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": request_messages,
            "temperature": self.temperature,
            "max_tokens": request_max_tokens,
        }
        # Merge vendor-specific extras (chat_template_kwargs for Qwen,
        # thinking for DeepSeek, etc.). Payload keys take precedence over
        # extras to let callers override when needed.
        if self.config.extra_body:
            for k, v in self.config.extra_body.items():
                payload.setdefault(k, v)
        if wire_format:
            payload["response_format"] = wire_format
        if contract is not None and self.name.startswith("asus_"):
            payload["response_format"] = response_format
        if structured_reserve:
            payload["structured_output_policy"] = "typed-json-object-v1"

        data = await self._request(payload)
        msg = data["choices"][0]["message"]
        content = msg.get("content") or msg.get("reasoning") or ""
        if contract is not None:
            from app.modules.ai.source_first_response import parse_source_first_response
            from app.modules.ai.v3.rejected_artifact import ModelArtifactRejectedError
            assert response_format is not None
            try:
                if structured_reserve and (data.get("model") != self.config.model
                        or data.get("structured_output_policy") != "typed-json-object-v1"
                        or data.get("response_format_sha256") != response_contract_hash(response_format)):
                    raise ValueError("v3_reserve_contract_unverified")
                raw_content = msg.get("content")
                if not isinstance(raw_content, str):
                    raise ValueError("v3_provider_contract_invalid")
                from app.modules.ai.v3.practical_contract import is_practical_course_format
                if is_practical_course_format(response_format):
                    from app.modules.ai.credential_content_guard import contains_credential
                    if contains_credential(raw_content, self.config.api_key):
                        raise ValueError("v3_provider_contract_invalid")
                    from app.modules.ai.v3.practical_author_transport import normalize_practical_author
                    candidate = normalize_practical_author(raw_content, response_format).normalized_value
                else:
                    candidate = parse_source_first_response(raw_content)
                if not matches_transport_contract(candidate, response_format):
                    raise ValueError("v3_provider_contract_invalid")
            except ValueError:
                rejected = msg.get("content")
                from app.modules.ai.credential_content_guard import contains_credential
                if not isinstance(rejected, str) or contains_credential(rejected, self.config.api_key):
                    raise ValueError("v3_provider_contract_invalid") from None
                observed_usage = data.get("usage")
                observed_usage = observed_usage if isinstance(observed_usage, dict) else {}
                raise ModelArtifactRejectedError(rejected, provider=self.config.name,
                    model=data.get("model") if data.get("model") == self.config.model else None,
                    input_tokens=observed_usage.get("prompt_tokens"),
                    output_tokens=observed_usage.get("completion_tokens"),
                    completion_confirmed=data["choices"][0].get("finish_reason") == "stop") from None
        if not content:
            logger.warning(
                f"[{self.config.name}] empty content, finish_reason=" f"{data['choices'][0].get('finish_reason')}"
            )
        raw_usage = data.get("usage")
        usage: dict[str, Any] = raw_usage if isinstance(raw_usage, dict) else {}
        raw_prompt = usage.get("prompt_tokens", 0)
        raw_completion = usage.get("completion_tokens", 0)
        prompt_tokens = raw_prompt if type(raw_prompt) is int and raw_prompt >= 0 else 0
        completion_tokens = raw_completion if type(raw_completion) is int and raw_completion >= 0 else 0
        return _LLMResponse(
            content=content,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            finish_reason=data["choices"][0].get("finish_reason"),
            content_is_reasoning=not bool(msg.get("content")) and bool(msg.get("reasoning")),
            provider_name=self.config.name,
            model=(data.get("model") if data.get("model") == self.config.model else None),
            usage_complete=("prompt_tokens" in usage and "completion_tokens" in usage
                and type(raw_prompt) is int and raw_prompt >= 0 and type(raw_completion) is int and raw_completion >= 0),
        )


class _LLMResponse:
    """Simple response wrapper matching LangChain's .content attribute."""

    def __init__(self, content: str, *, prompt_tokens: int = 0, completion_tokens: int = 0,
                 finish_reason: str | None = None, content_is_reasoning: bool = False,
                 provider_name: str | None = None, model: str | None = None, usage_complete: bool = False):
        self.content = content
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.finish_reason = finish_reason
        self.content_is_reasoning = content_is_reasoning
        self.provider_name, self.model, self.usage_complete = provider_name, model, usage_complete


T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class ValidatedLLMResult(Generic[T]):
    """A parser-approved response with safe provider provenance."""

    provider: str
    model_id: str
    value: T
    attempt_count: int = 1
    failure_reasons: tuple[ValidatedCallFailureReason, ...] = ()
    prompt_tokens: int = 0
    completion_tokens: int = 0


@dataclass(frozen=True, slots=True)
class EmbeddingBatchResult:
    """Immutable provenance-aware batch of padded embeddings."""

    space: EmbeddingSpace
    native_dimensions: int
    storage_dimensions: int
    vectors: tuple[tuple[float, ...], ...]

    def __post_init__(self) -> None:
        if self.native_dimensions != self.space.dimensions:
            raise ValueError("embedding_batch_native_space_mismatch")
        if self.storage_dimensions < self.native_dimensions:
            raise ValueError("embedding_batch_storage_too_small")
        if not self.vectors:
            raise ValueError("empty_embedding_batch")
        if any(len(vector) != self.storage_dimensions for vector in self.vectors):
            raise ValueError("embedding_batch_storage_dimension_mismatch")

    @property
    def provider(self) -> str:
        return self.space.provider

    @property
    def model(self) -> str:
        return self.space.model

    @property
    def revision(self) -> str:
        return self.space.revision

    def as_lists(self) -> list[list[float]]:
        return [list(vector) for vector in self.vectors]


# ---------------------------------------------------------------------------
# Resilient client — failover chain
# ---------------------------------------------------------------------------


class ResilientLLMClient:
    """LLM client with automatic failover across providers.

    Tries providers in order; on ProviderFailedError, moves to the next.
    On AllProvidersFailedError, the original error chain is preserved
    via __cause__.

    Usage:
        client = ResilientLLMClient.from_settings()
        resp = await client.ainvoke(messages)
    """

    def __init__(
        self,
        providers: Iterable[LLMProviderConfig],
        *,
        temperature: float = 0.7,
        max_tokens: int = 8192,
        max_retries_per_provider: int = 2,
    ):
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.stage_orders: dict[str, list[str]] | None = None
        self._clients: list[LLMClient] = [
            LLMClient(
                cfg,
                temperature=temperature,
                max_tokens=max_tokens,
                max_retries=(cfg.max_retries if cfg.max_retries is not None else max_retries_per_provider),
            )
            for cfg in providers
        ]
        if not self._clients:
            raise ValueError(
                "ResilientLLMClient requires at least one provider. "
                "Check that the configured generation provider route is available."
            )

    def for_provider(self, provider_name: str) -> ResilientLLMClient:
        """Restrict this resolved chain without enabling a route or fallback."""
        selected = [replace(c.config, max_retries=0) for c in self._clients if c.name == provider_name]
        if len(selected) != 1:
            raise ValueError("selected_provider_unavailable")
        return ResilientLLMClient(selected, temperature=self.temperature,
                                  max_tokens=self.max_tokens, max_retries_per_provider=0)

    def cache_fingerprint(self) -> str:
        """Opaque identity of this resolved route; never return provider credentials.

        Key rotation, options, model/order and generation limits invalidate same-job
        checkpoints. The serialized configuration exists only transiently in memory.
        """
        providers = [asdict(client.config) for client in self._clients]
        for provider in providers:
            if provider["structured_output_mode"] == "native":
                del provider["structured_output_mode"]
        payload = {
            "providers": providers,
            "temperature": self.temperature, "max_tokens": self.max_tokens,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    @classmethod
    def from_settings(
        cls,
        *,
        temperature: float = 0.7,
        max_tokens: int = 8192,
        max_retries_per_provider: int = 2,
    ) -> ResilientLLMClient:
        """Build the legacy environment-only chain.

        In KZ production this can only use DeepSeek: Luna activation and
        encrypted keys must be read with `from_settings_async()`.
        """
        providers: list[LLMProviderConfig] = []
        deepseek = _deepseek_llm_provider()
        if deepseek is not None:
            providers.append(deepseek)
        settings = get_settings()
        if getattr(settings, "DEPLOYMENT_ENVIRONMENT", "local") != "kz-production":
            providers.extend(_generation_fallback_providers(DEFAULT_GENERATION_MODEL_ORDER))
        if not providers:
            raise AllProvidersFailedError("No configured generation provider is available")
        return cls(
            providers,
            temperature=temperature,
            max_tokens=max_tokens,
            max_retries_per_provider=max_retries_per_provider,
        )

    @classmethod
    async def from_settings_async(
        cls,
        *,
        temperature: float = 0.7,
        max_tokens: int = 8192,
        max_retries_per_provider: int = 2,
        tenant_id: object | None = None,
    ) -> ResilientLLMClient:
        """Build the production chain from env, DB keys and persisted order.

        The approved enabled order is loaded from `generation_model_routing`.
        Each managed provider's API key is resolved by `_resolve_db_key()`
        which prefers env and falls back to the active global key stored in
        `provider_keys`.

        This is what the AI pipeline (course generation, chat, fallback
        routing) calls — keys added or rotated via the superadmin
        provider-keys UI take effect immediately without a redeploy.
        """
        from app.modules.ai.production_smoke_route import uses_production_smoke_route

        s = get_settings()
        if uses_production_smoke_route(s, tenant_id):
            from app.modules.admin.model_routing.chatgpt_reserve import check_readiness

            order = await resolve_runtime_generation_model_order()
            policy = await resolve_runtime_settings()
            if (CHATGPT_RESERVE_ROUTE_ID not in order
                    or policy.text("provider.chatgpt.model") != LUNA6_MODEL):
                raise AllProvidersFailedError("production_smoke_luna_unavailable")
            luna = _generation_fallback_providers((CHATGPT_RESERVE_ROUTE_ID,))
            if len(luna) != 1 or (await check_readiness(s, model=LUNA6_MODEL)).ready is not True:
                raise AllProvidersFailedError("production_smoke_luna_unavailable")
            return cls(
                [replace(luna[0], model=LUNA6_MODEL, timeout=policy.number("provider.chatgpt.timeout_seconds"))],
                temperature=temperature,
                max_tokens=max_tokens,
                max_retries_per_provider=0,
            )

        if tenant_id is not None:
            from uuid import UUID

            from app.modules.admin.tenant_ai_providers.service import resolve_tenant_provider

            try:
                override = await resolve_tenant_provider(UUID(str(tenant_id)), "generation")
            except (TypeError, ValueError) as exc:
                raise ValueError("invalid_tenant_id") from exc
            if override is not None:
                return cls(
                    [override],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    max_retries_per_provider=max_retries_per_provider,
                )

        allowed = allowed_generation_model_ids(getattr(s, "DEPLOYMENT_ENVIRONMENT", "local"))
        route_ids = await resolve_runtime_generation_model_order()
        policy = await resolve_runtime_settings()
        providers: list[LLMProviderConfig] = []

        for route_id in route_ids:
            if route_id not in allowed:
                continue
            if route_id == DEEPSEEK_ROUTE_ID:
                deepseek_key = await _resolve_db_key("deepseek", s.DEEPSEEK_API_KEY)
                if not deepseek_key:
                    continue
                cfg = _deepseek_llm_provider()
                if cfg is None:
                    cfg = LLMProviderConfig(
                        name="deepseek",
                        base_url=_openai_base_url(s.DEEPSEEK_BASE_URL),
                        api_key=deepseek_key,
                        model=s.DEEPSEEK_MODEL,
                        timeout=120.0,
                        extra_body={"thinking": {"type": "disabled"}},
                        managed_evidence_profile=True,
                    )
                else:
                    cfg = replace(cfg, api_key=deepseek_key)
                providers.append(cfg)
            else:
                providers.extend(_generation_fallback_providers((route_id,)))

        if not providers:
            raise AllProvidersFailedError("No configured generation provider is available")

        # Only managed global providers: BYOK returned above, and endpoint,
        # credentials, activation order, options and retry policy are untouched.
        policy_names = {"deepseek": "deepseek", "custom:qwen38-flash-next": "qwen",
                        "glm53-flash-asus": "glm", "chatgpt-reserve": "chatgpt"}
        providers = [replace(cfg, model=policy.text(f"provider.{policy_names[cfg.name]}.model"),
            timeout=policy.number(f"provider.{policy_names[cfg.name]}.timeout_seconds"))
            if cfg.name in policy_names else cfg for cfg in providers]

        resolved = cls(providers, temperature=temperature, max_tokens=max_tokens,
                       max_retries_per_provider=max_retries_per_provider)
        resolved.stage_orders = getattr(route_ids, "overrides", {})
        return resolved

    @property
    def provider_names(self) -> list[str]:
        return [c.name for c in self._clients]

    async def ainvoke(
        self,
        messages: str | list[dict],
        config: dict | None = None,
        response_format: dict | None = None,
        *,
        provider_deadline_seconds: float | None = None,
        provider_deadline_overrides: Mapping[str, float] | None = None,
        request_profile: RequestProfile | None = None,
    ) -> _LLMResponse:
        # Opt-in only: short interactive operations must leave time for the
        # already configured fallback even when a primary streams keepalives.
        # Other callers retain their provider-specific retry/timeout settings.
        if request_profile not in _REQUEST_PROFILES:
            raise ValueError("request_profile_invalid")
        if provider_deadline_seconds is not None and (
            isinstance(provider_deadline_seconds, bool)
            or not isinstance(provider_deadline_seconds, int | float)
            or not math.isfinite(provider_deadline_seconds)
            or provider_deadline_seconds <= 0
        ):
            raise ValueError("provider_deadline_invalid")
        if provider_deadline_overrides is not None and (
            provider_deadline_seconds is None
            or not isinstance(provider_deadline_overrides, Mapping)
            or any(not isinstance(name, str) or not name
                   or isinstance(value, bool) or not isinstance(value, int | float)
                   or not math.isfinite(value) or value <= 0
                   for name, value in provider_deadline_overrides.items())
        ):
            raise ValueError("provider_deadline_invalid")
        # Snapshot request-local caps before awaiting; never modify shared clients
        # or widen providers absent from the tenant's resolved route (e.g. BYOK).
        deadline_overrides = dict(provider_deadline_overrides or {})
        profile_policy = await resolve_runtime_settings() if request_profile is not None and any(
            (client.name == "deepseek" and client.config.managed_evidence_profile or
             request_profile == "course_generation_autonomous" and client.name == "chatgpt-reserve")
            for client in self._clients
        ) else None
        last_exc: BaseException | None = None
        for client in self._clients:
            try:
                provider_response_format = _response_format_for_provider(client.name, response_format)
                attempt_config = client.config
                attempt_max_tokens = self.max_tokens
                attempt_deadline = deadline_overrides.get(client.name, provider_deadline_seconds)
                if (request_profile is not None and client.name == "deepseek"
                        and client.config.managed_evidence_profile):
                    # Request-local opt-in; no saved model/order/key change and
                    # no mutation of shared clients. Existing fallbacks retain
                    # their original output and caller-supplied deadline caps.
                    assert profile_policy is not None
                    attempt_config, attempt_max_tokens, profile_deadline = _managed_profile_attempt(
                        attempt_config, profile_policy, request_profile,
                    )
                    attempt_deadline = profile_deadline
                    if request_profile in _COURSE_REQUEST_PROFILES and client.name in deadline_overrides:
                        attempt_deadline = min(attempt_deadline, deadline_overrides[client.name])
                if client.name.startswith("asus_") and request_profile in _COURSE_REQUEST_PROFILES:
                    attempt_max_tokens = max(self.max_tokens, COURSE_GENERATION_MAX_TOKENS)
                    attempt_deadline = min(client.config.timeout, attempt_deadline or client.config.timeout)
                if request_profile == "course_generation_autonomous" and client.name == "chatgpt-reserve":
                    assert profile_policy is not None
                    attempt_max_tokens = profile_policy.integer("generation.editorial_luna_max_tokens")
                    if attempt_deadline is None:
                        attempt = LLMClient(replace(client.config, max_retries=0), temperature=self.temperature,
                                            max_tokens=attempt_max_tokens, max_retries=0)
                        return await attempt.ainvoke(messages, config=config, response_format=provider_response_format)
                if attempt_deadline is None:
                    return await client.ainvoke(messages, config=config, response_format=provider_response_format)
                # Never mutate shared provider objects or inherit a configured
                # retry override into this one-attempt wall-clock budget.
                attempt = LLMClient(
                    attempt_config if attempt_config.max_retries == 0 else replace(attempt_config, max_retries=0),
                    temperature=self.temperature,
                    max_tokens=attempt_max_tokens,
                    max_retries=0,
                )
                try:
                    async with asyncio.timeout(attempt_deadline):
                        return await attempt.ainvoke(messages, config=config, response_format=provider_response_format)
                except TimeoutError as exc:
                    raise ProviderFailedError(client.name, exc) from exc
            except ProviderFailedError as e:
                if (request_profile == "course_generation_autonomous" and not _autonomous_failover_is_safe(e.last_exc)
                        and not (client.name.startswith("asus_") and isinstance(e.last_exc, httpx.HTTPStatusError)
                                 and e.last_exc.response.status_code in (502, 503, 504))):
                    raise ProviderOutcomeUnknownError(e.provider_name, e.last_exc) from None
                logger.warning(
                    f"[LLM_FAILOVER] {e.provider_name} failed "
                    f"({type(e.last_exc).__name__}); "
                    f"remaining={len(self._clients) - self._clients.index(client) - 1}"
                )
                last_exc = e
                continue

        raise AllProvidersFailedError(f"All LLM providers failed: {[c.name for c in self._clients]}") from last_exc

    async def ainvoke_validated(
        self,
        messages: str | list[dict],
        parser: Callable[[str], T],
        config: dict | None = None,
        response_format: dict | None = None,
        *,
        repair_json_syntax: bool = False,
        request_profile: RequestProfile | None = None,
    ) -> ValidatedLLMResult[T]:
        """Invoke providers until one response passes a pure parser/validator.

        Transport retries remain inside each provider client. A parser or
        validator rejection is treated as provider failure and moves to the
        next provider, without logging the prompt, response, tenant, or
        parsed value. Existing ``ainvoke`` callers keep their original
        response type and behavior. JSON syntax correction is opt-in and is
        limited to one parser-originated JSONDecodeError per invocation.
        """

        if request_profile not in _REQUEST_PROFILES:
            raise ValueError("request_profile_invalid")
        profile_policy = await resolve_runtime_settings() if request_profile is not None and any(
            client.name == "deepseek" and client.config.managed_evidence_profile for client in self._clients
        ) else None

        async def invoke_provider(client: LLMClient, request_messages: str | list[dict[str, Any]]) -> _LLMResponse:
            if (profile_policy is None or request_profile is None or client.name != "deepseek"
                    or not client.config.managed_evidence_profile):
                return await client.ainvoke(request_messages, config=config,
                    response_format=_response_format_for_provider(client.name, response_format))
            # An opt-in audit changes only this managed provider attempt. Keep
            # route, BYOK, fallbacks and shared clients untouched, including on
            # the one existing syntax-only correction.
            attempt_config, attempt_max_tokens, attempt_deadline = _managed_profile_attempt(
                client.config, profile_policy, request_profile,
            )
            attempt = LLMClient(attempt_config, temperature=self.temperature,
                max_tokens=attempt_max_tokens, max_retries=0)
            try:
                async with asyncio.timeout(attempt_deadline):
                    return await attempt.ainvoke(request_messages, config=config,
                        response_format=_response_format_for_provider(client.name, response_format))
            except TimeoutError as exc:
                raise ProviderFailedError(client.name, exc) from exc

        failure_reasons: list[ValidatedCallFailureReason] = []
        validated_attempts = 0
        total_prompt_tokens = 0
        total_completion_tokens = 0
        syntax_correction_used = False
        for index, client in enumerate(self._clients):
            validated_attempts += 1
            try:
                response = await invoke_provider(client, messages)
            except ProviderFailedError as exc:
                failure_reasons.append(_provider_validated_failure_reason(exc))
                logger.warning(
                    "[LLM_VALIDATED_FAILOVER] provider=%s failure=%s remaining=%s",
                    client.name,
                    type(exc.last_exc).__name__,
                    len(self._clients) - index - 1,
                )
                continue
            except NativePostReservationError:
                raise
            except Exception as exc:
                failure_reasons.append(_validated_parser_failure_reason(exc))
                logger.warning(
                    "[LLM_VALIDATED_REJECT] provider=%s failure=%s remaining=%s",
                    client.name,
                    type(exc).__name__,
                    len(self._clients) - index - 1,
                )
                continue

            total_prompt_tokens += int(getattr(response, "prompt_tokens", 0) or 0)
            total_completion_tokens += int(getattr(response, "completion_tokens", 0) or 0)

            if isinstance(response.content, str) and not response.content.strip():
                # There is no JSON payload to correct after output-budget
                # exhaustion. Keep the sole syntax correction available for a
                # later nonempty response, and use the existing fallback order.
                failure_reasons.append(ValidatedCallFailureReason.PROVIDER_OUTPUT_UNPARSEABLE)
                logger.warning(
                    "[LLM_VALIDATED_REJECT] provider=%s failure=EmptyContent remaining=%s",
                    client.name,
                    len(self._clients) - index - 1,
                )
                continue

            try:
                value = parser(response.content)
            except json.JSONDecodeError:
                if not repair_json_syntax or syntax_correction_used:
                    failure_reasons.append(ValidatedCallFailureReason.PROVIDER_OUTPUT_UNPARSEABLE)
                    logger.warning(
                        "[LLM_VALIDATED_REJECT] provider=%s failure=JSONDecodeError remaining=%s",
                        client.name,
                        len(self._clients) - index - 1,
                    )
                    continue

                # A completed response with invalid JSON is not a transport error and
                # does not justify abandoning an otherwise healthy provider. This is
                # the sole correction request for the whole validated invocation.
                syntax_correction_used = True
                failure_reasons.append(ValidatedCallFailureReason.PROVIDER_OUTPUT_UNPARSEABLE)
                validated_attempts += 1
                try:
                    correction = await invoke_provider(client,
                        _json_syntax_correction_messages(messages, response.content))
                except ProviderFailedError as exc:
                    failure_reasons.append(_provider_validated_failure_reason(exc))
                    logger.warning(
                        "[LLM_VALIDATED_SYNTAX_CORRECTION_FAIL] provider=%s failure=%s remaining=%s",
                        client.name,
                        type(exc.last_exc).__name__,
                        len(self._clients) - index - 1,
                    )
                    continue
                except NativePostReservationError:
                    raise
                except Exception as exc:
                    failure_reasons.append(_validated_parser_failure_reason(exc))
                    logger.warning(
                        "[LLM_VALIDATED_SYNTAX_CORRECTION_FAIL] provider=%s failure=%s remaining=%s",
                        client.name,
                        type(exc).__name__,
                        len(self._clients) - index - 1,
                    )
                    continue

                total_prompt_tokens += int(getattr(correction, "prompt_tokens", 0) or 0)
                total_completion_tokens += int(getattr(correction, "completion_tokens", 0) or 0)

                if isinstance(correction.content, str) and not correction.content.strip():
                    failure_reasons.append(ValidatedCallFailureReason.PROVIDER_OUTPUT_UNPARSEABLE)
                    logger.warning(
                        "[LLM_VALIDATED_SYNTAX_CORRECTION_REJECT] provider=%s failure=EmptyContent remaining=%s",
                        client.name,
                        len(self._clients) - index - 1,
                    )
                    continue

                try:
                    value = parser(correction.content)
                except Exception as exc:
                    failure_reasons.append(_validated_parser_failure_reason(exc))
                    logger.warning(
                        "[LLM_VALIDATED_SYNTAX_CORRECTION_REJECT] provider=%s failure=%s remaining=%s",
                        client.name,
                        type(exc).__name__,
                        len(self._clients) - index - 1,
                    )
                    continue
            except Exception as exc:
                failure_reasons.append(_validated_parser_failure_reason(exc))
                logger.warning(
                    "[LLM_VALIDATED_REJECT] provider=%s failure=%s remaining=%s",
                    client.name,
                    type(exc).__name__,
                    len(self._clients) - index - 1,
                )
                continue

            return ValidatedLLMResult(
                provider=client.name,
                model_id=client.config.model,
                value=value,
                attempt_count=validated_attempts,
                failure_reasons=tuple(failure_reasons),
                prompt_tokens=total_prompt_tokens,
                completion_tokens=total_completion_tokens,
            )

        raise AllProvidersFailedError(
            "All LLM providers failed validation or transport",
            failure_reasons,
        ) from None


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------


class EmbeddingsClient(_BaseProviderClient):
    """Single-provider embeddings client.

    Voyage and Cohere retain their provider-specific input types. ASUS Qwen
    receives its required English query prefix only for search queries.
    """

    def __init__(self, config: LLMProviderConfig | None = None, max_retries: int = 2):
        if config is None:
            raise ValueError("embedding_provider_config_required")
        # OpenAI-compatible providers use /embeddings. Cohere has a native
        # v2 /embed endpoint and a different request/response schema.
        endpoint = "/embed" if config.name == "cohere" else "/embeddings"
        is_voyage = config.name == "voyage" or config.name.startswith("voyage-4")
        default_batch_size = 1000 if is_voyage else 96 if config.name == "cohere" else 32
        config = replace(
            config,
            endpoint=endpoint,
            embedding_batch_size=config.embedding_batch_size or default_batch_size,
        )
        super().__init__(config=config, max_retries=max_retries)
        self.expected_dimensions = get_settings().EMBEDDING_DIMENSIONS

    def _build_batch_result(self, embeddings: list[list[float]]) -> EmbeddingBatchResult:
        """Validate and adapt embeddings to the fixed pgvector schema.

        Voyage 4 returns 1024 dimensions by default while the primary Qwen
        model and the database column use 4096. Zero-padding preserves cosine
        similarity and Euclidean distances, so the fallback remains semantic
        without requiring a destructive pgvector migration.
        """
        if not embeddings:
            raise ProviderFailedError(self.config.name, ValueError("empty_embedding_batch"))

        native_dimensions = len(embeddings[0])
        if native_dimensions <= 0:
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_dimensions"))
        expected_native_dimensions = self.config.embedding_native_dimensions
        if expected_native_dimensions is not None and native_dimensions != expected_native_dimensions:
            raise ProviderFailedError(self.config.name, ValueError("unexpected_provider_embedding_dimensions"))

        for embedding in embeddings[1:]:
            if len(embedding) != native_dimensions:
                raise ProviderFailedError(
                    self.config.name,
                    ValueError("inconsistent_embedding_dimensions"),
                )

        storage_dimensions = self.expected_dimensions
        if storage_dimensions < native_dimensions:
            raise ProviderFailedError(
                self.config.name,
                ValueError(
                    "embedding dimensions mismatch: expected "
                    f"at most {storage_dimensions}, got {native_dimensions}"
                ),
            )

        padded_vectors: list[tuple[float, ...]] = []
        for embedding in embeddings:
            normalized: list[float] = []
            for value in embedding:
                if type(value) not in (int, float):
                    raise ProviderFailedError(
                        self.config.name,
                        ValueError("invalid_embedding_value"),
                    )
                try:
                    numeric = float(value)
                except (OverflowError, ValueError) as exc:
                    raise ProviderFailedError(
                        self.config.name,
                        ValueError("invalid_embedding_value"),
                    ) from exc
                if not math.isfinite(numeric):
                    raise ProviderFailedError(
                        self.config.name,
                        ValueError("invalid_embedding_value"),
                    )
                normalized.append(numeric)
            if self.config.embedding_l2_normalize:
                norm = math.sqrt(sum(item * item for item in normalized))
                if not math.isfinite(norm) or norm == 0.0:
                    raise ProviderFailedError(
                        self.config.name,
                        ValueError("invalid_embedding_norm"),
                    )
                normalized = [item / norm for item in normalized]
            normalized.extend([0.0] * (storage_dimensions - native_dimensions))
            padded_vectors.append(tuple(normalized))

        try:
            space = EmbeddingSpace(
                provider=self.config.embedding_space_provider or self.config.name,
                model=self.config.embedding_space_model or self.config.model,
                revision=self.config.embedding_revision or self.config.model,
                dimensions=native_dimensions,
            )
        except Exception as exc:  # pragma: no cover - defensive, sanitized
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_space")) from exc

        return EmbeddingBatchResult(
            space=space,
            native_dimensions=native_dimensions,
            storage_dimensions=storage_dimensions,
            vectors=tuple(padded_vectors),
        )

    async def _embed(
        self,
        texts: list[str],
        input_type: str,
        *,
        on_progress: EmbeddingProviderProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        if not texts:
            raise ProviderFailedError(self.config.name, ValueError("empty_embedding_batch"))
        request_texts = list(texts)
        if self.config.embedding_query_prefix and input_type == "query":
            request_texts = [f"{self.config.embedding_query_prefix}{text}" for text in texts]
        max_input_bytes = self.config.embedding_max_input_bytes or 8192
        if self.config.embedding_max_input_bytes is not None and any(
            len(text.encode("utf-8")) > max_input_bytes for text in request_texts
        ):
            raise ProviderFailedError(self.config.name, ValueError("embedding_input_too_large"))
        is_voyage = self.config.name == "voyage" or self.config.name.startswith("voyage-4")
        provider_batch_limit = 1000 if is_voyage else 96 if self.config.name == "cohere" else 32
        batch_size = self.config.embedding_batch_size or provider_batch_limit
        if batch_size < 1 or batch_size > provider_batch_limit:
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_batch_size"))

        embeddings: list[list[float]] = []
        for offset, batch in _pack_embedding_batches(
            request_texts,
            max_items=batch_size,
            max_bytes=self.config.embedding_max_batch_bytes,
        ):
            if self.config.name == "cohere":
                cohere_payload: dict[str, Any] = {
                    "model": self.config.model,
                    "texts": batch,
                    "input_type": ("search_document" if input_type == "document" else "search_query"),
                    "embedding_types": ["float"],
                    "output_dimension": 1024,
                }
                data = await self._request(cohere_payload)
                embeddings.extend(data["embeddings"]["float"])
            else:
                openai_payload: dict[str, Any] = {"model": self.config.model, "input": batch}
                if is_voyage:
                    openai_payload["input_type"] = input_type
                elif self.config.name == "openrouter":
                    # Routing controls are server-owned; input/model stay resolved.
                    provider_routing = self.config.extra_body.get("provider")
                    if isinstance(provider_routing, dict):
                        openai_payload["provider"] = {
                            key: value
                            for key, value in provider_routing.items()
                            if key in {"allow_fallbacks", "data_collection", "max_price"}
                        }
                data = await self._request(openai_payload)
                embeddings.extend(self._ordered_openai_embeddings(data, len(batch)))
            if len(embeddings) != offset + len(batch):
                raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response_count"))
            if on_progress is not None:
                await on_progress(offset + len(batch), len(request_texts), self.config.name)
        return self._build_batch_result(embeddings)

    def _ordered_openai_embeddings(self, data: object, expected_count: int) -> list[list[float]]:
        """Validate and restore indexed OpenAI-compatible embedding responses.

        Servers that omit every ``index`` retain legacy response-order
        compatibility. Any mixed indexed/unindexed response fails closed.
        """
        if not isinstance(data, dict):
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response"))
        items = data.get("data")
        if not isinstance(items, list) or len(items) != expected_count:
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response_count"))
        if any(not isinstance(item, dict) or "embedding" not in item for item in items):
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response"))
        indexed = ["index" in item for item in items]
        if not any(indexed):
            return [item["embedding"] for item in items]
        if not all(indexed):
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response_indices"))
        ordered: list[list[float] | None] = [None] * expected_count
        for item in items:
            index = item["index"]
            if type(index) is not int or not 0 <= index < expected_count or ordered[index] is not None:
                raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response_indices"))
            ordered[index] = item["embedding"]
        if any(item is None for item in ordered):
            raise ProviderFailedError(self.config.name, ValueError("invalid_embedding_response_indices"))
        return [cast(list[float], item) for item in ordered]

    async def embed_documents_with_provenance(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProviderProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        return await self._embed(texts, input_type="document", on_progress=on_progress)

    async def embed_documents(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProviderProgressCallback | None = None,
    ) -> list[list[float]]:
        result = await self.embed_documents_with_provenance(texts, on_progress=on_progress)
        return result.as_lists()

    async def embed_query_with_provenance(self, text: str) -> EmbeddingBatchResult:
        return await self._embed([text], input_type="query")

    async def embed_queries_with_provenance(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProviderProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        """Embed one bounded query batch in a single provider request."""
        return await self._embed(texts, input_type="query", on_progress=on_progress)

    async def embed_query(self, text: str) -> list[float]:
        result = await self.embed_query_with_provenance(text)
        return list(result.vectors[0])


class ResilientEmbeddingsClient:
    """Fail over from Voyage and Cohere to a configured private BGE-M3 service."""

    def __init__(
        self,
        providers: Iterable[LLMProviderConfig],
        *,
        max_retries_per_provider: int = 2,
    ):
        self._clients: list[EmbeddingsClient] = [
            EmbeddingsClient(
                cfg,
                max_retries=(cfg.max_retries if cfg.max_retries is not None else max_retries_per_provider),
            )
            for cfg in providers
        ]
        if not self._clients:
            raise ValueError(
                "ResilientEmbeddingsClient requires at least one provider. "
                "Configure a supported embedding provider."
            )

    @classmethod
    def from_settings(cls, max_retries_per_provider: int = 2) -> ResilientEmbeddingsClient:
        """Build the embeddings chain from env-only settings (tests/legacy)."""
        providers: list[LLMProviderConfig] = []
        providers.extend(_voyage_embed_providers())
        providers.extend(_asus_qwen_embed_providers())
        cohere = _cohere_embed_provider()
        if cohere is not None:
            providers.append(cohere)
        bge = _bge_embedding_provider()
        if bge is not None:
            providers.append(bge)
        return cls(providers, max_retries_per_provider=max_retries_per_provider)

    @classmethod
    async def from_settings_async(
        cls,
        max_retries_per_provider: int = 2,
        *,
        tenant_id: object | None = None,
    ) -> ResilientEmbeddingsClient:
        """Build the embeddings chain from env + provider_keys table.

        An explicit enabled tenant override resolves only that tenant's key;
        resolution failures fail closed and never use global credentials. With
        no enabled override, each provider's API key is
        resolved by `_resolve_db_key()` which prefers env and falls
        back to the active global key stored in `provider_keys`.
        """
        from app.modules.ai.production_smoke_route import uses_production_smoke_route

        s = get_settings()
        if uses_production_smoke_route(s, tenant_id):
            private_providers = _asus_qwen_embed_providers()
            bge = _bge_embedding_provider()
            if bge is not None:
                private_providers.append(bge)
            if not private_providers:
                raise AllProvidersFailedError("production_smoke_private_embeddings_unavailable")
            return cls(private_providers, max_retries_per_provider=max_retries_per_provider)

        if tenant_id is not None:
            from uuid import UUID

            from app.modules.admin.tenant_ai_providers.service import resolve_tenant_provider

            try:
                override = await resolve_tenant_provider(UUID(str(tenant_id)), "embedding")
            except (TypeError, ValueError) as exc:
                raise ValueError("invalid_tenant_id") from exc
            if override is not None:
                return cls([override], max_retries_per_provider=max_retries_per_provider)

        from dataclasses import replace

        providers: list[LLMProviderConfig] = []

        voyage_key = await _resolve_db_key("voyage", s.VOYAGE_API_KEY)
        if voyage_key:
            configs = _voyage_embed_providers() or _voyage_provider_configs(voyage_key)
            providers.extend(replace(cfg, api_key=voyage_key) for cfg in configs)
        providers.extend(_asus_qwen_embed_providers())
        cohere_key = await _resolve_db_key("cohere", s.COHERE_API_KEY)
        if cohere_key:
            cfg = _cohere_embed_provider()
            if cfg is None:
                cfg = LLMProviderConfig(
                    name="cohere",
                    base_url=s.COHERE_BASE_URL,
                    api_key=cohere_key,
                    model=s.COHERE_EMBED_MODEL,
                    timeout=30.0,
                    endpoint="/embed",
                    embedding_batch_size=96,
                )
            else:
                cfg = replace(cfg, api_key=cohere_key)
            providers.append(cfg)
        bge = _bge_embedding_provider()
        if bge is not None:
            providers.append(bge)
        if not providers:
            raise AllProvidersFailedError("no_embedding_providers_available")
        return cls(providers, max_retries_per_provider=max_retries_per_provider)

    @property
    def provider_names(self) -> list[str]:
        return [c.name for c in self._clients]

    async def _call_with_failover(self, fn_name: str, *args: Any, **kwargs: Any) -> Any:
        result = await self._call_with_failover_provenance(fn_name, *args, **kwargs)
        if fn_name == "embed_documents_with_provenance":
            return result.as_lists()
        if fn_name == "embed_query_with_provenance":
            return list(result.vectors[0])
        return result

    async def _call_with_failover_provenance(
        self, fn_name: str, *args: Any, **kwargs: Any
    ) -> EmbeddingBatchResult:
        last_exc: BaseException | None = None
        progress_callback = kwargs.get("on_progress")
        for index, client in enumerate(self._clients):
            try:
                provider_kwargs = dict(kwargs)
                if fn_name in {
                    "embed_documents_with_provenance",
                    "embed_queries_with_provenance",
                } and progress_callback is not None:
                    texts = args[0] if args else []
                    attempt = index + 1

                    async def provider_progress(
                        completed: int,
                        total: int,
                        provider: str,
                        *,
                        _attempt: int = attempt,
                    ) -> None:
                        await progress_callback(completed, total, provider, _attempt)

                    provider_kwargs["on_progress"] = provider_progress
                    await progress_callback(0, len(texts), client.config.name, attempt)
                return cast(
                    EmbeddingBatchResult,
                    await getattr(client, fn_name)(*args, **provider_kwargs),
                )
            except ProviderFailedError as e:
                logger.warning(
                    f"[EMBED_FAILOVER] {e.provider_name} failed "
                    f"({type(e.last_exc).__name__}); "
                    f"remaining={len(self._clients) - index - 1}"
                )
                last_exc = e
                continue

        raise AllProvidersFailedError(
            f"All embedding providers failed: {[c.name for c in self._clients]}"
        ) from last_exc

    async def embed_documents_with_provenance(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        if on_progress is None:
            return await self._call_with_failover_provenance(
                "embed_documents_with_provenance",
                texts,
            )
        return await self._call_with_failover_provenance(
            "embed_documents_with_provenance",
            texts,
            on_progress=on_progress,
        )

    async def embed_documents(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProgressCallback | None = None,
    ) -> list[list[float]]:
        if on_progress is None:
            return cast(
                list[list[float]],
                await self._call_with_failover(
                    "embed_documents_with_provenance",
                    texts,
                ),
            )
        return await self._call_with_failover(
            "embed_documents_with_provenance",
            texts,
            on_progress=on_progress,
        )

    async def embed_query_with_provenance(self, text: str) -> EmbeddingBatchResult:
        return await self._call_with_failover_provenance("embed_query_with_provenance", text)

    async def embed_queries_with_provenance(
        self,
        texts: list[str],
        *,
        on_progress: EmbeddingProgressCallback | None = None,
    ) -> EmbeddingBatchResult:
        return await self._call_with_failover_provenance(
            "embed_queries_with_provenance",
            texts,
            on_progress=on_progress,
        )

    async def embed_query(self, text: str) -> list[float]:
        return await self._call_with_failover("embed_query_with_provenance", text)


# ---------------------------------------------------------------------------
# Backwards-compatible factories
# ---------------------------------------------------------------------------


def create_llm(
    base_url: str | None = None,
    api_key: str | None = None,
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 8192,
    response_format: dict | None = None,
    callbacks: list | None = None,
) -> ResilientLLMClient:
    """Factory for the LLM client.

    ResilientLLMClient is API-compatible with the previous LLMClient:
    callers use `await llm.ainvoke(messages)` and get back an object
    with `.content`. The configured chain performs automatic provider failover.

    The base_url/api_key/model args are kept for legacy callers but the
    production chain is built from settings — pass them only in tests
    to inject a mock provider.
    """
    if base_url is not None or api_key is not None or model is not None:
        # Legacy single-provider path (tests / one-off scripts).
        if base_url is None or model is None:
            raise ValueError("base_url_and_model_required_for_custom_llm")
        settings = get_settings()
        config = LLMProviderConfig(
            name="custom",
            base_url=base_url,
            api_key=api_key or settings.LLM_API_KEY or "not-needed",
            model=model,
        )
        client = LLMClient(config, temperature=temperature, max_tokens=max_tokens)

        # Wrap so ainvoke signature stays identical.
        class _SingleProviderAdapter:
            def __init__(self, inner: LLMClient):
                self._inner = inner

            async def ainvoke(
                self,
                messages: list[dict[str, str]],
                config: dict[str, Any] | None = None,
                response_format: dict[str, Any] | None = None,
            ) -> Any:
                return await self._inner.ainvoke(messages, config=config, response_format=response_format)

            @property
            def provider_names(self) -> list[str]:
                return [self._inner.name]

        return _SingleProviderAdapter(client)  # type: ignore[return-value]

    return ResilientLLMClient.from_settings(temperature=temperature, max_tokens=max_tokens)


def create_embeddings(
    base_url: str | None = None,
    api_key: str = "not-needed",
    model: str = "Qwen3-Embedding-8B",
    callbacks: list | None = None,
) -> ResilientEmbeddingsClient:
    """Factory for the embeddings client.

    Returns a ResilientEmbeddingsClient with the configured providers.
    Legacy args (base_url/api_key/model) are honored for tests.
    """
    if base_url is not None:
        config = LLMProviderConfig(
            name="custom",
            base_url=base_url,
            api_key=api_key or "not-needed",
            model=model,
        )
        client = EmbeddingsClient(config)

        # Wrap to keep .embed_documents / .embed_query API identical.
        class _SingleProviderAdapter:
            def __init__(self, inner: EmbeddingsClient):
                self._inner = inner

            async def embed_documents_with_provenance(self, texts):
                return await self._inner.embed_documents_with_provenance(texts)

            async def embed_documents(self, texts):
                return await self._inner.embed_documents(texts)

            async def embed_query_with_provenance(self, text):
                return await self._inner.embed_query_with_provenance(text)

            async def embed_query(self, text):
                return await self._inner.embed_query(text)

            @property
            def provider_names(self) -> list[str]:
                return [self._inner.name]

        return _SingleProviderAdapter(client)  # type: ignore[return-value]

    return ResilientEmbeddingsClient.from_settings()


async def embed_queries(client: EmbeddingsClient | ResilientEmbeddingsClient, queries: list[str]) -> list[list[float]]:
    """Embed multiple queries (kept for legacy imports)."""
    return await client.embed_documents(queries)
