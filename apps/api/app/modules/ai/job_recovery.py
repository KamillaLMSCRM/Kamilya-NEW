"""Project durable generation responses without reading lesson bodies."""
from __future__ import annotations

import re
from uuid import UUID

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_generation_checkpoint import AIGenerationLessonCheckpoint, AIGenerationRun
from app.modules.ai.schemas import SavedGenerationStage
from app.modules.ai.v3.stage_checkpoint import _digest

_SHA256 = re.compile(r"[a-f0-9]{64}")


async def last_saved_generation_stage(
    db: AsyncSession, tenant_id: UUID, job_id: str,
) -> SavedGenerationStage | None:
    from app.modules.ai.worker_lesson_cycle import _digest as journal_key_digest

    run = AIGenerationRun
    checkpoint = AIGenerationLessonCheckpoint
    receipt = checkpoint.assessment_payload
    statement = (select(
        run.plan_payload, run.generation_key, receipt["identity"].as_string(),
        receipt["response_sha256"].as_string(),
    ).join(checkpoint, and_(checkpoint.generation_run_id == run.id, checkpoint.tenant_id == run.tenant_id))
        .where(
            run.tenant_id == tenant_id, run.source_job_id == job_id,
            run.plan_payload["schema"].as_string() == "v3-stage-checkpoint-v1",
            checkpoint.module_key == "cycle", checkpoint.lesson_key == "lesson",
            checkpoint.content_status == "completed", checkpoint.review_status == "completed",
            checkpoint.assessment_status == "completed",
            func.jsonb_typeof(receipt["response"]) == "object",
            receipt["response_sha256"].as_string().is_not(None),
        )
        .order_by(checkpoint.updated_at.desc(), checkpoint.id.desc()).limit(24))
    for plan, generation_key, identity, response_hash in await db.execute(statement):
        if (not isinstance(plan, dict) or plan.get("tenant_id") != str(tenant_id)
                or plan.get("job_id") != job_id or not isinstance(response_hash, str)
                or not _SHA256.fullmatch(response_hash)):
            continue
        signature = _digest(plan)
        if identity != signature or generation_key != "worker-cycle:" + journal_key_digest([
            job_id, f"v3-stage-result:{signature}",
        ]):
            continue
        stage, group = plan.get("stage"), plan.get("group_id")
        if stage == "lesson":
            return "lesson"
        if stage == "review":
            return "plan" if isinstance(group, str) and group.startswith("practical:simple:plan:") else "review"
        if stage == "repair":
            return "repair"
    return None
