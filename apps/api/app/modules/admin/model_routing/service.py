"""Atomic management of the approved generation-model route."""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.modules.admin.model_routing import repository as repo
from app.modules.admin.model_routing.catalog import (
    CHATGPT_RESERVE_ROUTE_ID,
    DEEPSEEK_ROUTE_ID,
    GENERATION_MODEL_CATALOG,
    GLM53_ROUTE_ID,
    QWEN38_ROUTE_ID,
    allowed_generation_model_ids,
    validate_generation_model_order,
)
from app.modules.admin.model_routing.chatgpt_reserve import check_readiness, configuration_blocker
from app.modules.admin.model_routing.models import GenerationModelRouting
from app.modules.admin.model_routing.schemas import (
    GenerationModelRouteItem,
    GenerationModelRoutingResponse,
    GenerationModelRoutingUpdate,
)
from app.modules.admin.provider_keys.repository import get_active_global_key
from app.modules.admin.runtime_configuration.runtime import resolve_runtime_settings

logger = logging.getLogger(__name__)


class RoutingRevisionConflictError(Exception):
    """The caller edited an obsolete revision."""


class RoutingConfigurationMissingError(Exception):
    """The singleton migration row is missing."""


class RoutingPrimaryNotConfiguredError(Exception):
    """The required DeepSeek route has no active key."""


class RoutingReserveNotReadyError(Exception):
    """The optional reserve cannot be explicitly enabled yet."""


class RoutingModelNotAllowedError(Exception):
    """This environment does not allow one of the requested models."""


class GenerationModelRoutingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self) -> GenerationModelRoutingResponse:
        row = await repo.get_routing(self.db)
        if row is None:
            raise RoutingConfigurationMissingError("generation_model_routing_missing")
        return await self._response(row)

    async def update(
        self,
        payload: GenerationModelRoutingUpdate,
        *,
        user_id: uuid.UUID,
    ) -> GenerationModelRoutingResponse:
        order = validate_generation_model_order(payload.ordered_model_ids)
        allowed = allowed_generation_model_ids(getattr(get_settings(), "DEPLOYMENT_ENVIRONMENT", "local"))
        if not set(order) <= allowed:
            raise RoutingModelNotAllowedError("generation_model_not_allowed_in_environment")
        row = await repo.get_routing(self.db, for_update=True)
        if row is None:
            raise RoutingConfigurationMissingError("generation_model_routing_missing")
        if row.revision != payload.revision:
            raise RoutingRevisionConflictError("generation_model_routing_revision_conflict")

        removal_only = (
            CHATGPT_RESERVE_ROUTE_ID in row.ordered_model_ids
            and order == tuple(value for value in row.ordered_model_ids if value != CHATGPT_RESERVE_ROUTE_ID)
        )
        if not removal_only and not await self._deepseek_is_configured():
            raise RoutingPrimaryNotConfiguredError(
                "generation_model_routing_deepseek_not_configured"
            )

        enabling_luna = CHATGPT_RESERVE_ROUTE_ID in order and CHATGPT_RESERVE_ROUTE_ID not in row.ordered_model_ids
        promoting_luna = order[0] == CHATGPT_RESERVE_ROUTE_ID and CHATGPT_RESERVE_ROUTE_ID not in row.ordered_model_ids[:1]
        if enabling_luna or promoting_luna:
            policy = await resolve_runtime_settings(self.db)
            readiness = await check_readiness(model=policy.text("provider.chatgpt.model"))
            if not readiness.ready:
                raise RoutingReserveNotReadyError(readiness.reason)

        if CHATGPT_RESERVE_ROUTE_ID not in order and CHATGPT_RESERVE_ROUTE_ID in row.ordered_model_ids:
            from .queues import environment
            queues = {**environment(), **(getattr(row, "stage_queues", None) or {})}
            if any(CHATGPT_RESERVE_ROUTE_ID in ids for ids in queues.values()):
                raise RoutingModelNotAllowedError("luna_in_stage_queue")
        row.ordered_model_ids = list(order)
        row.revision += 1
        row.updated_by = user_id
        row.updated_at = datetime.now(UTC)
        await self.db.commit()
        await self.db.refresh(row)
        logger.info(
            "generation_model_routing.updated revision=%s order=%s by=%s",
            row.revision,
            ",".join(order),
            user_id,
        )
        return await self._response(row)

    async def _response(
        self,
        row: GenerationModelRouting,
    ) -> GenerationModelRoutingResponse:
        settings = get_settings()
        policy = await resolve_runtime_settings(self.db)
        order = validate_generation_model_order(row.ordered_model_ids)
        allowed = allowed_generation_model_ids(getattr(settings, "DEPLOYMENT_ENVIRONMENT", "local"))
        positions = {route_id: index + 1 for index, route_id in enumerate(value for value in order if value in allowed)}
        reserve_blocker = configuration_blocker(settings)
        configured = {
            CHATGPT_RESERVE_ROUTE_ID: reserve_blocker is None,
            DEEPSEEK_ROUTE_ID: await self._deepseek_is_configured(),
            QWEN38_ROUTE_ID: bool(settings.QWEN38_FLASH_URL and settings.QWEN38_FLASH_MODEL),
            GLM53_ROUTE_ID: bool(settings.GLM53_FLASH_URL and settings.GLM53_FLASH_MODEL),
        }
        model_names = {
            CHATGPT_RESERVE_ROUTE_ID: policy.text("provider.chatgpt.model"),
            DEEPSEEK_ROUTE_ID: policy.text("provider.deepseek.model"),
            QWEN38_ROUTE_ID: policy.text("provider.qwen.model"),
            GLM53_ROUTE_ID: policy.text("provider.glm.model"),
        }
        models = [
            GenerationModelRouteItem(
                id=entry.id,
                provider=entry.provider,
                display_name=entry.display_name,
                model=model_names[entry.id],
                is_enabled=entry.id in positions,
                position=positions.get(entry.id),
                is_required=entry.is_required,
                is_configured=configured[entry.id],
                activation_blocker=(reserve_blocker if entry.id == CHATGPT_RESERVE_ROUTE_ID else None),
            )
            for entry in GENERATION_MODEL_CATALOG.values()
            if entry.id in allowed
        ]
        models.sort(key=lambda item: item.position or 999)
        return GenerationModelRoutingResponse(
            revision=row.revision,
            models=models,
            updated_at=row.updated_at,
        )

    async def _deepseek_is_configured(self) -> bool:
        settings = get_settings()
        if settings.DEEPSEEK_API_KEY:
            return True
        return await get_active_global_key(self.db, "deepseek") is not None
