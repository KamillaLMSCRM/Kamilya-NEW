"""One acknowledged retry of an owned unfinished stage, with a frozen prefix."""
from __future__ import annotations

import copy
import re
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StrictBool, field_validator
from sqlalchemy import select

from app.models.ai_generation_checkpoint import AIGenerationRun
from app.modules.ai.production_smoke_route import PRODUCTION_SMOKE_TENANT, uses_production_smoke_route
from app.modules.ai.qa_luna_dev_route import QA_TENANT
from app.modules.ai.v3.pending_rejection_receipt import KEY as REJECTION_KEY
from app.modules.ai.v3.pending_stage_journal import PendingStageJournal
from app.modules.ai.v3.pending_stage_transactions import KEY as PENDING_KEY
from app.modules.ai.v3.pending_stage_transactions import checked_entries
from app.modules.ai.v3.practical_author_transport import is_practical_author_stage
from app.modules.ai.v3.qa_luna_pending_policy import KEY as QA_KEY
from app.modules.ai.v3.qa_luna_pending_policy import MANAGED_POLICY
from app.modules.ai.v3.revision_policy import (
    SIMPLE_COURSE_REVIEW_V9_POLICY,
    SIMPLE_COURSE_REVIEW_V11_POLICY,
    SIMPLE_COURSE_REVIEW_V12_POLICY,
)
from app.modules.ai.v3.source_access_config import BOUNDED_JOINT_EDITOR
from app.modules.ai.v3.source_access_config import KEY as SOURCE_ACCESS_KEY
from app.modules.ai.v3.stage_checkpoint import _digest, _validate_direct_metadata

KEY = 'v3_explicit_stage_retries'
FINALIZE_SAVED_KEY = 'v3_finalize_saved_stages_only'
POLICY = 'v3-explicit-unknown-stage-retry-v1'
NATIVE_SMOKE = 'native-production-smoke'
COMPACT_REVIEW_WIRE = 'compact-review-wire-v1'
_HEX = re.compile(r'[a-f0-9]{64}')
_LITERAL_GROUP = re.compile(
    r'practical:simple:lookup:v12:([a-f0-9]{64}):base=([a-f0-9]{64})'
    r':context=([a-f0-9]{64}):round=([0-3]):output=(8192|16384|32768)'
)
_PLAN_KEYS = {'schema', 'tenant_id', 'job_id', 'stage', 'group_id', 'source_sha256',
              'route_fingerprint', 'request_sha256'}


class UnknownStageRetryRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    stage_sha256: str
    recovery_id: UUID
    acknowledge_unknown_outcome: StrictBool

    @field_validator('stage_sha256')
    @classmethod
    def stage_valid(cls, value: str) -> str:
        if not _HEX.fullmatch(value):
            raise ValueError('explicit_stage_retry_invalid')
        return value

    @field_validator('acknowledge_unknown_outcome')
    @classmethod
    def acknowledged(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError('explicit_stage_retry_acknowledgement_required')
        return value


class ResumeGenerationRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    retry_unfinished: UnknownStageRetryRequest | None = None
    finalize_saved_only: StrictBool = False


async def may_finalize_saved(db: Any, job: Any, actor_id: Any, settings: Any) -> bool:
    """The synthetic native job must have repaired its original held stage."""
    try:
        if (not uses_production_smoke_route(settings, job.tenant_id) or not isinstance(actor_id, UUID)
                or job.user_id != actor_id or job.status != 'failed' or job.course_id is not None
                or job.progress < 90 or job.errors != ['generation_failed']):
            return False
        from app.modules.ai.v3.pending_stage_transactions import has_pending

        ledger = checked_ledger(job.params)
        if ledger is None or has_pending(job.result):
            return False
        entry = next(iter(ledger['entries'].values()))
        plan = entry['original_plan']
        if entry.get('profile') != NATIVE_SMOKE or entry['actor_id'] != str(actor_id) or plan['job_id'] != str(job.id):
            return False
        repaired = retry_plan(plan, ledger)
        digest = _digest(repaired)
        journal = PendingStageJournal(str(job.tenant_id), actor_id, str(job.id), None)
        response = await journal.read_owned_value_in_session(db, 'v3-stage-result:' + digest, repaired)
        return bool(isinstance(response, dict) and response.get('identity') == digest
                    and isinstance(response.get('response'), dict)
                    and response.get('response_sha256') == _digest(response['response']))
    except Exception:
        return False


def _plan_valid(plan: Any) -> bool:
    if (not isinstance(plan, dict) or set(plan) != _PLAN_KEYS
            or plan.get('schema') != 'v3-stage-checkpoint-v1'
            or any(not isinstance(plan.get(k), str) or not _HEX.fullmatch(plan[k])
                   for k in ('source_sha256', 'route_fingerprint', 'request_sha256'))):
        return False
    match = re.fullmatch(
        r'practical:simple:(plan|author-unit|review-unit|review-content|editor-joint|repair-address):v9:'
        r'[a-f0-9]{64}(?::plan=[a-f0-9]{64})?(?::unit=[a-f0-9]{64})?'
        r'(?::proposal=[a-f0-9]{64})?:output=(8192|16384|32768)', plan.get('group_id', ''))
    expected = {'plan': 'review', 'author-unit': 'lesson', 'review-unit': 'review',
                'review-content': 'review', 'editor-joint': 'repair', 'repair-address': 'repair'}
    if match and plan.get('stage') == expected[match[1]]:
        return True
    # These extra plans are inventory members, never arbitrary retry frontiers.
    group = plan.get('group_id', '')
    if re.fullmatch(r'practical:simple:plan:v11:[a-f0-9]{64}:output=(8192|16384|32768)', group):
        return plan.get('stage') == 'review'
    if re.fullmatch(r'practical:simple:plan-accounting:v11:[a-f0-9]{64}:unit=[a-f0-9]{64}:output=(8192|16384|32768)', group):
        return plan.get('stage') == 'repair'
    return _metadata_frontier(plan) or _literal_stage(plan)


def _metadata_frontier(plan: Any) -> bool:
    from app.modules.ai.v3.retained_author_replay import is_simple_evidence_stage
    return bool(isinstance(plan, dict) and is_simple_evidence_stage(plan))


def _literal_stage(plan: dict[str, Any]) -> bool:
    group = plan.get('group_id')
    return (isinstance(group, str) and group.startswith('practical:simple:lookup:v12:')
            and group.endswith((':output=8192', ':output=16384', ':output=32768'))
            and is_practical_author_stage(plan.get('stage'), group))


def _retry_frontier(plan: Any) -> bool:
    return bool(_plan_valid(plan) and (':v9:' in plan['group_id'] or _metadata_frontier(plan)
                or (_literal_stage(plan) and plan['stage'] in {'review', 'repair'})))


def _literal_rejection(result: dict[str, Any], plan: dict[str, Any], actor_id: UUID, digest: str,
                       *, status: int = 503, code: str = 'unavailable') -> bool:
    receipt = result.get(REJECTION_KEY, {})
    entries = receipt.get('entries', {}) if isinstance(receipt, dict) else {}
    rejection = entries.get(digest) if isinstance(entries, dict) else None
    if not isinstance(rejection, dict):
        return False
    return (receipt.get('policy') == 'v3-response-rejection-receipt-v1'
            and rejection.get('policy') == 'managed-http-rejection-v1'
            and rejection.get('stage') == digest
            and rejection.get('status') == status and rejection.get('code') == code
            and rejection.get('user_id') == str(actor_id)
            and all(rejection.get(key) == plan[key] for key in ('tenant_id', 'job_id', 'route_fingerprint')))


async def _bounded_joint_frontier(db: Any, job: Any, journal: Any, plan: dict[str, Any]) -> bool:
    """Identify the retired whole-course call from its own saved predecessor."""
    from app.modules.ai.v3.simple_joint_editor_batches import JOINT_LESSON_LIMIT

    pending = _LITERAL_GROUP.fullmatch(plan['group_id'])
    if pending is None or pending[4] != '0':
        return False
    rows = (await db.scalars(select(AIGenerationRun).where(
        AIGenerationRun.tenant_id == job.tenant_id, AIGenerationRun.source_job_id == str(job.id)))).all()
    for row in rows:
        prior = dict(row.plan_payload)
        if prior.get('stage') != 'review' or not _literal_stage(prior) or any(
                prior.get(key) != plan[key] for key in ('tenant_id', 'job_id', 'source_sha256', 'route_fingerprint')):
            continue
        key = 'v3-stage-result:' + _digest(prior)
        if row.generation_key != journal._owned_key(key):
            continue
        saved = await journal.read_owned_value_in_session(db, key, prior)
        response = (saved or {}).get('response') or {}
        base = response.get('base_group', '')
        if not re.fullmatch(r'practical:simple:review-content:v9:[a-f0-9]{64}:unit=[a-f0-9]{64}', base):
            continue
        if _digest(base.replace(':review-content:', ':editor-joint:')) != pending[2]:
            continue
        results = response.get('results', [])
        if len(results) == 1 and len(results[0].get('narrative_sources', {})) > JOINT_LESSON_LIMIT:
            return True
    return False


def checked_ledger(params: Any) -> dict[str, Any] | None:
    if isinstance(params, dict) and KEY not in params:
        return None
    ledger = params.get(KEY) if isinstance(params, dict) else None
    if (not isinstance(ledger, dict) or set(ledger) != {'policy', 'entries'}
            or ledger['policy'] != POLICY or not isinstance(ledger['entries'], dict) or len(ledger['entries']) != 1):
        raise ValueError('explicit_stage_retry_ledger_invalid')
    for digest, entry in ledger['entries'].items():
        if (not isinstance(digest, str) or not _HEX.fullmatch(digest) or not isinstance(entry, dict)
                or entry.get('original_stage_sha256') != digest or not _retry_frontier(entry.get('original_plan'))
                or _digest(entry['original_plan']) != digest or entry.get('prior_outcome') != 'UNKNOWN'
                or entry.get('prior_usage') != 'UNKNOWN' or entry.get('prior_cost') != 'UNKNOWN'
                or not isinstance(entry.get('pending_sha256'), str) or not _HEX.fullmatch(entry['pending_sha256'])):
            raise ValueError('explicit_stage_retry_ledger_invalid')
        if 'replacement' in entry:
            marker = entry['replacement']
            required_stage = ({BOUNDED_JOINT_EDITOR: 'repair', COMPACT_REVIEW_WIRE: 'review'}.get(marker)
                              if isinstance(marker, str) else None)
            if required_stage is None or entry['original_plan']['stage'] != required_stage or not _literal_stage(
                    entry['original_plan']):
                raise ValueError('explicit_stage_retry_ledger_invalid')
        native = entry.get('profile') == NATIVE_SMOKE
        if 'profile' in entry and (not native or 'replacement' in entry
                or entry['original_plan']['tenant_id'] != str(PRODUCTION_SMOKE_TENANT)
                or entry['original_plan']['stage'] != 'repair' or not _literal_stage(entry['original_plan'])):
            raise ValueError('explicit_stage_retry_ledger_invalid')
        evidence_key = 'checkpoint_sha256' if native else 'direct_metadata_sha256'
        for key in ('recovery_id', 'actor_id'):
            if str(UUID(entry[key])) != entry[key]:
                raise ValueError('explicit_stage_retry_ledger_invalid')
        inventory = entry.get('completed_stages')
        if not isinstance(inventory, dict):
            raise ValueError('explicit_stage_retry_inventory_invalid')
        groups = set()
        for sid, row in inventory.items():
            if (not isinstance(row, dict) or set(row) != {'plan', 'response_sha256', evidence_key}
                    or not _plan_valid(row['plan']) or _digest(row['plan']) != sid or sid == digest
                    or any(row['plan'][k] != entry['original_plan'][k]
                           for k in ('tenant_id', 'job_id', 'source_sha256', 'route_fingerprint'))
                    or row['plan']['group_id'] in groups
                    or any(not isinstance(row[k], str) or not _HEX.fullmatch(row[k])
                           for k in ('response_sha256', evidence_key))):
                raise ValueError('explicit_stage_retry_inventory_invalid')
            groups.add(row['plan']['group_id'])
    return copy.deepcopy(ledger)


def retry_plan(original_plan: dict[str, Any], ledger: dict[str, Any] | None) -> dict[str, Any]:
    if ledger is None:
        return original_plan
    checked = checked_ledger({KEY: ledger})
    assert checked is not None
    digest = _digest(original_plan)
    entry = checked['entries'].get(digest)
    if entry is None:
        return original_plan
    if entry['original_plan'] != original_plan:
        raise ValueError('explicit_stage_retry_plan_changed')
    return {**original_plan, 'explicit_recovery': {'policy': POLICY,
        'original_stage_sha256': digest, 'recovery_id': entry['recovery_id']}}


async def retry_candidate(db: Any, job: Any, actor_id: Any, settings: Any) -> dict[str, Any] | None:
    """Read-only proof; admission calls again while holding tenant and job locks."""
    try:
        native = uses_production_smoke_route(settings, job.tenant_id)
        managed = (str(job.tenant_id) == str(QA_TENANT)
                   and getattr(settings, 'DEPLOYMENT_ENVIRONMENT', None) == 'render-development'
                   and getattr(settings, 'AI_MANAGED_LUNA_QA_DEV_ENABLED', False) is True
                   and getattr(settings, 'AI_DIRECT_LUNA_QA_DEV_ENABLED', False) is False
                   and getattr(settings, 'AI_QA_LUNA_DEV_ENABLED', False) is True)
        if (not (native or managed) or not isinstance(actor_id, UUID) or job.user_id != actor_id
                or job.status != 'interrupted' or job.course_id is not None):
            return None
        params = job.params if isinstance(job.params, dict) else {}
        analysis = params.get('source_analysis')
        if (not isinstance(analysis, dict) or analysis.get('generation_engine') != 'evidence_v3'
                or analysis.get('v3_review_policy') not in {SIMPLE_COURSE_REVIEW_V9_POLICY, SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}
                or analysis.get(QA_KEY) != (None if native else MANAGED_POLICY)
                or 'source_reference_review_required' in (job.errors or [])):
            return None
        if native:
            from app.modules.ai.v3.revision_policy import POLICY as REVISION_POLICY
            from app.modules.ai.v3.revision_policy import read_policy

            if (analysis['v3_review_policy'] != SIMPLE_COURSE_REVIEW_V12_POLICY
                    or read_policy(analysis) != REVISION_POLICY
                    or job.errors != ['generation_stage_outcome_unknown']):
                return None
        entries = checked_entries(job.result)
        if (len(entries) != 1 or any(k in job.result for k in
                ('source_first_commit_intent', 'source_first_partitioned_commit_intent'))):
            return None
        digest, entry = next(iter(entries.items()))
        if entry['claim_key'] != 'v3-stage-claim:' + digest or entry['result_key'] != 'v3-stage-result:' + digest:
            return None
        ledger = checked_ledger(params)
        if ledger is not None:
            return None
        journal = PendingStageJournal(str(job.tenant_id), actor_id, str(job.id), None)
        saved = await journal.repository.load_plan(db, tenant_id=journal.tenant_id,
                                                  generation_key=journal._owned_key(entry['claim_key']))
        plan = dict(saved.plan_payload)
        if native:
            from app.modules.ai.v3.managed_rejection_quarantine import KEY as QUARANTINE_KEY
            from app.modules.ai.v3.native_profile_binding import KEY as NATIVE_KEY
            from app.modules.ai.v3.native_profile_binding import POLICY_ID as NATIVE_POLICY

            if (plan.get('stage') != 'repair' or not _literal_stage(plan)
                    or any(key in job.result for key in (QUARANTINE_KEY, REJECTION_KEY))):
                return None
            route_binding = job.result.get(NATIVE_KEY)
            route_policy = NATIVE_POLICY
        else:
            route_binding = job.result.get('v3_owned_route_binding')
            route_policy = 'v3-owned-route-binding-v1'
        if (not _retry_frontier(plan)
                or analysis['v3_review_policy'] == SIMPLE_COURSE_REVIEW_V9_POLICY and ':v9:' not in plan['group_id']
                or analysis['v3_review_policy'] == SIMPLE_COURSE_REVIEW_V11_POLICY and not _metadata_frontier(plan)
                or analysis['v3_review_policy'] == SIMPLE_COURSE_REVIEW_V12_POLICY and not _literal_stage(plan)
                or _digest(plan) != digest or plan['job_id'] != str(job.id)
                or plan['tenant_id'] != str(job.tenant_id)
                or route_binding != {'policy': route_policy, 'fingerprint': plan['route_fingerprint']}):
            return None
        replacement = None
        if not native and analysis['v3_review_policy'] == SIMPLE_COURSE_REVIEW_V12_POLICY:
            if plan['stage'] == 'review':
                access = analysis.get(SOURCE_ACCESS_KEY)
                if (not isinstance(access, dict) or not _LITERAL_GROUP.fullmatch(plan['group_id'])
                        or not _literal_rejection(job.result, plan, actor_id, digest,
                                                  status=400, code='invalid_input')):
                    return None
                replacement = COMPACT_REVIEW_WIRE
            elif not _literal_rejection(job.result, plan, actor_id, digest):
                if not _literal_rejection(job.result, plan, actor_id, digest, code='timeout'):
                    return None
                if not await _bounded_joint_frontier(db, job, journal, plan):
                    return None
                replacement = BOUNDED_JOINT_EDITOR
        other = await journal.repository.load_plan(db, tenant_id=journal.tenant_id,
                                                   generation_key=journal._owned_key(entry['result_key']))
        if (dict(other.plan_payload) != plan or other.source_job_id != saved.source_job_id
                or other.plan_revision != saved.plan_revision or other.lessons != saved.lessons
                or saved.source_job_id != str(job.id)):
            return None
        if await journal.read_owned_value_in_session(db, entry['claim_key'], plan) != {
                'identity': digest, 'claim_token': entry['token']}:
            return None
        if await journal.read_owned_value_in_session(db, entry['result_key'], plan) is not None:
            return None
        result = {'stage': digest, 'original_plan': plan, 'pending_sha256': _digest(job.result[PENDING_KEY])}
        if replacement is not None:
            result['replacement'] = replacement
        if native:
            result['profile'] = NATIVE_SMOKE
        return result
    except Exception:
        return None


async def authorize_retry(db: Any, job: Any, actor_id: Any, settings: Any,
                          request: UnknownStageRetryRequest) -> dict[str, Any]:
    candidate = await retry_candidate(db, job, actor_id, settings)
    if (type(request) is not UnknownStageRetryRequest or request.acknowledge_unknown_outcome is not True
            or candidate is None or request.stage_sha256 != candidate['stage']):
        raise ValueError('explicit_stage_retry_unverified')
    from app.modules.source_editorial_review.service import SOURCE_PINS, resolve_pins
    analysis = job.params['source_analysis']
    selected = job.params.get('documents')
    if (not isinstance(selected, list) or not selected or len(selected) != len(set(selected))
            or SOURCE_PINS not in analysis):
        raise ValueError('explicit_stage_retry_source_unverified')
    try:
        await resolve_pins(db, UUID(str(job.tenant_id)), tuple(selected), analysis[SOURCE_PINS])
    except Exception:
        raise ValueError('explicit_stage_retry_source_unverified') from None
    native = candidate.get('profile') == NATIVE_SMOKE
    completed = await completed_inventory(db, job, actor_id, native=True) if native else await completed_inventory(
        db, job, actor_id)
    if native and not any(row['plan']['stage'] == 'lesson' for row in completed.values()):
        raise ValueError('explicit_stage_retry_inventory_invalid')
    ledger = checked_ledger(job.params) or {'policy': POLICY, 'entries': {}}
    if any(e['recovery_id'] == str(request.recovery_id) for e in ledger['entries'].values()):
        raise ValueError('explicit_stage_retry_already_used')
    entry = {**candidate, 'original_stage_sha256': candidate['stage'], 'recovery_id': str(request.recovery_id),
             'actor_id': str(actor_id), 'authorized_at': datetime.now(UTC).isoformat(),
             'prior_outcome': 'UNKNOWN', 'prior_usage': 'UNKNOWN', 'prior_cost': 'UNKNOWN',
             'previous_status': job.status, 'previous_errors': copy.deepcopy(job.errors),
             'previous_delivery_id': job.result.get('delivery_task_id'), 'completed_stages': completed}
    entry.pop('stage')
    ledger['entries'][candidate['stage']] = entry
    params = {**job.params, KEY: ledger}
    checked_ledger(params)
    result = dict(job.result)
    del result[PENDING_KEY]
    # The immutable original checkpoint claim/result records are deliberately untouched.
    job.params, job.result = params, result
    return copy.deepcopy(entry)


async def completed_inventory(db: Any, job: Any, actor_id: UUID, *, native: bool = False) -> dict[str, Any]:
    journal = PendingStageJournal(str(job.tenant_id), actor_id, str(job.id), None)
    rows = (await db.scalars(select(AIGenerationRun).where(
        AIGenerationRun.tenant_id == job.tenant_id, AIGenerationRun.source_job_id == str(job.id)))).all()
    result = {}
    for saved in rows:
        plan = dict(saved.plan_payload)
        if plan.get('schema') != 'v3-stage-checkpoint-v1':
            continue
        digest = _digest(plan)
        key = 'v3-stage-result:' + digest
        if saved.generation_key != journal._owned_key(key):
            continue
        if not _plan_valid(plan):
            analysis = (job.params or {}).get('source_analysis', {})
            if analysis.get('v3_review_policy') in {SIMPLE_COURSE_REVIEW_V11_POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY}:
                raise ValueError('explicit_stage_retry_inventory_invalid')
            continue
        value = await journal.read_owned_value_in_session(db, key, plan)
        if value is None:
            continue
        if (not isinstance(value, dict) or value.get('identity') != digest
                or not isinstance(value.get('response'), dict)
                or value.get('response_sha256') != _digest(value['response'])):
            raise ValueError('explicit_stage_retry_inventory_invalid')
        _validate_direct_metadata(value)
        if native:
            if 'direct_metadata_sha256' in value or 'direct_metadata' in value:
                raise ValueError('explicit_stage_retry_inventory_invalid')
            evidence = {'checkpoint_sha256': _digest(value)}
        elif 'direct_metadata_sha256' not in value:
            raise ValueError('explicit_stage_retry_inventory_invalid')
        else:
            evidence = {'direct_metadata_sha256': value['direct_metadata_sha256']}
        result[digest] = {'plan': plan, 'response_sha256': value['response_sha256'],
                          **evidence}
    return result


async def guard_recovery_stage(journal: Any, original: dict[str, Any],
                               retired_wire_plan: dict[str, Any] | None = None) -> None:
    """Every saved prefix is exact cache replay before the single retry frontier."""
    ledger = journal.explicit_stage_retries
    if ledger is None:
        return
    checked = checked_ledger({KEY: ledger})
    assert checked is not None
    entry = next(iter(checked['entries'].values()))
    inventory = entry['completed_stages']
    if (original['group_id'].startswith(('practical:simple:plan:v9:', 'practical:simple:plan:v11:'))
            or (_literal_stage(original) and not hasattr(journal, 'explicit_retry_seen'))):
        journal.explicit_retry_seen = set()
        journal.explicit_retry_reached = False
    seen = getattr(journal, 'explicit_retry_seen', None)
    if not isinstance(seen, set):
        raise ValueError('explicit_stage_retry_prefix_unverified')
    digest = _digest(original)
    if digest in inventory:
        row = inventory[digest]
        value = await journal.read_owned_value('v3-stage-result:' + digest, original)
        if (row['plan'] != original or not isinstance(value, dict) or value.get('identity') != digest
                or value.get('response_sha256') != row['response_sha256']
                or _digest(value.get('response')) != row['response_sha256']):
            raise ValueError('explicit_stage_retry_cached_result_changed')
        if (entry.get('profile') == NATIVE_SMOKE and _digest(value) != row['checkpoint_sha256']
                or entry.get('profile') != NATIVE_SMOKE
                and value.get('direct_metadata_sha256') != row['direct_metadata_sha256']):
            raise ValueError('explicit_stage_retry_cached_result_changed')
        _validate_direct_metadata(value)
        seen.add(digest)
        return
    if digest == entry['original_stage_sha256']:
        if entry.get('replacement') in (BOUNDED_JOINT_EDITOR, COMPACT_REVIEW_WIRE):
            raise ValueError('explicit_stage_retry_retired_joint_request' if entry['replacement'] == BOUNDED_JOINT_EDITOR
                             else 'explicit_stage_retry_retired_review_request')
        if seen != set(inventory):
            raise ValueError('explicit_stage_retry_prefix_incomplete')
        journal.explicit_retry_reached = True
        return
    if entry.get('replacement') == BOUNDED_JOINT_EDITOR and not journal.explicit_retry_reached:
        retired = entry['original_plan']
        old = _LITERAL_GROUP.fullmatch(retired['group_id'])
        new = _LITERAL_GROUP.fullmatch(original['group_id'])
        if (old and new and original['stage'] == 'repair' and new[4] == '0'
                and old.group(1, 2, 5) == new.group(1, 2, 5)
                and old[3] != new[3]
                and all(retired[key] == original[key] for key in
                        ('tenant_id', 'job_id', 'source_sha256', 'route_fingerprint'))):
            if seen != set(inventory):
                raise ValueError('explicit_stage_retry_prefix_incomplete')
            journal.explicit_retry_reached = True
            return
    if entry.get('replacement') == COMPACT_REVIEW_WIRE and not journal.explicit_retry_reached:
        if (retired_wire_plan is not None and retired_wire_plan == entry['original_plan']
                and original == {**retired_wire_plan, 'request_sha256': original['request_sha256']}
                and seen == set(inventory)):
            journal.explicit_retry_reached = True
            return
    if (any(row['plan']['group_id'] == original['group_id'] for row in inventory.values())
            or entry['original_plan']['group_id'] == original['group_id']
            or not getattr(journal, 'explicit_retry_reached', False)):
        raise ValueError('explicit_stage_retry_request_changed')
