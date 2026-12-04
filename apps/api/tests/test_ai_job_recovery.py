
from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from app.modules.ai.job_recovery import last_saved_generation_stage
from app.modules.ai.v3.stage_checkpoint import _digest
from app.modules.ai.worker_lesson_cycle import WorkerCycleJournal

TENANT = UUID("fa579681-cec7-48cb-bfec-492708b52113")
JOB = "4b7e3ac7-0a01-46ea-92db-15ac037477b7"


def receipt(stage="lesson", group="unit", **overrides):
    plan = {
        "schema": "v3-stage-checkpoint-v1",
        "tenant_id": str(TENANT),
        "job_id": JOB,
        "stage": stage,
        "group_id": group,
        "source_sha256": "a" * 64,
        "route_fingerprint": "b" * 64,
        "request_sha256": "c" * 64,
    }
    plan.update(overrides)
    signature = _digest(plan)
    key = WorkerCycleJournal(str(TENANT), JOB, None)._owned_key(f"v3-stage-result:{signature}")
    return plan, key, signature, "d" * 64


@pytest.mark.asyncio
@pytest.mark.parametrize(("stage", "group", "label"), [
    ("lesson", "unit", "lesson"),
    ("review", "practical:simple:plan:v1:scope", "plan"),
    ("review", "lesson-quality", "review"),
    ("repair", "lesson-correction", "repair"),
])
async def test_reads_only_verified_saved_stage_metadata(stage, group, label):
    db = AsyncMock()
    db.execute.return_value = [receipt(stage, group)]

    assert await last_saved_generation_stage(db, TENANT, JOB) == label
    projection = list(db.execute.await_args.args[0].selected_columns)
    assert len(projection) == 4
    assert not any("content_payload" in str(column) for column in projection)


@pytest.mark.asyncio
async def test_ignores_unowned_or_incomplete_receipts():
    plan, key, signature, response_hash = receipt()
    db = AsyncMock()
    db.execute.return_value = [
        receipt(job_id="some-other-job"),
        receipt(tenant_id=str(UUID(int=1))),
        (plan, key, "unexpected", response_hash),
        (plan, key, signature, None),
        (plan, "worker-cycle:claim", signature, response_hash),
    ]

    assert await last_saved_generation_stage(db, TENANT, JOB) is None
