"""Recover redundant source bindings in owned native content reviews."""
from __future__ import annotations

import base64
import json
import re
from collections.abc import Awaitable, Callable
from typing import Any

from app.modules.ai.v3.rejected_artifact import ModelArtifactRejectedError
from app.modules.ai.v3.stage_checkpoint import _digest, ordered_response_fields

HASH = r"[a-f0-9]{64}"
GROUP = re.compile(
    rf"practical:simple:lookup:v12:({HASH}):base=({HASH}):context=({HASH}):round=[0-3]:output=[1-9][0-9]*"
)
REVIEW_FIELDS = frozenset({"course_fingerprint", "summary", "findings", "source_notes", "narrative_sources"})


class ObjectPairs(list[tuple[str, Any]]):
    """Keep the object boundary until repeated keys are checked."""


def normalize_retained_review(plan: dict[str, Any], raw: str) -> dict[str, Any]:
    """Derive only the inner echo from the exact server-owned review envelope."""
    group_id = plan.get("group_id")
    group = GROUP.fullmatch(group_id) if plan.get("stage") == "review" and isinstance(group_id, str) else None
    if group is None:
        raise ValueError("native_review_recovery_stage_invalid")
    source, base_sha, context = group.groups()

    def unwrap(value: Any, *, root: bool = False) -> Any:
        if isinstance(value, ObjectPairs):
            fields: dict[str, Any] = {}
            for key, item in value:
                if key in fields:
                    if root and key == "source_fingerprint" and item == fields[key] == source:
                        continue
                    raise ValueError("native_review_recovery_duplicate_key")
                fields[key] = unwrap(item)
            return fields
        if isinstance(value, list):
            return [unwrap(item) for item in value]
        return value

    reply = unwrap(json.loads(raw, object_pairs_hook=ObjectPairs), root=True)
    # Reject NaN, infinity and values that overflow a finite JSON number.
    json.dumps(reply, allow_nan=False)
    if (not isinstance(reply, dict)
            or set(reply) != {"source_fingerprint", "context_fingerprint", "base_group", "lookup_ids", "results"}
            or reply["source_fingerprint"] != source or reply["context_fingerprint"] != context
            or not isinstance(reply["base_group"], str)
            or not re.fullmatch(
                rf"practical:simple:(?:review-unit:v9:{source}:plan={HASH}|review-content:v9:{source}):unit={HASH}",
                reply["base_group"],
            )
            or _digest(reply["base_group"]) != base_sha
            or reply["lookup_ids"] != []
            or not isinstance(reply["results"], list) or len(reply["results"]) != 1
            or not isinstance(reply["results"][0], dict)):
        raise ValueError("native_review_recovery_envelope_invalid")
    result = reply["results"][0]
    if (set(result) - {"source_fingerprint"} != REVIEW_FIELDS
            or result.get("source_fingerprint", source) != source):
        raise ValueError("native_review_recovery_binding_invalid")
    result.setdefault("source_fingerprint", source)
    return reply


def is_native_review_receipt(job: Any, plan: dict[str, Any], receipt: dict[str, Any]) -> bool:
    from app.modules.ai.v3.native_profile_binding import KEY, POLICY_ID
    from app.modules.ai.v3.revision_policy import POLICY, REVIEW_KEY, SIMPLE_COURSE_REVIEW_V12_POLICY, read_policy

    params = job.params if isinstance(job.params, dict) else {}
    analysis = params.get("source_analysis")
    return bool(
        receipt.get("policy") == "v3-provider-artifact-v1"
        and receipt.get("capture_kind") == "model_content_text"
        and receipt.get("complete_http_response") is False
        and receipt.get("provider") == "deepseek"
        and receipt.get("phase") == "provider_contract"
        and plan.get("stage") == "review"
        and isinstance(plan.get("group_id"), str)
        and GROUP.fullmatch(plan["group_id"])
        and isinstance(analysis, dict)
        and read_policy(analysis) == POLICY
        and analysis.get(REVIEW_KEY) == SIMPLE_COURSE_REVIEW_V12_POLICY
        and isinstance(job.result, dict)
        and job.result.get(KEY) == {"policy": POLICY_ID, "fingerprint": plan.get("route_fingerprint")}
        and receipt.get("route_fingerprint") == plan.get("route_fingerprint")
        and receipt.get("request_sha256") == plan.get("request_sha256")
    )


def normalize_completed_review(job: Any, job_id: str, plan: dict[str, Any],
                               rejection: ModelArtifactRejectedError) -> dict[str, Any]:
    """Use only the completed response returned to this worker's active claim."""
    route, request = plan.get("route_fingerprint"), plan.get("request_sha256")
    if rejection.completion_confirmed is not True or not isinstance(route, str) or not isinstance(request, str):
        raise ValueError("native_review_completion_unverified")
    receipt = rejection.checked_receipt(job_id=job_id, route=route, request=request)
    if not is_native_review_receipt(job, plan, {**receipt, "route_fingerprint": route}):
        raise ValueError("native_review_completion_unverified")
    raw = base64.b64decode(receipt["raw_base64"], validate=True).decode()
    return normalize_retained_review(plan, raw)


async def recover_review(
    journal: Any, *, plan: dict[str, Any], result_key: str, claim_key: str,
    validate_value: Callable[[dict[str, Any]], dict[str, Any]],
    validate_response: Callable[[dict[str, Any]], dict[str, Any]],
    verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]],
) -> dict[str, Any]:
    """Reuse ready results while the exact pending native review is being restored."""
    from app.modules.ai.v3.extraction_checkpoint import ExtractionOutcomeUnknownError
    from app.modules.ai.v3.owned_stage_inspection import inspect_owned_stage
    from app.modules.ai.v3.pending_stage_transactions import finalize_pending
    from app.modules.ai.v3.retained_author_replay import AUTHORIZATION_POLICY

    inspection = await inspect_owned_stage(
        journal=journal, user_id=journal.user_id, plan=plan, result_key=result_key, claim_key=claim_key,
        validate=validate_value, verify_source=verify_source,
    )
    candidate = inspection.result
    if inspection.decision == "replay" and candidate is not None:
        return candidate
    if inspection.decision != "replay_completed" or candidate is None:
        raise ExtractionOutcomeUnknownError("v3_native_review_replay_unverified")
    receipt = candidate["receipt"]
    if receipt.get("capture_kind") != "model_content_text":
        raise ExtractionOutcomeUnknownError("v3_native_review_replay_unverified")
    try:
        raw = base64.b64decode(receipt["raw_base64"], validate=True).decode()
        response = validate_response(normalize_retained_review(plan, raw))
        digest = _digest(plan)
        value = {"identity": digest, "response": response, "response_sha256": _digest(response),
                 **ordered_response_fields(response)}
        audit = {
            "policy": AUTHORIZATION_POLICY, "stage_sha256": digest, "body_sha256": receipt["body_sha256"],
            "request_sha256": receipt["request_sha256"], "provider": receipt["provider"],
        }
        restored = await finalize_pending(
            journal=journal, user_id=journal.user_id, plan=plan, result_key=result_key, claim_key=claim_key,
            marker=candidate["marker"], value=value, validate=validate_value, verify_source=verify_source,
            replay_audit=audit,
        )
    except (TypeError, KeyError, ValueError, OverflowError, RecursionError) as exc:
        raise ExtractionOutcomeUnknownError("v3_native_review_replay_unverified") from exc
    journal.native_review_replay = False
    return restored
