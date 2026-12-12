"""Global queues share the operator revision, role and RLS of generation routing."""
import logging
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings

from .catalog import allowed_generation_model_ids, validate_generation_model_order
from .chatgpt_reserve import configuration_blocker
from .queues import ASUS, LABELS, STAGES, endpoint, environment, normalize
from .repository import get_routing
from .service import GenerationModelRoutingService


class StageUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    revision: StrictInt = Field(ge=1)
    overrides: dict[str, list[str]]


async def stage_settings(db: AsyncSession, actor: UUID, update: StageUpdate | None = None) -> dict[str, Any]:
    row = await get_routing(db, for_update=update is not None)
    if row is None:
        raise HTTPException(503, "generation_model_routing_missing")
    if update and update.revision != row.revision:
        raise HTTPException(409, "generation_model_routing_revision_conflict")
    settings = get_settings()
    allowed = allowed_generation_model_ids(settings.DEPLOYMENT_ENVIRONMENT)
    default = [item for item in validate_generation_model_order(row.ordered_model_ids) if item in allowed]
    default = [key for key in default if key in LABELS]
    env = environment()
    manual = normalize(row.stage_queues)
    asus = bool(endpoint())
    configured = {key: asus for key in ASUS}
    configured.update(deepseek=await GenerationModelRoutingService(db)._deepseek_is_configured(),
                      chatgpt_reserve="chatgpt_reserve" in default and configuration_blocker(settings) is None)
    if update:
        try:
            selected = normalize(update.overrides)
        except ValueError:
            raise HTTPException(422, "invalid_stage_queue") from None
        for key, order in selected.items():
            if order != manual.get(key) and (not any(configured[item] for item in order)
                    or any(item not in ASUS and not configured[item] for item in order)):
                raise HTTPException(422, "stage_model_not_configured")
        row.stage_queues = selected
        manual = selected
        row.revision += 1
        row.updated_by = actor
        row.updated_at = datetime.now(UTC)
    stages = []
    for key, label in STAGES.items():
        inherited = env.get(key, ["chatgpt_reserve"] if key == "translation" else default)
        origin = "env" if key in env else "default"
        stages.append(dict(id=key, label=label, inherited=inherited, order=manual.get(key, inherited),
                           origin="manual" if key in manual else origin, default_origin=origin))
    result = dict(revision=row.revision, stages=stages, models=[
        dict(id=k, label=label, configured=configured[k]) for k, label in LABELS.items()])
    if update:
        revision = row.revision
        await db.commit()
        logging.getLogger(__name__).info("stage_queues.updated revision=%s actor=%s routes=%s", revision, actor, manual)
    return result
