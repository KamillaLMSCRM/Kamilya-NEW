"""Owned explicit retry authorizations must never erase unknown-call custody."""

import copy
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.modules.ai import job_service
from app.modules.ai.production_smoke_route import PRODUCTION_SMOKE_TENANT
from app.modules.ai.qa_luna_dev_route import QA_TENANT
from app.modules.ai.v3 import explicit_stage_retry as retry
from app.modules.ai.v3.pending_stage_transactions import KEY as PENDING_KEY
from app.modules.ai.v3.qa_luna_pending_policy import KEY as ROUTE_KEY
from app.modules.ai.v3.qa_luna_pending_policy import MANAGED_POLICY
from app.modules.ai.v3.revision_policy import (
    POLICY as REVISION_POLICY,
)
from app.modules.ai.v3.revision_policy import (
    SIMPLE_COURSE_REVIEW_V9_POLICY,
    SIMPLE_COURSE_REVIEW_V11_POLICY,
    SIMPLE_COURSE_REVIEW_V12_POLICY,
)
from app.modules.ai.v3.stage_checkpoint import _digest
from app.modules.source_editorial_review.service import SOURCE_PINS
from tests.unit.test_ai_job_admission import _CommitSession
from tests.unit.test_owned_stage_inspection import setup_journal


@pytest.mark.parametrize(
    "override",
    [
        {"acknowledge_unknown_outcome": False},
        {"acknowledge_unknown_outcome": "true"},
        {"acknowledge_unknown_outcome": 1},
        {"stage_sha256": "bad"},
        {"stage_sha256": "A" * 64},
        {"recovery_id": "bad"},
    ],
)
def test_retry_request_rejects_unacknowledged_or_invalid_identity(override):
    value = {"stage_sha256": "a" * 64, "recovery_id": str(uuid4()), "acknowledge_unknown_outcome": True}
    value.update(override)
    with pytest.raises(ValidationError):
        retry.UnknownStageRetryRequest(**value)


def test_retry_request_requires_explicit_acknowledgment():
    with pytest.raises(ValidationError):
        retry.UnknownStageRetryRequest(stage_sha256="a" * 64, recovery_id=uuid4())


def test_retry_request_rejects_client_supplied_recovery_overrides():
    with pytest.raises(ValidationError):
        retry.UnknownStageRetryRequest(
            stage_sha256="a" * 64,
            recovery_id=uuid4(),
            acknowledge_unknown_outcome=True,
            explicit_recovery={"policy": "client-controlled"},
        )


def test_retry_plan_without_ledger_preserves_original_exactly():
    plan = {
        "schema": "v3-stage-checkpoint-v1",
        "tenant_id": str(QA_TENANT),
        "job_id": str(uuid4()),
        "stage": "review",
        "group_id": "practical:simple:plan:v9:" + "c" * 64 + ":output=32768",
        "source_sha256": "a" * 64,
        "route_fingerprint": "b" * 64,
        "request_sha256": "d" * 64,
    }
    original = copy.deepcopy(plan)
    assert retry.retry_plan(plan, None) == original and plan == original


@pytest.fixture
def owned_case(monkeypatch):
    fake = setup_journal()
    actor, job_id = uuid4(), uuid4()
    fake.tenant_id, fake.job_id = str(QA_TENANT), str(job_id)
    fake.job.user_id, fake.job.tenant_id, fake.job.id = actor, QA_TENANT, job_id
    fake.job.status, fake.job.course_id, fake.job.errors = "interrupted", None, ["synthetic prior error"]
    document = str(uuid4())
    pins = {"synthetic": "owned-source-pins"}
    fake.job.params = {
        "documents": [document],
        "source_analysis": {
            "analysis_mode": "direct_source",
            "generation_engine": "evidence_v3",
            "v3_review_policy": SIMPLE_COURSE_REVIEW_V9_POLICY,
            ROUTE_KEY: MANAGED_POLICY,
            SOURCE_PINS: pins,
        },
    }
    plan = {
        "schema": "v3-stage-checkpoint-v1",
        "tenant_id": str(QA_TENANT),
        "job_id": str(job_id),
        "stage": "lesson",
        "group_id": "practical:simple:author-unit:v9:"
        + "c" * 64
        + ":plan="
        + "e" * 64
        + ":unit="
        + "f" * 64
        + ":output=32768",
        "source_sha256": "a" * 64,
        "route_fingerprint": "b" * 64,
        "request_sha256": "d" * 64,
    }
    digest, token = _digest(plan), "9" * 32
    claim, result = "v3-stage-claim:" + digest, "v3-stage-result:" + digest
    fake.plans.update({claim: copy.deepcopy(plan), result: copy.deepcopy(plan)})
    fake.values[claim] = {"identity": digest, "claim_token": token}
    fake.job.result = {
        PENDING_KEY: {
            "policy": "v3-pending-stages-v1",
            "entries": {digest: {"claim_key": claim, "result_key": result, "token": token}},
        },
        "v3_owned_route_binding": {"policy": "v3-owned-route-binding-v1", "fingerprint": "b" * 64},
        "other": {"must": "survive"},
    }
    settings = SimpleNamespace(
        DEPLOYMENT_ENVIRONMENT="render-development",
        AI_MANAGED_LUNA_QA_DEV_ENABLED=True,
        AI_DIRECT_LUNA_QA_DEV_ENABLED=False,
        AI_QA_LUNA_DEV_ENABLED=True,
    )
    monkeypatch.setattr(retry, "PendingStageJournal", lambda *_: fake)
    resolve_pins = AsyncMock(return_value={"synthetic": "approved"})
    monkeypatch.setattr("app.modules.source_editorial_review.service.resolve_pins", resolve_pins)
    inventory = AsyncMock(return_value={})
    monkeypatch.setattr(retry, "completed_inventory", inventory)
    return SimpleNamespace(
        fake=fake,
        job=fake.job,
        actor=actor,
        settings=settings,
        plan=plan,
        digest=digest,
        claim=claim,
        result=result,
        document=document,
        pins=pins,
        resolve_pins=resolve_pins,
        inventory=inventory,
    )


def metadata_case(case):
    case.job.params['source_analysis']['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V11_POLICY
    case.plan = {**case.plan, 'stage': 'repair',
        'group_id': 'practical:simple:repair-evidence:v11:'+'c'*64+':unit='+'e'*64+':proposal='+'f'*64+':output=32768'}
    case.digest = _digest(case.plan)
    case.claim, case.result = 'v3-stage-claim:'+case.digest, 'v3-stage-result:'+case.digest
    case.fake.plans.update({case.claim: copy.deepcopy(case.plan), case.result: copy.deepcopy(case.plan)})
    case.fake.values[case.claim] = {'identity': case.digest, 'claim_token': '9'*32}
    case.job.result[PENDING_KEY]['entries'] = {case.digest: {
        'claim_key': case.claim, 'result_key': case.result, 'token': '9'*32}}
    return case


@pytest.mark.asyncio
async def test_production_smoke_repair_fences_and_reuses_native_prefix(owned_case):
    c = owned_case
    c.job.tenant_id = PRODUCTION_SMOKE_TENANT
    c.settings.DEPLOYMENT_ENVIRONMENT = "kz-production"
    c.settings.AI_PRODUCTION_SMOKE_LUNA_ONLY = True
    c.job.errors = ["generation_stage_outcome_unknown"]
    analysis = c.job.params["source_analysis"]
    del analysis[ROUTE_KEY]
    analysis.update(v3_review_policy=SIMPLE_COURSE_REVIEW_V12_POLICY, v3_revision_policy=REVISION_POLICY)
    c.job.result["v3_native_profile_binding"] = {
        "policy": "v3-native-profile-binding-v1", "fingerprint": "b" * 64}
    target = {**c.plan, "tenant_id": str(PRODUCTION_SMOKE_TENANT), "stage": "repair",
              "group_id": f"practical:simple:lookup:v12:{'c'*64}:base={'e'*64}:context={'f'*64}:round=0:output=32768"}
    digest = _digest(target)
    claim, result = "v3-stage-claim:" + digest, "v3-stage-result:" + digest
    c.fake.plans.update({claim: target, result: target})
    c.fake.values[claim] = {"identity": digest, "claim_token": "9" * 32}
    c.job.result[PENDING_KEY]["entries"] = {digest: {"claim_key": claim, "result_key": result, "token": "9" * 32}}
    old = {**target, "stage": "lesson", "group_id": target["group_id"].replace("base=" + "e" * 64, "base=" + "a" * 64)}
    old_digest = _digest(old)
    response = {"result": "synthetic existing lesson"}
    saved = {"identity": old_digest, "response": response, "response_sha256": _digest(response)}
    c.inventory.return_value = {old_digest: {"plan": old, "response_sha256": _digest(response),
                                              "checkpoint_sha256": _digest(saved)}}

    assert await retry.retry_candidate(None, c.job, uuid4(), c.settings) is None
    c.settings.AI_PRODUCTION_SMOKE_LUNA_ONLY = False
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None
    c.settings.AI_PRODUCTION_SMOKE_LUNA_ONLY = True
    request = retry.UnknownStageRetryRequest(stage_sha256=digest, recovery_id=uuid4(),
                                              acknowledge_unknown_outcome=True)
    await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    assert c.fake.values[claim]["identity"] == digest
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None
    guard = SimpleNamespace(explicit_stage_retries=retry.checked_ledger(c.job.params),
                            read_owned_value=AsyncMock(return_value=saved))
    with pytest.raises(ValueError, match="prefix_incomplete"):
        await retry.guard_recovery_stage(guard, target)
    await retry.guard_recovery_stage(guard, old)
    await retry.guard_recovery_stage(guard, target)
    assert retry.retry_plan(old, guard.explicit_stage_retries) == old
    assert retry.retry_plan(target, guard.explicit_stage_retries)["explicit_recovery"]["original_stage_sha256"] == digest
    guard.read_owned_value.return_value = {**saved, "response_ordered_json": "changed"}
    with pytest.raises(ValueError, match="cached_result_changed"):
        await retry.guard_recovery_stage(guard, old)


@pytest.mark.asyncio
async def test_v11_metadata_retry_preserves_original_claim_and_authorizes_one_nonce(owned_case):
    c = metadata_case(owned_case)
    before = copy.deepcopy((c.fake.plans, c.fake.values))
    assert (await retry.retry_candidate(None, c.job, c.actor, c.settings))['stage'] == c.digest
    request = retry.UnknownStageRetryRequest(stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True)
    entry = await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    assert (c.fake.plans, c.fake.values) == before
    assert entry['original_plan'] == c.plan and PENDING_KEY not in c.job.result
    changed = retry.retry_plan(c.plan, c.job.params[retry.KEY])
    assert changed['explicit_recovery']['original_stage_sha256'] == c.digest
    assert _digest(changed) != c.digest
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None
    with pytest.raises(ValueError, match='explicit_stage_retry_unverified'):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, request)


@pytest.mark.asyncio
async def test_v11_does_not_enable_unknown_author_or_plan_retries(owned_case):
    c = owned_case
    c.job.params['source_analysis']['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V11_POLICY
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None


@pytest.mark.asyncio
async def test_v9_does_not_enable_metadata_retry_from_another_policy(owned_case):
    c = metadata_case(owned_case)
    c.job.params['source_analysis']['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V9_POLICY
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None


@pytest.mark.asyncio
async def test_v11_frontier_requires_exact_entire_saved_prefix(owned_case):
    c = metadata_case(owned_case)
    inventory = {}
    groups = [
        ('review', 'practical:simple:plan:v11:'+'c'*64+':output=32768'),
        ('repair', 'practical:simple:plan-accounting:v11:'+'c'*64+':unit='+'e'*64+':output=32768'),
        ('lesson', 'practical:simple:author-unit:v9:'+'c'*64+':plan='+'e'*64+':unit='+'f'*64+':output=32768')]
    metadata = {'model': 'gpt-6-luna', 'usage': {'input_tokens': 12, 'output_tokens': 3,
        'cached_input_tokens': None, 'reasoning_tokens': None}}
    plans = []
    for index, (stage, group) in enumerate(groups):
        plan = {**c.plan, 'stage': stage, 'group_id': group}
        digest = _digest(plan)
        value = {'identity': digest, 'response': {'cached': index}, 'direct_metadata': metadata,
            'response_sha256': _digest({'cached': index}), 'direct_metadata_sha256': _digest(metadata)}
        c.fake.plans['v3-stage-result:'+digest] = plan
        c.fake.values['v3-stage-result:'+digest] = value
        inventory[digest] = {'plan': plan, 'response_sha256': value['response_sha256'],
            'direct_metadata_sha256': value['direct_metadata_sha256']}
        plans.append(plan)
    c.inventory.return_value = inventory
    await retry.authorize_retry(None, c.job, c.actor, c.settings,
        retry.UnknownStageRetryRequest(stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True))
    c.fake.explicit_stage_retries = c.job.params[retry.KEY]
    await retry.guard_recovery_stage(c.fake, plans[0])
    with pytest.raises(ValueError, match='explicit_stage_retry_prefix_incomplete'):
        await retry.guard_recovery_stage(c.fake, c.plan)
    for plan in plans[1:]:
        await retry.guard_recovery_stage(c.fake, plan)
    await retry.guard_recovery_stage(c.fake, c.plan)
    c.fake.values['v3-stage-result:'+_digest(plans[1])]['response'] = {'changed': True}
    with pytest.raises(ValueError, match='explicit_stage_retry_cached_result_changed'):
        await retry.guard_recovery_stage(c.fake, plans[1])


@pytest.mark.asyncio
async def test_authorization_preserves_unknown_call_and_cached_stages(owned_case):
    c = owned_case
    cached = [{"schema": "v3-stage-checkpoint-v1", "stage": f"cached-{i}"} for i in range(13)]
    for i, prior in enumerate(cached):
        c.fake.plans[f"cached-{i}"] = copy.deepcopy(prior)
        c.fake.values[f"cached-{i}"] = {"response": {"cached": i}}
    before_plans, before_values = copy.deepcopy(c.fake.plans), copy.deepcopy(c.fake.values)
    previous_result = copy.deepcopy(c.job.result)
    request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    candidate = await retry.retry_candidate(None, c.job, c.actor, c.settings)
    assert candidate["stage"] == c.digest and candidate["original_plan"] == c.plan
    archived = await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    c.resolve_pins.assert_awaited_once_with(None, QA_TENANT, (c.document,), c.pins)
    c.inventory.assert_awaited_once_with(None, c.job, c.actor)
    ledger = retry.checked_ledger(c.job.params)
    assert ledger["entries"][c.digest] == archived
    assert archived["original_plan"] == c.plan and archived["pending_sha256"] == _digest(previous_result[PENDING_KEY])
    assert archived["completed_stages"] == {}
    assert archived["previous_status"] == "interrupted" and archived["previous_errors"] == ["synthetic prior error"]
    assert (archived["prior_outcome"], archived["prior_usage"], archived["prior_cost"]) == ("UNKNOWN",) * 3
    assert c.job.result == {k: v for k, v in previous_result.items() if k != PENDING_KEY}
    assert c.fake.plans == before_plans and c.fake.values == before_values
    recovered = retry.retry_plan(c.plan, ledger)
    assert recovered == {
        **c.plan,
        "explicit_recovery": {
            "policy": retry.POLICY,
            "original_stage_sha256": c.digest,
            "recovery_id": str(request.recovery_id),
        },
    }
    assert c.plan == candidate["original_plan"]
    for prior in cached:
        assert retry.retry_plan(prior, ledger) == prior
    preserved = (copy.deepcopy(c.job.params), copy.deepcopy(c.job.result))
    with pytest.raises(ValueError):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    assert (c.job.params, c.job.result) == preserved


@pytest.mark.asyncio
async def test_changed_source_approval_never_mutates_job_or_checkpoints(owned_case):
    c = owned_case
    c.resolve_pins.side_effect = ValueError("source approval changed")
    request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(ValueError, match="explicit_stage_retry_source_unverified"):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    c.resolve_pins.assert_awaited_once_with(None, QA_TENANT, (c.document,), c.pins)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before


@pytest.mark.asyncio
async def test_completed_inventory_failure_never_mutates_job_or_checkpoints(owned_case):
    c = owned_case
    c.inventory.side_effect = RuntimeError("synthetic inventory unavailable")
    request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(RuntimeError, match="synthetic inventory unavailable"):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    c.inventory.assert_awaited_once_with(None, c.job, c.actor)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before


@pytest.mark.asyncio
@pytest.mark.parametrize("fault", ["missing_documents", "empty_documents", "duplicate_documents", "missing_pins"])
async def test_missing_source_binding_rejected_before_mutation(owned_case, fault):
    c = owned_case
    if fault == "missing_documents":
        del c.job.params["documents"]
    elif fault == "empty_documents":
        c.job.params["documents"] = []
    elif fault == "duplicate_documents":
        c.job.params["documents"] *= 2
    else:
        del c.job.params["source_analysis"][SOURCE_PINS]
    request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(ValueError, match="explicit_stage_retry_source_unverified"):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    c.resolve_pins.assert_not_awaited()
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before


@pytest.mark.asyncio
@pytest.mark.parametrize("reuse_id", [True, False])
async def test_second_operation_rejected_for_distinct_unknown_stage(owned_case, reuse_id):
    c = owned_case
    request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    await retry.authorize_retry(None, c.job, c.actor, c.settings, request)
    second = {**c.plan, "request_sha256": "7" * 64}
    digest, token = _digest(second), "8" * 32
    claim, result = "v3-stage-claim:" + digest, "v3-stage-result:" + digest
    c.fake.plans.update({claim: second, result: copy.deepcopy(second)})
    c.fake.values[claim] = {"identity": digest, "claim_token": token}
    c.job.result[PENDING_KEY] = {
        "policy": "v3-pending-stages-v1",
        "entries": {digest: {"claim_key": claim, "result_key": result, "token": token}},
    }
    other_request = retry.UnknownStageRetryRequest(
        stage_sha256=digest, recovery_id=request.recovery_id if reuse_id else uuid4(), acknowledge_unknown_outcome=True
    )
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    assert await retry.retry_candidate(None, c.job, c.actor, c.settings) is None
    with pytest.raises(ValueError):
        await retry.authorize_retry(None, c.job, c.actor, c.settings, other_request)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault",
    [
        "wrong_actor",
        "wrong_tenant",
        "running",
        "failed",
        "course",
        "environment",
        "managed_disabled",
        "direct_enabled",
        "foreign_engine",
        "foreign_policy",
        "foreign_route",
        "source_first",
        "source_first_partitioned",
        "wrong_stage",
        "claim_marker",
        "result_present",
        "plan_source",
        "plan_route",
        "plan_owner",
        "plan_request",
        "recovered_stage",
        "two_pending",
        "bad_ledger",
    ],
)
async def test_rejected_retry_never_mutates_job_or_private_checkpoints(owned_case, fault):
    c, actor = owned_case, owned_case.actor
    if fault == "wrong_actor":
        actor = uuid4()
    elif fault == "wrong_tenant":
        c.job.tenant_id = uuid4()
    elif fault == "running":
        c.job.status = "running"
    elif fault == "failed":
        c.job.status = "failed"
    elif fault == "course":
        c.job.course_id = uuid4()
    elif fault == "environment":
        c.settings.DEPLOYMENT_ENVIRONMENT = "production"
    elif fault == "managed_disabled":
        c.settings.AI_MANAGED_LUNA_QA_DEV_ENABLED = False
    elif fault == "direct_enabled":
        c.settings.AI_DIRECT_LUNA_QA_DEV_ENABLED = True
    elif fault == "foreign_engine":
        c.job.params["source_analysis"]["generation_engine"] = "source_first_qa_v1"
    elif fault == "foreign_policy":
        c.job.params["source_analysis"]["v3_review_policy"] = "other"
    elif fault == "foreign_route":
        c.job.params["source_analysis"][ROUTE_KEY] = "other"
    elif fault == "source_first":
        c.job.result["source_first_commit_intent"] = None
    elif fault == "source_first_partitioned":
        c.job.result["source_first_partitioned_commit_intent"] = None
    elif fault == "claim_marker":
        c.fake.values[c.claim]["claim_token"] = "8" * 32
    elif fault == "result_present":
        c.fake.values[c.result] = {"existing": True}
    elif fault == "plan_source":
        c.fake.plans[c.claim]["source_sha256"] = "0" * 64
    elif fault == "plan_route":
        c.job.result["v3_owned_route_binding"]["fingerprint"] = "0" * 64
    elif fault == "plan_owner":
        c.fake.plans[c.result]["job_id"] = str(uuid4())
    elif fault == "plan_request":
        c.fake.plans[c.result]["request_sha256"] = "0" * 64
    elif fault == "recovered_stage":
        plan = {
            **c.plan,
            "explicit_recovery": {
                "policy": retry.POLICY,
                "original_stage_sha256": c.digest,
                "recovery_id": str(uuid4()),
            },
        }
        digest = _digest(plan)
        claim, result, token = "v3-stage-claim:" + digest, "v3-stage-result:" + digest, "9" * 32
        c.fake.plans.update({claim: plan, result: copy.deepcopy(plan)})
        c.fake.values[claim] = {"identity": digest, "claim_token": token}
        c.job.result[PENDING_KEY]["entries"] = {digest: {"claim_key": claim, "result_key": result, "token": token}}
        c.digest = digest
    elif fault == "two_pending":
        c.job.result[PENDING_KEY]["entries"]["1" * 64] = {
            "claim_key": "claim-other",
            "result_key": "result-other",
            "token": "2" * 32,
        }
    elif fault == "bad_ledger":
        c.job.params[retry.KEY] = {"policy": retry.POLICY, "entries": {}}
    digest = "0" * 64 if fault == "wrong_stage" else c.digest
    request = retry.UnknownStageRetryRequest(stage_sha256=digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True)
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(ValueError):
        await retry.authorize_retry(None, c.job, actor, c.settings, request)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before


@pytest.fixture
def resume_case(owned_case, monkeypatch):
    c = owned_case
    c.job.stage, c.job.message = "interrupted", "held"
    c.job.completed_at, c.job.started_at = None, None
    c.job.result["resume_count"] = 4
    for i in range(13):
        c.fake.plans[f"cached-{i}"] = {"stage": f"cached-{i}"}
        c.fake.values[f"cached-{i}"] = {"response": {"cached": i}}
    monkeypatch.setattr(job_service, "_lock_tenant_row", AsyncMock())
    monkeypatch.setattr(job_service, "get_ai_job", AsyncMock(return_value=c.job))
    c.active_count = AsyncMock(return_value=0)
    monkeypatch.setattr(job_service, "count_active_ai_jobs", c.active_count)
    monkeypatch.setattr(job_service, "build_ai_job_queue_metadata", AsyncMock(return_value={"queue_position": 1}))
    monkeypatch.setattr("app.core.config.get_settings", lambda: c.settings)
    c.db = _CommitSession()
    c.dispatcher = job_service.InMemoryAIJobDispatcher()
    c.request = retry.UnknownStageRetryRequest(
        stage_sha256=c.digest, recovery_id=uuid4(), acknowledge_unknown_outcome=True
    )
    return c


async def resume(c):
    return await job_service.resume_interrupted_ai_job(
        c.db,
        job=c.job,
        tenant_id=QA_TENANT,
        task_kwargs={"job_id": str(c.job.id)},
        active_limit=1,
        worker_concurrency=1,
        historical_estimate_seconds=60,
        dispatcher=c.dispatcher,
        retry_request=c.request,
        retry_actor_id=c.actor,
    )


@pytest.mark.asyncio
async def test_real_resume_authorizes_one_delivery_and_keeps_private_and_cached_history(resume_case):
    c = resume_case
    old_plans, old_values = copy.deepcopy(c.fake.plans), copy.deepcopy(c.fake.values)
    old_pending = copy.deepcopy(c.job.result[PENDING_KEY])
    resumed, metadata = await resume(c)
    job_service._lock_tenant_row.assert_awaited_once_with(c.db, QA_TENANT)
    job_service.get_ai_job.assert_awaited_once_with(c.db, str(c.job.id), tenant_id=str(QA_TENANT), for_update=True)
    assert resumed is c.job and resumed.status == "pending" and resumed.result["resume_count"] == 5
    assert metadata["queue_position"] == 1 and c.db.flushed == 1 and c.db.committed == 1
    assert PENDING_KEY not in resumed.result
    archived = retry.checked_ledger(resumed.params)["entries"][c.digest]
    assert archived["original_plan"] == c.plan and archived["pending_sha256"] == _digest(old_pending)
    assert archived["prior_outcome"] == archived["prior_usage"] == archived["prior_cost"] == "UNKNOWN"
    assert c.fake.plans == old_plans and c.fake.values == old_values
    assert len(c.dispatcher.submissions) == 1
    name, task_id, kwargs = c.dispatcher.submissions[0]
    assert name == "generate_course" and task_id == resumed.result["delivery_task_id"]
    assert kwargs == {"job_id": str(c.job.id)}
    after = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(job_service.AIJobSubmissionUnavailableError):
        await resume(c)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == after
    assert len(c.dispatcher.submissions) == 1 and c.db.committed == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("fault", ["active_limit", "changed_approval", "inventory_unavailable"])
async def test_real_resume_rejection_precedes_mutation_commit_and_dispatch(resume_case, fault):
    c = resume_case
    if fault == "active_limit":
        c.active_count.return_value = 1
        expected = job_service.AIJobAdmissionLimitReachedError
    elif fault == "changed_approval":
        c.resolve_pins.side_effect = ValueError("approval changed")
        expected = job_service.AIJobSubmissionUnavailableError
    else:
        c.inventory.side_effect = RuntimeError("synthetic inventory unavailable")
        expected = RuntimeError
    before = tuple(copy.deepcopy(x) for x in (c.job.params, c.job.result, c.fake.plans, c.fake.values))
    with pytest.raises(expected):
        await resume(c)
    assert (c.job.params, c.job.result, c.fake.plans, c.fake.values) == before
    assert c.job.status == "interrupted" and c.db.flushed == c.db.committed == 0
    assert c.dispatcher.submissions == []
    if fault == "active_limit":
        c.resolve_pins.assert_not_awaited()


@pytest.mark.asyncio
async def test_unknown_dispatch_keeps_queued_delivery_and_retry_ledger(resume_case):
    c = resume_case
    sent = []

    class UnknownDispatcher:
        def dispatch(self, name, *, task_id, kwargs):
            sent.append((name, task_id, kwargs))
            raise job_service.AIJobDispatchOutcomeUnknownError("synthetic")

    c.dispatcher = UnknownDispatcher()
    with pytest.raises(job_service.AIJobDispatchOutcomeUnknownError):
        await resume(c)
    assert c.db.committed == 1 and len(sent) == 1 and c.job.status == "pending"
    assert sent[0][1] == c.job.result["delivery_task_id"]
    assert PENDING_KEY not in c.job.result and c.digest in retry.checked_ledger(c.job.params)["entries"]
    assert c.claim in c.fake.values and c.result in c.fake.plans


def literal_case(case):
    case.job.params['source_analysis']['v3_review_policy'] = SIMPLE_COURSE_REVIEW_V12_POLICY
    group = 'practical:simple:lookup:v12:' + 'c' * 64 + ':base=' + 'e' * 64
    group += ':context=' + 'f' * 64 + ':round=0:output=32768'
    case.plan = {**case.plan, 'stage': 'repair', 'group_id': group}
    case.digest = _digest(case.plan)
    case.claim, case.result = 'v3-stage-claim:' + case.digest, 'v3-stage-result:' + case.digest
    case.fake.plans.update({case.claim: copy.deepcopy(case.plan), case.result: copy.deepcopy(case.plan)})
    case.fake.values[case.claim] = {'identity': case.digest, 'claim_token': '9' * 32}
    case.job.result[PENDING_KEY]['entries'] = {case.digest: {
        'claim_key': case.claim, 'result_key': case.result, 'token': '9' * 32}}
    case.job.result[retry.REJECTION_KEY] = {
        'policy': 'v3-response-rejection-receipt-v1', 'entries': {case.digest: {
            'policy': 'managed-http-rejection-v1', 'stage': case.digest, 'status': 503,
            'code': 'unavailable', 'user_id': str(case.actor), 'tenant_id': str(QA_TENANT),
            'route_fingerprint': case.plan['route_fingerprint'], 'job_id': str(case.job.id),
        }},
    }
    return case


@pytest.mark.asyncio
@pytest.mark.parametrize('changed', ['absent', 'different_route', 'different_actor', 'other_error'])
async def test_v12_requires_the_owned_unavailable_receipt(owned_case, changed):
    case = literal_case(owned_case)
    receipts = case.job.result[retry.REJECTION_KEY]['entries']
    if changed == 'absent':
        del receipts[case.digest]
    elif changed == 'different_route':
        receipts[case.digest]['route_fingerprint'] = 'd' * 64
    elif changed == 'different_actor':
        receipts[case.digest]['user_id'] = str(uuid4())
    else:
        receipts[case.digest]['code'] = 'timeout'
    assert await retry.retry_candidate(None, case.job, case.actor, case.settings) is None


@pytest.mark.asyncio
async def test_v12_resume_changes_only_rejected_lookup_after_exact_prefix(owned_case):
    case = literal_case(owned_case)
    prefix = {**case.plan, 'stage': 'review',
              'group_id': case.plan['group_id'].replace(':base=' + 'e' * 64, ':base=' + '0' * 64)}
    digest = _digest(prefix)
    metadata = {'model': 'gpt-6-luna', 'usage': {'input_tokens': 12, 'output_tokens': 3,
        'cached_input_tokens': None, 'reasoning_tokens': None}}
    checksum = _digest({'answer': 'retained'})
    record = {'identity': digest, 'response': {'answer': 'retained'}, 'direct_metadata': metadata,
              'response_sha256': checksum, 'direct_metadata_sha256': _digest(metadata)}
    case.fake.plans['v3-stage-result:' + digest] = prefix
    case.fake.values['v3-stage-result:' + digest] = record
    case.inventory.return_value = {digest: {'plan': prefix, 'response_sha256': checksum,
                                            'direct_metadata_sha256': _digest(metadata)}}
    before = copy.deepcopy((case.fake.plans, case.fake.values))
    request = retry.UnknownStageRetryRequest(stage_sha256=case.digest, recovery_id=uuid4(),
                                             acknowledge_unknown_outcome=True)
    await retry.authorize_retry(None, case.job, case.actor, case.settings, request)
    assert (case.fake.plans, case.fake.values) == before
    assert retry.REJECTION_KEY in case.job.result
    case.fake.explicit_stage_retries = case.job.params[retry.KEY]
    with pytest.raises(ValueError, match='explicit_stage_retry_prefix_incomplete'):
        await retry.guard_recovery_stage(case.fake, case.plan)
    await retry.guard_recovery_stage(case.fake, prefix)
    await retry.guard_recovery_stage(case.fake, case.plan)
    assert retry.retry_plan(prefix, case.fake.explicit_stage_retries) == prefix
    recovered = retry.retry_plan(case.plan, case.fake.explicit_stage_retries)
    assert recovered['explicit_recovery']['original_stage_sha256'] == case.digest
    assert _digest(recovered) != case.digest


@pytest.mark.asyncio
async def test_v12_timeout_replaces_only_the_proved_whole_course_editor(owned_case):
    case = literal_case(owned_case)
    base = 'practical:simple:review-content:v9:' + 'c' * 64 + ':unit=' + 'd' * 64
    old_base = _digest(base.replace(':review-content:', ':editor-joint:'))
    original = {**case.plan, 'group_id': case.plan['group_id'].replace(':base=' + 'e' * 64, ':base=' + old_base)}
    old_digest = _digest(original)
    claim, result = 'v3-stage-claim:' + old_digest, 'v3-stage-result:' + old_digest
    case.fake.plans.update({claim: original, result: original})
    case.fake.values[claim] = {'identity': old_digest, 'claim_token': '9' * 32}
    case.job.result[PENDING_KEY]['entries'] = {old_digest: {'claim_key': claim, 'result_key': result, 'token': '9' * 32}}
    receipt = case.job.result[retry.REJECTION_KEY]['entries'][case.digest]
    case.job.result[retry.REJECTION_KEY]['entries'] = {old_digest: {**receipt, 'stage': old_digest, 'code': 'timeout'}}
    prefix = {**original, 'stage': 'review',
              'group_id': original['group_id'].replace(':base=' + old_base, ':base=' + _digest(base))}
    digest = _digest(prefix)
    prefix_key = 'v3-stage-result:' + digest
    case.fake.plans[prefix_key] = prefix
    response = {'base_group': base, 'results': [{'narrative_sources': {str(i): ['SRC1'] for i in range(6)}}]}
    metadata = {'model': 'gpt-6-luna', 'usage': {'input_tokens': 12, 'output_tokens': 3,
        'cached_input_tokens': None, 'reasoning_tokens': None}}
    case.fake.values[prefix_key] = {'identity': digest, 'response': response, 'direct_metadata': metadata,
                                    'response_sha256': _digest(response), 'direct_metadata_sha256': _digest(metadata)}
    case.inventory.return_value = {digest: {'plan': prefix, 'response_sha256': _digest(response),
                                           'direct_metadata_sha256': _digest(metadata)}}
    db = SimpleNamespace(scalars=AsyncMock(return_value=SimpleNamespace(
        all=lambda: [SimpleNamespace(plan_payload=prefix, generation_key=case.fake._owned_key(prefix_key))])))
    before = copy.deepcopy((case.fake.plans, case.fake.values))
    request = retry.UnknownStageRetryRequest(stage_sha256=old_digest, recovery_id=uuid4(),
                                             acknowledge_unknown_outcome=True)
    entry = await retry.authorize_retry(db, case.job, case.actor, case.settings, request)
    assert (case.fake.plans, case.fake.values) == before
    assert entry['replacement'] == 'bounded-joint-editor-v1'
    case.fake.explicit_stage_retries = case.job.params[retry.KEY]
    batch = {**original, 'group_id': original['group_id'].replace(':context=' + 'f' * 64, ':context=' + '1' * 64)}
    with pytest.raises(ValueError, match='explicit_stage_retry_retired_joint_request'):
        await retry.guard_recovery_stage(case.fake, original)
    with pytest.raises(ValueError, match='explicit_stage_retry_prefix_incomplete'):
        await retry.guard_recovery_stage(case.fake, batch)
    await retry.guard_recovery_stage(case.fake, prefix)
    with pytest.raises(ValueError, match='explicit_stage_retry_request_changed'):
        await retry.guard_recovery_stage(case.fake, {**batch, 'route_fingerprint': '2' * 64})
    await retry.guard_recovery_stage(case.fake, batch)
    assert retry.retry_plan(batch, case.fake.explicit_stage_retries) == batch


@pytest.mark.asyncio
async def test_v12_review_400_requires_exact_old_wire_and_every_saved_response(owned_case):
    case = literal_case(owned_case)
    old = {**case.plan, "stage": "review"}
    digest = _digest(old)
    claim, result = "v3-stage-claim:" + digest, "v3-stage-result:" + digest
    case.fake.plans.update({claim: old, result: old})
    case.fake.values[claim] = {"identity": digest, "claim_token": "9" * 32}
    case.job.result[PENDING_KEY]["entries"] = {
        digest: {"claim_key": claim, "result_key": result, "token": "9" * 32},
    }
    receipt = case.job.result[retry.REJECTION_KEY]["entries"][case.digest]
    case.job.result[retry.REJECTION_KEY]["entries"] = {
        digest: {**receipt, "stage": digest, "status": 400, "code": "invalid_input"},
    }
    case.job.params["source_analysis"][retry.SOURCE_ACCESS_KEY] = {"policy": "literal-reference-access-v1"}
    prefix = {**case.plan, "stage": "lesson", "group_id": old["group_id"].replace(":base=" + "e" * 64, ":base=" + "a" * 64)}
    prefix_id = _digest(prefix)
    response = {"checkpoint": True}
    usage = {"model": "gpt-6-luna", "usage": {"input_tokens": 15, "output_tokens": 7,
             "cached_input_tokens": None, "reasoning_tokens": None}}
    prefix_key = "v3-stage-result:" + prefix_id
    case.fake.plans[prefix_key] = prefix
    case.fake.values[prefix_key] = {
        "identity": prefix_id, "response": response, "direct_metadata": usage,
        "response_sha256": _digest(response), "direct_metadata_sha256": _digest(usage),
    }
    case.inventory.return_value = {
        prefix_id: {"plan": prefix, "response_sha256": _digest(response), "direct_metadata_sha256": _digest(usage)},
    }
    request = retry.UnknownStageRetryRequest(stage_sha256=digest, recovery_id=uuid4(),
                                             acknowledge_unknown_outcome=True)
    entry = await retry.authorize_retry(None, case.job, case.actor, case.settings, request)
    assert entry["replacement"] == retry.COMPACT_REVIEW_WIRE
    case.fake.explicit_stage_retries = case.job.params[retry.KEY]
    compact = {**old, "request_sha256": "8" * 64}
    with pytest.raises(ValueError, match="explicit_stage_retry_request_changed"):
        await retry.guard_recovery_stage(case.fake, compact, old)
    await retry.guard_recovery_stage(case.fake, prefix)
    with pytest.raises(ValueError, match="explicit_stage_retry_retired_review_request"):
        await retry.guard_recovery_stage(case.fake, old)
    with pytest.raises(ValueError, match="explicit_stage_retry_request_changed"):
        await retry.guard_recovery_stage(case.fake, compact, {**old, "request_sha256": "a" * 64})
    await retry.guard_recovery_stage(case.fake, compact, old)
    assert case.fake.explicit_retry_reached
