"""Owned V3 stage claims, completion and commit readback."""
from __future__ import annotations

import logging
import re
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, case, cast, false, func, literal, select, true
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql.functions import FunctionElement

from app.models.ai_job import AIJob
from app.modules.ai.generation_checkpoint import AIGenerationCheckpointError, PlannedLesson
from app.modules.ai.v3.extraction_checkpoint import ExtractionOutcomeUnknownError
from app.modules.ai.v3.stage_checkpoint import _digest

KEY = "v3_pending_stages"
POLICY = "v3-pending-stages-v1"
REPAIR_SLOTS_KEY = "v3_diversity_repair_attempts"
REPAIR_SLOTS_POLICY = "v3-diversity-repair-slot-v1"
SLICE_PROGRESS_KEY = "generation_slice_progress"
REPLAY_AUDIT_KEY = "v3_retained_author_replay_audit"
REPLAY_AUDIT_HISTORY_KEY = "v3_retained_author_replay_audit_history"
_SAFE_FINALIZE_CODES = frozenset({
    "v3_pending_marker_mismatch", "v3_pending_claim_mismatch",
    "v3_pending_result_unverified", "v3_pending_replay_audit_invalid",
    "v3_pending_replay_audit_conflict",
})


def _valid_replay_audit(value: Any, *, stage: str | None = None) -> bool:
    if not isinstance(value, dict):
        return False
    common = {"policy", "stage_sha256", "body_sha256"}
    native = "provider" in value
    request_key = "request_sha256" if native else "wire_request_sha256"
    provider_key = "provider" if native else "model"
    providers = {"deepseek"} if native else {"gpt-5.6-luna", "gpt-6-luna"}
    return (set(value) == common | {request_key, provider_key}
            and value.get("policy") == "v3-retained-author-replay-v1"
            and (stage is None or value.get("stage_sha256") == stage)
            and all(isinstance(value.get(key), str) and re.fullmatch(r"[a-f0-9]{64}", value[key]) is not None
                    for key in ("stage_sha256", "body_sha256", request_key))
            and isinstance(value.get(provider_key), str) and value[provider_key] in providers)


def verify_repair_slot(job: Any, plan: dict[str, Any], *, required: bool = False) -> bool:
    """Validate slot under owned job lock; absence is allowed only before claim."""
    slot = plan.get("repair_attempt_slot")
    if slot is None:
        return False
    from app.modules.ai.qa_luna_dev_route import QA_TENANT
    from app.modules.ai.v3.qa_luna_pending_policy import KEY as QA_KEY
    from app.modules.ai.v3.qa_luna_pending_policy import OWNED_POLICIES

    params = job.params if isinstance(job.params, dict) else {}
    analysis = params.get("source_analysis")
    if (not isinstance(slot, str) or not re.fullmatch(r"[0-9a-f]{64}", slot)
            or plan.get("stage") != "repair" or str(plan.get("tenant_id")) != str(QA_TENANT)
            or not isinstance(analysis, dict) or analysis.get(QA_KEY) not in OWNED_POLICIES):
        raise ExtractionOutcomeUnknownError("v3_repair_slot_scope_unverified")
    result = job.result if isinstance(job.result, dict) else {}
    value = result.get(REPAIR_SLOTS_KEY)
    if value is None and REPAIR_SLOTS_KEY not in result and not required:
        return False
    if (not isinstance(value, dict) or set(value) != {"policy", "entries"}
            or value["policy"] != REPAIR_SLOTS_POLICY or not isinstance(value["entries"], dict)
            or not value["entries"]
            or any(not isinstance(k, str) or not re.fullmatch(r"[0-9a-f]{64}", k)
                   or not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v)
                   for k, v in value["entries"].items())):
        raise ExtractionOutcomeUnknownError("v3_repair_slot_invalid")
    existing = value["entries"].get(slot)
    if existing is None and not required:
        return False
    if existing != _digest(plan):
        raise ExtractionOutcomeUnknownError("v3_repair_slot_already_used")
    return True


def install_repair_slot(job: Any, plan: dict[str, Any]) -> None:
    slot = plan.get("repair_attempt_slot")
    if slot is None:
        return
    verify_repair_slot(job, plan)
    result = dict(job.result or {})
    value = result.get(REPAIR_SLOTS_KEY, {"policy": REPAIR_SLOTS_POLICY, "entries": {}})
    entries = dict(value["entries"])
    if slot in entries:
        raise ExtractionOutcomeUnknownError("v3_repair_slot_already_used")
    entries[slot] = _digest(plan)
    result[REPAIR_SLOTS_KEY] = {"policy": REPAIR_SLOTS_POLICY, "entries": entries}
    job.result = result


def has_pending(result: Any) -> bool:
    return result is not None and (not isinstance(result, dict) or KEY in result)


class _PendingKeyExists(FunctionElement[bool]):
    type = Boolean()
    inherit_cache = True


@compiles(_PendingKeyExists, "postgresql")
def _compile_pending_postgresql(element: Any, compiler: Any, **kwargs: Any) -> str:
    column = list(element.clauses)[0]
    json_value = cast(column, JSONB)
    expression = case(
        (column.is_(None), false()),
        (func.jsonb_typeof(json_value) == "null", false()),
        (func.jsonb_typeof(json_value) != "object", true()),
        else_=func.coalesce(json_value.has_key(KEY), false()),
    )
    return str(compiler.process(expression, **kwargs))


@compiles(_PendingKeyExists, "sqlite")
def _compile_pending_sqlite(element: Any, compiler: Any, **kwargs: Any) -> str:
    column = list(element.clauses)[0]
    expression = case(
        (column.is_(None), false()),
        (func.json_valid(column) == 0, true()),
        (func.json_type(column) == "null", false()),
        (func.json_type(column) != "object", true()),
        else_=func.json_type(column, literal("$.v3_pending_stages")).is_not(None),
    )
    return str(compiler.process(expression, **kwargs))


def pending_sql_predicate() -> Any:
    """Hold non-object values or present key; top-level null/SQL NULL are absent."""
    return _PendingKeyExists(AIJob.result)


def checked_entries(result: Any) -> dict[str, dict[str, str]]:
    if not isinstance(result, dict):
        raise ValueError("v3_pending_result_invalid")
    if KEY not in result:
        return {}
    value = result[KEY]
    if not isinstance(value, dict) or set(value) != {"policy", "entries"} or value["policy"] != POLICY:
        raise ValueError("v3_pending_invalid")
    entries = value["entries"]
    if not isinstance(entries, dict) or not entries:
        raise ValueError("v3_pending_invalid")
    for digest, entry in entries.items():
        if (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or not isinstance(entry, dict) or set(entry) != {"claim_key", "result_key", "token"}
                or any(not isinstance(item, str) or not item for item in entry.values())
                or not re.fullmatch(r"[0-9a-f]{32}", entry["token"])):
            raise ValueError("v3_pending_invalid")
    return {key: dict(value) for key, value in entries.items()}


def _owner(plan: dict[str, Any], journal: Any) -> None:
    identity = plan.get("identity")
    owner = identity if isinstance(identity, dict) else plan
    if owner.get("tenant_id") != journal.tenant_id or owner.get("job_id") != journal.job_id:
        raise ValueError("v3_pending_owner_invalid")


async def _locked_job(session: Any, journal: Any, user_id: Any) -> Any:
    await journal._lock_delivery(session)
    job = await session.scalar(select(AIJob).where(AIJob.id == journal.job_id,
        AIJob.tenant_id == journal.tenant_id).with_for_update().execution_options(populate_existing=True))
    if job is None or job.user_id != user_id or job.status != "running":
        raise ValueError("v3_pending_owner_invalid")
    if job.result is not None and not isinstance(job.result, dict):
        raise ExtractionOutcomeUnknownError("v3_pending_result_invalid")
    result = job.result if isinstance(job.result, dict) else {}
    if any(key in result for key in ("source_first_commit_intent", "source_first_partitioned_commit_intent")):
        raise ExtractionOutcomeUnknownError("v3_pending_source_first_intent")
    params = job.params if isinstance(job.params, dict) else {}
    analysis = params.get("source_analysis")
    if not isinstance(analysis, dict) or analysis.get("generation_engine") not in {"evidence_v3", "v3_cogen"}:
        raise ExtractionOutcomeUnknownError("v3_pending_engine_invalid")
    return job


async def verify_source_safely(verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]],
                               session: Any, job: Any, plan: dict[str, Any]) -> None:
    """Fail held without exposing callback errors, including cancellation."""
    valid = False
    try:
        valid = await verify_source(session, job, plan) is True
    except BaseException:
        pass
    if not valid:
        raise ExtractionOutcomeUnknownError("v3_pending_source_unverified")


async def claim_with_pending(*, journal: Any, user_id: Any, plan: dict[str, Any], result_key: str,
                             claim_key: str, marker: dict[str, str],
                             validate: Callable[[dict[str, Any]], dict[str, Any]],
                             verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]] | None = None) -> dict[str, Any] | None:
    from app.modules.ai.lesson_cycle import POLICY_VERSION
    from app.modules.ai.source_assessment_plan import PLAN_POLICY

    _owner(plan, journal)
    digest = _digest(plan)
    token = marker.get("claim_token")
    if marker.get("identity") != digest or not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{32}", token):
        raise ValueError("v3_pending_claim_invalid")
    uncertain = False
    try:
        async with journal.sessions() as session:
            job = await _locked_job(session, journal, user_id)
            uncertain = has_pending(job.result)
            entries = checked_entries(job.result if isinstance(job.result, dict) else {})
            if entries:
                raise ExtractionOutcomeUnknownError("v3_pending_existing")
            if verify_source is not None:
                await verify_source_safely(verify_source, session, job, plan)
            verify_repair_slot(job, plan)
            repo = journal.repository
            async def exists(key: str) -> bool:
                try:
                    await repo.load_plan(session, tenant_id=journal.tenant_id, generation_key=journal._owned_key(key))
                    return True
                except AIGenerationCheckpointError as exc:
                    if str(exc) != "generation_plan_not_found":
                        raise
                    return False
            result_exists, claim_exists = await exists(result_key), await exists(claim_key)
            uncertain = uncertain or result_exists or claim_exists or digest in entries
            if digest in entries:
                raise ExtractionOutcomeUnknownError("v3_pending_existing")
            if result_exists:
                verify_repair_slot(job, plan, required=True)
                saved = await journal.read_owned_value_in_session(session, result_key, plan)
                if saved is not None:
                    restored = validate(saved)
                    await session.commit()
                    return restored
            if claim_exists:
                raise ExtractionOutcomeUnknownError("v3_pending_legacy_claim")
            native_seconds = getattr(journal, "native_generation_seconds", None)
            if native_seconds is not None:
                import math

                from app.modules.ai.v3.cooperative_budget import PreclaimYieldError, active_budget

                if (isinstance(native_seconds, bool) or not isinstance(native_seconds, int | float)
                        or not math.isfinite(native_seconds) or not 0 < native_seconds <= 3600):
                    raise PreclaimYieldError("generation_deadline_unverified")
                budget = active_budget.get()
                if budget is not None:
                    budget.before_claim(generation_seconds=native_seconds, checkpoint=digest)
            install_repair_slot(job, plan)
            for key in (result_key, claim_key):
                await repo.create_plan(session, tenant_id=journal.tenant_id, generation_key=journal._owned_key(key),
                    plan_revision=f"{PLAN_POLICY}/{POLICY_VERSION}", source_job_id=journal.job_id, plan_payload=plan,
                    lessons=(PlannedLesson("cycle", "lesson", 0, 0),))
            fields = dict(tenant_id=journal.tenant_id, generation_key=journal._owned_key(claim_key),
                          module_key="cycle", lesson_key="lesson")
            await repo.checkpoint_content(session, **fields, content_payload={"owned": True})
            await repo.checkpoint_review(session, **fields, review_payload={"policy": PLAN_POLICY})
            await repo.checkpoint_assessment(session, **fields, assessment_payload=marker)
            entries[digest] = {"claim_key": claim_key, "result_key": result_key, "token": token}
            job.result = {**(job.result if isinstance(job.result, dict) else {}), KEY: {"policy": POLICY, "entries": entries}}
            uncertain = True
            await session.commit()
            return None
    except ExtractionOutcomeUnknownError:
        raise
    except BaseException as exc:
        if uncertain:
            raise ExtractionOutcomeUnknownError("v3_pending_claim_unknown") from exc
        raise


async def read_back_lost_commit(
    *,
    journal: Any,
    user_id: Any,
    plan: dict[str, Any],
    result_key: str,
    claim_key: str,
    marker: dict[str, str],
    value: dict[str, Any],
    validate: Callable[[dict[str, Any]], dict[str, Any]],
    verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]] | None = None,
) -> dict[str, Any]:
    """One fresh transaction, no writes, no provider retry or new claim."""
    _owner(plan, journal)
    async with journal.sessions() as session:
        job = await _locked_job(session, journal, user_id)
        if has_pending(job.result) or verify_source is None:
            raise ExtractionOutcomeUnknownError("v3_pending_readback_unconfirmed")
        verify_repair_slot(job, plan, required=True)
        await verify_source_safely(verify_source, session, job, plan)
        stored_claim = await journal.read_owned_value_in_session(session, claim_key, plan)
        if stored_claim != marker:
            raise ExtractionOutcomeUnknownError("v3_pending_readback_claim")
        saved = await journal.read_owned_value_in_session(session, result_key, plan)
        if saved is None or _digest(saved) != _digest(value):
            raise ExtractionOutcomeUnknownError("v3_pending_readback_result")
        return validate(saved)


async def finalize_pending(*, journal: Any, user_id: Any, plan: dict[str, Any], result_key: str,
                           claim_key: str, marker: dict[str, str], value: dict[str, Any],
                           validate: Callable[[dict[str, Any]], dict[str, Any]],
                           verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]] | None = None,
                           readback_on_commit_error: bool = False,
                           replay_audit: dict[str, str] | None = None) -> dict[str, Any]:
    from app.modules.ai.delivery_ownership import delivery_id
    from app.modules.ai.source_assessment_plan import PLAN_POLICY

    _owner(plan, journal)
    digest = _digest(plan)
    awaiting_commit = False
    phase = "ownership_check"
    try:
        async with journal.sessions() as session:
            job = await _locked_job(session, journal, user_id)
            entries = checked_entries(job.result if isinstance(job.result, dict) else {})
            expected = {"claim_key": claim_key, "result_key": result_key, "token": marker.get("claim_token")}
            if entries.get(digest) != expected or marker.get("identity") != digest:
                raise ValueError("v3_pending_marker_mismatch")
            if replay_audit is not None:
                from app.modules.ai.v3.managed_rejection_quarantine import KEY as QUARANTINE_KEY
                from app.modules.ai.v3.native_review_recovery import is_native_review_receipt
                from app.modules.ai.v3.retained_author_replay import (
                    AUTHORIZATION_KEY,
                    AUTHORIZATION_POLICY,
                    is_retained_stage_plan,
                )
                reference = job.result.get(QUARANTINE_KEY, {}).get("entries", {}).get(digest, {})
                authorization = (job.params or {}).get(AUTHORIZATION_KEY, {})
                if "provider" in replay_audit:
                    receipt_matches = (is_native_review_receipt(job, plan, reference)
                                       and replay_audit.get("request_sha256") == reference.get("request_sha256")
                                       and replay_audit.get("provider") == reference.get("provider"))
                else:
                    receipt_matches = (is_retained_stage_plan(plan)
                                       and replay_audit.get("wire_request_sha256") == reference.get("wire_request_sha256"))
                if (not _valid_replay_audit(replay_audit, stage=digest)
                        or replay_audit.get("policy") != AUTHORIZATION_POLICY or replay_audit.get("stage_sha256") != digest
                        or replay_audit.get("body_sha256") != reference.get("body_sha256")
                        or not receipt_matches
                        or not isinstance(authorization, dict)
                        or set(authorization) != {"policy", "stage", "body_sha256", "pending_sha256", "delivery_id"}
                        or authorization.get("policy") != AUTHORIZATION_POLICY or authorization.get("stage") != digest
                        or authorization.get("body_sha256") != replay_audit.get("body_sha256")
                        or authorization.get("pending_sha256") != _digest(job.result[KEY])
                        or authorization.get("delivery_id") != delivery_id.get()
                        or reference.get("route_fingerprint") != plan.get("route_fingerprint")):
                    raise ValueError("v3_pending_replay_audit_invalid")
            verify_repair_slot(job, plan, required=True)
            stored_claim = await journal.read_owned_value_in_session(session, claim_key, plan)
            if stored_claim != marker:
                raise ValueError("v3_pending_claim_mismatch")
            if verify_source is not None:
                phase = "source_check"
                await verify_source_safely(verify_source, session, job, plan)
            phase = "result_validation"
            restored = validate(value)
            phase = "persistence_or_commit"
            fields = dict(tenant_id=journal.tenant_id, generation_key=journal._owned_key(result_key),
                          module_key="cycle", lesson_key="lesson")
            await journal.repository.checkpoint_content(session, **fields, content_payload={"owned": True})
            await journal.repository.checkpoint_review(session, **fields, review_payload={"policy": PLAN_POLICY})
            await journal.repository.checkpoint_assessment(session, **fields, assessment_payload=value)
            saved = await journal.read_owned_value_in_session(session, result_key, plan)
            if saved != value or validate(saved) != restored:
                raise ValueError("v3_pending_result_unverified")
            del entries[digest]
            updated = dict(job.result)
            if replay_audit is not None:
                audit_key = REPLAY_AUDIT_KEY
                previous_audit = updated.get(audit_key)
                if previous_audit is None:
                    updated[audit_key] = dict(replay_audit)
                elif previous_audit == replay_audit:
                    pass
                else:
                    if not _valid_replay_audit(previous_audit):
                        raise ValueError("v3_pending_replay_audit_conflict")
                    history = updated.get(REPLAY_AUDIT_HISTORY_KEY)
                    history_entries = history.get("entries") if isinstance(history, dict) else None
                    if history is None:
                        history_entries = {previous_audit["stage_sha256"]: dict(previous_audit)}
                    elif (not isinstance(history, dict) or set(history) != {"policy", "entries"}
                          or history.get("policy") != AUTHORIZATION_POLICY
                          or not isinstance(history_entries, dict)):
                        raise ValueError("v3_pending_replay_audit_conflict")
                    checked_history: dict[str, dict[str, str]] = {}
                    for stage_id, audit in history_entries.items():
                        if (not isinstance(stage_id, str) or not _valid_replay_audit(audit, stage=stage_id)
                                or stage_id in checked_history):
                            raise ValueError("v3_pending_replay_audit_conflict")
                        checked_history[stage_id] = dict(audit)
                    if checked_history.get(previous_audit["stage_sha256"]) != previous_audit:
                        raise ValueError("v3_pending_replay_audit_conflict")
                    existing = checked_history.get(replay_audit["stage_sha256"])
                    if existing is not None and existing != replay_audit:
                        raise ValueError("v3_pending_replay_audit_conflict")
                    checked_history[replay_audit["stage_sha256"]] = dict(replay_audit)
                    updated[REPLAY_AUDIT_HISTORY_KEY] = {
                        "policy": AUTHORIZATION_POLICY, "entries": checked_history,
                    }
            if entries:
                updated[KEY] = {"policy": POLICY, "entries": entries}
            else:
                del updated[KEY]
            from app.modules.ai.v3.cooperative_budget import active_budget

            delivery = delivery_id.get()
            budget = active_budget.get()
            if delivery is not None and budget is not None:
                updated[SLICE_PROGRESS_KEY] = {"delivery_id": delivery, "checkpoint": digest}
            job.result = updated
            awaiting_commit = True
            await session.commit()
            awaiting_commit = False
            if budget is not None:
                budget.record_saved_stage()
            return restored
    except BaseException as exc:
        if (awaiting_commit and readback_on_commit_error and replay_audit is None
                and callable(verify_source) and isinstance(exc, Exception)):
            try:
                confirmed = await read_back_lost_commit(
                    journal=journal, user_id=user_id, plan=plan, result_key=result_key, claim_key=claim_key,
                    marker=marker, value=value, validate=validate, verify_source=verify_source,
                )
            except Exception:
                # The original failure remains authoritative until a matching commit is proven.
                pass
            else:
                if budget is not None:
                    budget.record_saved_stage()
                logging.getLogger(__name__).info("v3_finalize stage=%s outcome=confirmed_by_readback", digest)
                return confirmed
        try:
            try:
                job = str(UUID(journal.job_id))
            except (ValueError, TypeError, AttributeError):
                job = "unknown"
            safe_reason = type(exc).__name__
            if isinstance(exc, ValueError) and str(exc) in _SAFE_FINALIZE_CODES:
                safe_reason = str(exc)
            logging.getLogger(__name__).info("v3_finalize job=%s stage=%s phase=%s outcome=unknown reason=%s",
                                             job, digest, phase, safe_reason)
        except Exception:
            pass
        raise ExtractionOutcomeUnknownError("v3_pending_finalize_unknown") from exc
