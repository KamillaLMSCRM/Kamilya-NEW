"""Recover server-owned fields in native editorial reviews."""
from __future__ import annotations

import base64
import json
import re
from collections.abc import Awaitable, Callable, Mapping
from typing import Any, cast

from app.modules.ai.v3.rejected_artifact import ModelArtifactRejectedError
from app.modules.ai.v3.stage_checkpoint import _digest, ordered_response_fields

HASH = r"[a-f0-9]{64}"
GROUP = re.compile(
    rf"practical:simple:lookup:v12:({HASH}):base=({HASH}):context=({HASH}):round=[0-3]:output=[1-9][0-9]*"
)
REVIEW_FIELDS = frozenset({"course_fingerprint", "summary", "findings", "source_notes", "narrative_sources"})
ENVELOPE_FIELDS = frozenset({"source_fingerprint", "context_fingerprint", "base_group", "lookup_ids", "results"})
JOINT_EDITOR_FIELDS = frozenset({"body_edits", "title_edits", "question_edits", "added_lessons",
                                 "lesson_sources", "source_questions", "finding_dispositions"})
CONTENT_REVIEW_OUTER_FIELDS = frozenset({"summary", "source_notes"})
SEMANTIC_PLAN_FIELDS = frozenset({"source_fingerprint", "slices_fingerprint", "title", "units", "non_teaching"})
type SemanticBlankScope = tuple[str, frozenset[str]]


class ObjectPairs(list[tuple[str, Any]]):
    """Keep the object boundary until repeated keys are checked."""


def _review_group(plan: dict[str, Any]) -> re.Match[str] | None:
    group_id = plan.get("group_id")
    return GROUP.fullmatch(group_id) if plan.get("stage") == "review" and isinstance(group_id, str) else None


def semantic_plan_blank_scope(plan: dict[str, Any], messages: list[dict[str, str]]) -> SemanticBlankScope | None:
    """Identify whitespace-only slices from this owned planning request."""
    group = _review_group(plan)
    if group is None or len(messages) != 2 or messages[1].get("role") != "user":
        return None
    source, base_sha, _ = group.groups()
    if _digest(f"practical:simple:plan:v11:{source}") != base_sha:
        return None
    try:
        payload = json.loads(messages[1]["content"])
    except (KeyError, TypeError, ValueError, RecursionError):
        return None
    if not isinstance(payload, dict) or payload.get("source_fingerprint") != source:
        return None
    catalog, rows = payload.get("slices_fingerprint"), payload.get("source_slices")
    if (not isinstance(catalog, str) or not re.fullmatch(HASH, catalog)
            or not isinstance(rows, list) or not rows
            or any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in rows)
            or len({row["id"] for row in rows}) != len(rows)):
        return None
    blank = frozenset(row["id"] for row in rows if isinstance(row.get("text"), str) and not row["text"].strip())
    return (catalog, blank) if blank else None


def _bank_review_payload(plan: dict[str, Any], messages: list[dict[str, str]]) -> dict[str, Any] | None:
    group = _review_group(plan)
    if group is None or len(messages) != 2 or messages[1].get("role") != "user":
        return None
    try:
        payload = json.loads(messages[1]["content"])
    except (KeyError, TypeError, ValueError, RecursionError):
        return None
    if not isinstance(payload, dict):
        return None
    source, base_sha, _ = group.groups()
    course = payload.get("course_fingerprint")
    if (payload.get("source_fingerprint") != source or not isinstance(course, str)
            or not re.fullmatch(HASH, course)
            or _digest(f"practical:simple:review-bank:v10:{source}:unit={course}") != base_sha):
        return None
    return payload


def is_operational_bank_review(plan: dict[str, Any], messages: list[dict[str, str]]) -> bool:
    payload = _bank_review_payload(plan, messages)
    return bool(payload is not None and "assessment_scope" not in payload
                and isinstance(payload.get("lesson_bodies"), list)
                and isinstance(payload.get("assessment_cards"), list))


def premise_source_bindings(plan: dict[str, Any], messages: list[dict[str, str]],
                            source_aliases: Mapping[str, str] | None) -> dict[str, list[str]] | None:
    """Read the server-supplied lesson references of the exact bank premise request."""
    payload = _bank_review_payload(plan, messages)
    if source_aliases is None or payload is None or payload.get("assessment_scope") != "card-premises":
        return None
    sources = payload.get("lesson_sources")
    if not isinstance(sources, dict) or not sources or any(
            not lesson or not isinstance(refs, list) or not refs
            or any(not isinstance(ref, str) or ref not in source_aliases for ref in refs)
            or len(set(refs)) != len(refs) for lesson, refs in sources.items()):
        return None
    return {lesson: [source_aliases[ref] for ref in refs] for lesson, refs in sources.items()}


def joint_editor_recovery_format(plan: dict[str, Any], fmt: Any) -> dict[str, Any] | None:
    from app.modules.ai.v3.simple_course_block_editor import is_simple_block_editor_format
    from app.modules.ai.v3.source_access_contract import inner_format, is_access_format

    if plan.get("stage") != "repair" or not is_access_format(fmt):
        return None
    props = fmt["json_schema"]["schema"]["properties"]
    base = props["base_group"]["enum"][0]
    source = props["source_fingerprint"]["enum"][0]
    context = props["context_fingerprint"]["enum"][0]
    group = GROUP.fullmatch(plan.get("group_id", ""))
    if (group is None or group.groups() != (source, _digest(base), context)
            or not re.fullmatch(rf"practical:simple:editor-joint:v9:{source}:unit={HASH}", base)):
        return None
    inner = inner_format(fmt)
    if not is_simple_block_editor_format(inner) or "finding_dispositions" not in inner["json_schema"]["schema"]["properties"]:
        return None
    return cast(dict[str, Any], fmt)


def inspect_retained_review(plan: dict[str, Any], raw: str) -> tuple[dict[str, Any], bool]:
    """Check an owned native response before validating it against the active request."""
    stage = plan.get("stage")
    group_id = plan.get("group_id")
    group = GROUP.fullmatch(group_id) if stage in {"review", "repair"} and isinstance(group_id, str) else None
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
            or not ENVELOPE_FIELDS <= reply.keys()
            or reply["source_fingerprint"] != source or reply["context_fingerprint"] != context
            or not isinstance(reply["base_group"], str)
            or _digest(reply["base_group"]) != base_sha
            or reply["lookup_ids"] != []
            or not isinstance(reply["results"], list) or len(reply["results"]) != 1
            or not isinstance(reply["results"][0], dict)):
        raise ValueError("native_review_recovery_envelope_invalid")
    result = reply["results"][0]
    extra_fields = reply.keys() - ENVELOPE_FIELDS
    if extra_fields:
        # A completed whole-course review may place its notes beside the results
        # array. Move only unambiguous fields and let the original validator
        # check their content against this exact source and course.
        content = re.fullmatch(rf"practical:simple:review-content:v9:{source}:unit={HASH}", reply["base_group"])
        if (stage != "review" or content is None or extra_fields != CONTENT_REVIEW_OUTER_FIELDS
                or not isinstance(result.get("course_fingerprint"), str)
                or not re.fullmatch(HASH, result["course_fingerprint"])
                or extra_fields & result.keys()
                or not isinstance(reply["summary"], str) or not reply["summary"].strip()
                or not isinstance(reply["source_notes"], list)):
            raise ValueError("native_review_recovery_envelope_invalid")
        result["summary"] = reply.pop("summary")
        result["source_notes"] = reply.pop("source_notes")
    if stage == "review" and reply["base_group"] == f"practical:simple:plan:v11:{source}":
        catalog = result.get("slices_fingerprint")
        if (set(result) != SEMANTIC_PLAN_FIELDS or result.get("source_fingerprint") != source
                or not isinstance(catalog, str) or not re.fullmatch(HASH, catalog)
                or not isinstance(result["units"], list) or not isinstance(result["non_teaching"], list)):
            raise ValueError("native_semantic_plan_scope_invalid")
        return reply, False
    if stage == "repair":
        if re.fullmatch(rf"practical:simple:editor-joint:v9:{source}:unit={HASH}", reply["base_group"]):
            bindings = {"source_fingerprint", "draft_fingerprint"}
            if (set(result) - bindings != JOINT_EDITOR_FIELDS
                    or result.get("source_fingerprint", source) != source
                    or ("draft_fingerprint" in result and (not isinstance(result["draft_fingerprint"], str)
                        or not re.fullmatch(HASH, result["draft_fingerprint"])))
                    or any(not isinstance(result[key], list) for key in JOINT_EDITOR_FIELDS)):
                raise ValueError("native_joint_editor_scope_invalid")
            return reply, False
        branch = re.fullmatch(rf"practical:simple:branch-review:v12:{source}:unit=({HASH})", reply["base_group"])
        if (branch is None or result.get("source_fingerprint") != source
                or result.get("draft_fingerprint") != branch[1]
                or set(result) != {"source_fingerprint", "draft_fingerprint", "body_edits", "title_edits",
                                  "question_edits", "added_lessons", "lesson_sources", "source_questions"}
                or result["title_edits"] != [] or result["added_lessons"] != []
                or result["lesson_sources"] != []
                or any(not isinstance(result[key], list) for key in ("body_edits", "question_edits", "source_questions"))
                or not result["question_edits"]):
            raise ValueError("native_final_branch_scope_invalid")
        return reply, False
    base = reply["base_group"]
    bank = re.fullmatch(rf"practical:simple:review-bank:v10:{source}:unit=({HASH})", base)
    unit_review = re.fullmatch(rf"practical:simple:review-unit:v9:{source}:plan={HASH}:unit={HASH}", base)
    if unit_review is not None and result.get("additionalProperties") is False:
        # The exact unit-review schema has additionalProperties=false. A copied
        # schema keyword carries no finding; the active validator checks the result.
        result.pop("additionalProperties")
    optional = {"source_fingerprint"}
    if (bank is not None and result.get("target") == {"kind": "course", "id": "course"}
            and result.get("findings") == [] and result.get("source_notes") == []):
        optional.add("target")
    if (set(result) - optional != REVIEW_FIELDS or result.get("source_fingerprint", source) != source):
        raise ValueError("native_review_recovery_binding_invalid")
    if bank is not None:
        if (bank[1] != result["course_fingerprint"]
                or not isinstance(result["summary"], str) or not result["summary"].strip()
                or result["source_notes"] != [] or not isinstance(result["narrative_sources"], dict)
                or not isinstance(result["findings"], list) or any(
                    not isinstance(finding, dict) or finding.get("domain") != "assessment"
                    or not isinstance(finding.get("target"), dict) or finding["target"].get("kind") != "question"
                    for finding in result["findings"]
                )):
            raise ValueError("native_review_premise_scope_invalid")
    elif unit_review is None and not re.fullmatch(
            rf"practical:simple:review-content:v9:{source}:unit={HASH}", base):
        raise ValueError("native_review_recovery_stage_invalid")
    return reply, bank is not None


def normalize_retained_review(plan: dict[str, Any], raw: str, *,
                              premise_sources: dict[str, list[str]] | None = None,
                              operational_bank: bool = False,
                              semantic_blank_scope: SemanticBlankScope | None = None,
                              joint_editor_format: dict[str, Any] | None = None) -> dict[str, Any]:
    """Normalize only fields already determined by the exact server request."""
    reply, bank = inspect_retained_review(plan, raw)
    result = reply["results"][0]
    if plan.get("stage") == "repair" and reply["base_group"].startswith("practical:simple:editor-joint:v9:"):
        from app.modules.ai.v3.practical_author_transport import normalize_practical_author

        fmt = joint_editor_recovery_format(plan, joint_editor_format)
        if fmt is None:
            raise ValueError("native_joint_editor_format_unverified")
        artifact = normalize_practical_author(json.dumps(reply, ensure_ascii=False), fmt)
        return artifact.normalized_value
    if reply["base_group"] == f"practical:simple:plan:v11:{reply['source_fingerprint']}":
        if semantic_blank_scope is None or result["slices_fingerprint"] != semantic_blank_scope[0]:
            raise ValueError("native_semantic_plan_catalog_unverified")
        blank = semantic_blank_scope[1]
        retained = []
        for item in result["non_teaching"]:
            if (not isinstance(item, dict) or set(item) != {"slice_ids", "reason"}
                    or not isinstance(item["slice_ids"], list) or not item["slice_ids"]
                    or any(not isinstance(ref, str) for ref in item["slice_ids"])
                    or not isinstance(item["reason"], str) or not item["reason"].strip()):
                raise ValueError("native_semantic_plan_exclusion_invalid")
            refs = [ref for ref in item["slice_ids"] if ref not in blank]
            if refs:
                retained.append({**item, "slice_ids": refs})
        result["non_teaching"] = retained
        return reply
    if bank:
        if premise_sources is None:
            if not operational_bank or "source_fingerprint" in result or "target" in result:
                raise ValueError("native_review_premise_bindings_unverified")
        else:
            if premise_sources.keys() != result["narrative_sources"].keys():
                raise ValueError("native_review_premise_bindings_unverified")
            # The course placeholder carries no finding in a premise-only response.
            result.pop("target", None)
            result["narrative_sources"] = premise_sources
    source = reply["source_fingerprint"]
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
        and plan.get("stage") in {"review", "repair"}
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
                               rejection: ModelArtifactRejectedError, *,
                               premise_sources: dict[str, list[str]] | None = None,
                               operational_bank: bool = False,
                               semantic_blank_scope: SemanticBlankScope | None = None,
                               joint_editor_format: dict[str, Any] | None = None) -> dict[str, Any]:
    """Use only the completed response returned to this worker's active claim."""
    route, request = plan.get("route_fingerprint"), plan.get("request_sha256")
    if ((plan.get("stage") != "review" and joint_editor_format is None) or rejection.completion_confirmed is not True
            or not isinstance(route, str) or not isinstance(request, str)):
        raise ValueError("native_review_completion_unverified")
    receipt = rejection.checked_receipt(job_id=job_id, route=route, request=request)
    if not is_native_review_receipt(job, plan, {**receipt, "route_fingerprint": route}):
        raise ValueError("native_review_completion_unverified")
    raw = base64.b64decode(receipt["raw_base64"], validate=True).decode()
    return normalize_retained_review(plan, raw, premise_sources=premise_sources, operational_bank=operational_bank,
                                     semantic_blank_scope=semantic_blank_scope,
                                     joint_editor_format=joint_editor_format)


async def recover_review(
    journal: Any, *, plan: dict[str, Any], result_key: str, claim_key: str,
    validate_value: Callable[[dict[str, Any]], dict[str, Any]],
    validate_response: Callable[[dict[str, Any]], dict[str, Any]],
    verify_source: Callable[[Any, Any, dict[str, Any]], Awaitable[bool]],
    premise_sources: dict[str, list[str]] | None = None,
    legacy_final_branch: bool = False,
    operational_bank: bool = False,
    semantic_blank_scope: SemanticBlankScope | None = None,
    joint_editor_format: dict[str, Any] | None = None,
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
    if (receipt.get("capture_kind") != "model_content_text"
            or (plan.get("stage") == "repair" and not legacy_final_branch and joint_editor_format is None)):
        raise ExtractionOutcomeUnknownError("v3_native_review_replay_unverified")
    try:
        raw = base64.b64decode(receipt["raw_base64"], validate=True).decode()
        response = validate_response(normalize_retained_review(
            plan, raw, premise_sources=premise_sources, operational_bank=operational_bank,
            semantic_blank_scope=semantic_blank_scope, joint_editor_format=joint_editor_format,
        ))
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
    if legacy_final_branch:
        journal.finalize_saved_only = True
    return restored
