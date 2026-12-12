import asyncio
from copy import deepcopy
from unittest.mock import AsyncMock

import pytest

from app.modules.ai.v3.extraction_checkpoint import ExtractionOutcomeUnknownError
from app.modules.ai.v3.pending_stage_transactions import KEY, claim_with_pending, finalize_pending
from app.modules.ai.v3.stage_checkpoint import _digest
from tests.unit.test_pending_stage_transactions import TxJournal, args


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault",
    [
        "none",
        "source",
        "claim",
        "result",
        "owner",
        "pending",
        "absent",
        "read_error",
        "cancel",
        "before_commit",
    ],
)
async def test_only_a_verified_durable_commit_can_continue(fault):
    journal = TxJournal()
    options = args(journal, "lesson")
    await claim_with_pending(**options)
    original = journal.sessions
    sessions = []

    def session():
        current = original()
        sessions.append(current)
        if len(sessions) == 1:
            commit = current.commit

            async def lose_ack():
                await commit()
                if fault == "cancel":
                    raise asyncio.CancelledError()
                if fault == "owner":
                    journal.job.user_id = "different"
                if fault == "pending":
                    journal.job.result[KEY] = None
                if fault == "claim":
                    journal.values[options["claim_key"]] = {"claim_token": "x"}
                if fault == "result":
                    other = deepcopy(journal.values[options["result_key"]])
                    other["response"]["ok"] = 1  # equal under Python equality, not the same JSON
                    journal.values[options["result_key"]] = other
                if fault == "absent":
                    del journal.values[options["result_key"]]
                raise TimeoutError("ack lost")

            current.commit = lose_ack
        elif fault == "read_error":
            raise ConnectionError()
        return current

    journal.sessions = session
    verify = AsyncMock(side_effect=[fault != "before_commit", fault != "source"])
    value = {"identity": _digest(options["plan"]), "response": {"ok": True}}
    completion = finalize_pending(**options, value=value, verify_source=verify, readback_on_commit_error=True)
    if fault == "none":
        assert await completion == {"ok": True}
        assert verify.await_count == 2
        assert journal.values[options["result_key"]] == value
        assert await claim_with_pending(**options, verify_source=AsyncMock(return_value=True)) == {"ok": True}
        assert len(sessions) == 3
    else:
        with pytest.raises(ExtractionOutcomeUnknownError):
            await completion
        assert len(sessions) == (1 if fault in ("before_commit", "cancel") else 2)


@pytest.mark.asyncio
async def test_worker_reads_back_durable_result_and_does_not_reinvoke_on_restart():
    from app.modules.ai.v3.revision_policy import SIMPLE_COURSE_REVIEW_V12_POLICY
    from app.modules.ai.v3.stage_checkpoint import stage_once
    from tests.unit.test_pending_stage_journal import journal, stage_args

    active, fake = journal()
    active.review_policy_bound = True
    active.expected_review_policy = SIMPLE_COURSE_REVIEW_V12_POLICY
    fake.job.params["source_analysis"]["v3_review_policy"] = SIMPLE_COURSE_REVIEW_V12_POLICY
    active.verify_source = AsyncMock(return_value=True)

    async def reply():
        fake.fail_ack = True
        return {"lesson": "already saved"}

    invoke = AsyncMock(side_effect=reply)
    assert await stage_once(**stage_args(active, invoke)) == {"lesson": "already saved"}
    assert KEY not in fake.job.result
    fake.fail_ack = False
    assert await stage_once(**stage_args(active, invoke)) == {"lesson": "already saved"}
    invoke.assert_awaited_once()
