"""Pure, lossless transport repair for the registered practical author schema.

Every accepted artifact has a receipt, including unchanged input (empty paths).
This is structural normalization only and never implies semantic approval.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass, field
from typing import Any, cast

from app.modules.ai.v3.extraction_checkpoint import ModelResponseContractError
from app.modules.ai.v3.practical_contract import is_practical_course_format, matches_practical_course_response

VERSION = "practical-author-null-extras-v1"


def is_practical_author_stage(stage: Any, group: Any) -> bool:
    if type(group) is str and re.fullmatch(
            r'practical:simple:lookup:v12:[0-9a-f]{64}:base=[0-9a-f]{64}:context=[0-9a-f]{64}:round=[0-3](?::output=[1-9][0-9]*)?', group):
        return stage in {'lesson', 'review', 'repair'}
    if stage == 'repair' and type(group) is str and re.fullmatch(
            r'practical:simple:repair-evidence:v11:[0-9a-f]{64}:unit=[0-9a-f]{64}:proposal=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return True
    if type(group) is str and re.fullmatch(
            r'practical:simple:plan-accounting:v11:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'repair')
    if type(group) is str and re.fullmatch(
            r'practical:simple:review-bank:v10:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'review')
    if type(group) is str and re.fullmatch(
            r'practical:simple:repair-cards:v10:[0-9a-f]{64}:unit=[0-9a-f]{64}:proposal=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'repair')
    if type(group) is str and re.fullmatch(
            r'practical:simple:repair-address:v9:[0-9a-f]{64}:unit=[0-9a-f]{64}:proposal=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'repair')
    if type(group) is str and re.fullmatch(
            r'practical:simple:review-unit:v9:[0-9a-f]{64}:plan=[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'review')
    if type(group) is str and re.fullmatch(
            r'practical:simple:review-content:v9:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'review')
    if type(group) is str and re.fullmatch(
            r'practical:simple:author-unit:v[89]:[0-9a-f]{64}:plan=[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'lesson')
    if type(group) is str and re.fullmatch(
            r'practical:simple:editor-joint:v9:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'repair')
    if type(group) is str and re.fullmatch(
            r'practical:simple:(editor-body|editor-cards):v8:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == 'repair')
    if type(group) is str and re.fullmatch(
            r'practical:simple:(author-unit|editor-body|editor-cards):v[67]:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == ('lesson' if ':author-unit:' in group else 'repair'))
    if type(group) is str and re.fullmatch(
            r'practical:simple:(author-batch|editor-body|editor-cards):v5:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == ('lesson' if ':author-batch:' in group else 'repair'))
    if type(group) is str and re.fullmatch(
            r'practical:simple:(author-batch|editor-delta):v4:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == ('lesson' if ':author-batch:' in group else 'repair'))
    if type(group) is str and re.fullmatch(
            r'practical:simple:(author-batch|editor-batch):v3:[0-9a-f]{64}:unit=[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return bool(stage == ('lesson' if ':author-batch:' in group else 'repair'))
    if stage == 'repair' and type(group) is str and re.fullmatch(
            r'practical:simple:editor:v[12]:[0-9a-f]{64}(?::output=[1-9][0-9]*)?', group):
        return True
    return stage == 'lesson' and type(group) is str and re.fullmatch(
        r'practical:(?:author:(?:v1|editorial:v31|editorial:v33)|focused:author:v36:[0-9a-f]{64}|simple:author:v[12]:[0-9a-f]{64})(?::output=[1-9][0-9]*)?',
        group,
    ) is not None


@dataclass(frozen=True, slots=True)
class AuthorNormalizationReceipt:
    version: str
    removed_paths: tuple[str, ...]
    raw_sha256: str
    normalized_sha256: str
    format_sha256: str


@dataclass(frozen=True, slots=True)
class PracticalAuthorArtifact:
    raw_text: str = field(repr=False)
    normalized_text: str = field(repr=False)
    receipt: AuthorNormalizationReceipt

    @property
    def normalized_value(self) -> dict[str, Any]:
        # Return a fresh value so callers cannot mutate the frozen artifact.
        return cast(dict[str, Any], json.loads(self.normalized_text))


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("practical_author_duplicate_key")
        result[key] = value
    return result


def _finite_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("practical_author_nonfinite")
    return parsed


def _constant(_: str) -> None:
    raise ValueError("practical_author_nonfinite")


def _pointer_token(value: str) -> str:
    return value.replace("~", "~0").replace("/", "~1")


def _normalize(value: Any, schema: dict[str, Any], path: str, removed: list[str], *, unions: bool = False) -> Any:
    if unions and 'anyOf' in schema:
        from app.modules.ai.v3.batch_review_response_schema import _matches
        candidates = []
        for option in schema['anyOf']:
            paths: list[str] = []
            candidate = _normalize(value, option, path, paths, unions=True)
            if _matches(candidate, option):
                candidates.append((candidate, paths))
        if len(candidates) == 1:
            normalized, paths = candidates[0]
            removed.extend(paths)
            return normalized
        return value
    if schema.get("type") == "object" and type(value) is dict:
        properties = schema["properties"]
        result = {}
        for key, item in value.items():
            child_path = path + "/" + _pointer_token(key)
            if key not in properties:
                if item is None:
                    removed.append(child_path)
                else:
                    result[key] = item
            else:
                result[key] = _normalize(item, properties[key], child_path, removed, unions=unions)
        return result
    if schema.get("type") == "array" and type(value) is list:
        return [_normalize(item, schema["items"], path + "/" + str(index), removed, unions=unions) for index, item in enumerate(value)]
    return value


def _restore_joint_editor_fingerprints(value: dict[str, Any], fmt: dict[str, Any]) -> None:
    """Use the server schema for redundant bindings in a literal joint editor reply."""
    from app.modules.ai.v3.simple_course_block_editor import is_simple_block_editor_format
    from app.modules.ai.v3.source_access_contract import inner_format

    envelope = fmt["json_schema"]["schema"]["properties"]
    source = envelope["source_fingerprint"]["enum"][0]
    base = envelope["base_group"]["enum"][0]
    if (not re.fullmatch(rf"practical:simple:editor-joint:v9:{source}:unit=[a-f0-9]{{64}}", base)
            or value.get("source_fingerprint") != source
            or value.get("context_fingerprint") != envelope["context_fingerprint"]["enum"][0]
            or value.get("base_group") != base or value.get("lookup_ids") != []):
        return
    results = value.get("results")
    if not isinstance(results, list) or len(results) != 1 or not isinstance(results[0], dict):
        return
    inner = inner_format(fmt)
    if not is_simple_block_editor_format(inner):
        return
    props = inner["json_schema"]["schema"]["properties"]
    if "finding_dispositions" not in props or props["source_fingerprint"]["enum"] != [source]:
        return
    results[0].setdefault("source_fingerprint", source)
    results[0].setdefault("draft_fingerprint", props["draft_fingerprint"]["enum"][0])


def normalize_practical_author(raw_text: str, response_format: Any) -> PracticalAuthorArtifact:
    from app.modules.ai.v3.normalized_editorial_review import (
        is_normalized_editorial_review_format,
        matches_normalized_editorial_review,
    )
    from app.modules.ai.v3.simple_course_address_repair import is_address_repair_format, matches_address_repair_shape
    from app.modules.ai.v3.simple_course_block_editor import (
        is_simple_block_editor_format,
        matches_simple_block_editor_shape,
    )
    from app.modules.ai.v3.simple_course_delta_editor import is_simple_delta_editor_format, matches_simple_delta_editor
    from app.modules.ai.v3.simple_course_editor import is_simple_editor_format, matches_simple_editor
    from app.modules.ai.v3.simple_course_revision_v2 import is_simple_revision_v2_format, matches_simple_revision_v2
    from app.modules.ai.v3.simple_finding_evidence import is_evidence_format, matches_evidence
    from app.modules.ai.v3.simple_plan_accounting import is_accounting_format, matches_accounting
    from app.modules.ai.v3.source_access_contract import is_access_format, matches_access
    source_access = is_access_format(response_format)
    finding_evidence = is_evidence_format(response_format)
    plan_accounting = is_accounting_format(response_format)
    address_repair = is_address_repair_format(response_format)
    simple_block = is_simple_block_editor_format(response_format)
    normalized_review = is_normalized_editorial_review_format(response_format)
    simple_editor = is_simple_editor_format(response_format)
    simple_revision = is_simple_revision_v2_format(response_format)
    simple_delta = is_simple_delta_editor_format(response_format)
    if type(raw_text) is not str or not (is_practical_course_format(response_format) or simple_editor or simple_revision or simple_delta or simple_block or normalized_review or address_repair or plan_accounting or finding_evidence or source_access):
        raise ValueError("practical_author_transport_format_invalid")
    try:
        parsed = json.loads(raw_text, object_pairs_hook=_pairs, parse_constant=_constant, parse_float=_finite_float)
        if type(parsed) is not dict:
            raise ValueError("practical_author_transport_not_object")
        if source_access:
            _restore_joint_editor_fingerprints(parsed, response_format)
        removed: list[str] = []
        normalized = _normalize(parsed, response_format["json_schema"]["schema"], "", removed, unions=normalized_review or source_access)
        valid = (matches_access(normalized, response_format) if source_access else
                 matches_evidence(normalized, response_format) if finding_evidence else
                 matches_accounting(normalized, response_format) if plan_accounting
                 else matches_address_repair_shape(normalized, response_format) if address_repair
                 else matches_simple_block_editor_shape(normalized, response_format) if simple_block
                 else matches_normalized_editorial_review(normalized, response_format) if normalized_review
                 else matches_simple_delta_editor(normalized, response_format) if simple_delta
                 else matches_simple_revision_v2(normalized, response_format) if simple_revision
                 else matches_simple_editor(normalized, response_format) if simple_editor
                 else matches_practical_course_response(normalized, response_format))
        if not valid:
            if source_access:
                field = _schema_problem_field(normalized, response_format["json_schema"]["schema"])
                if field is not None:
                    raise ModelResponseContractError("v3_model_response_schema_invalid", field or None)
            raise ModelResponseContractError("v3_model_response_contract_invalid")
        text = json.dumps(normalized, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        raw_sha = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
        normalized_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        format_text = json.dumps(
            response_format, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        format_sha = hashlib.sha256(format_text.encode("utf-8")).hexdigest()
    except ModelResponseContractError:
        raise
    except (TypeError, ValueError, OverflowError, RecursionError, UnicodeError) as error:
        raise ModelResponseContractError("v3_model_response_normalization_failed") from error
    return PracticalAuthorArtifact(
        raw_text, text, AuthorNormalizationReceipt(VERSION, tuple(sorted(removed)), raw_sha, normalized_sha, format_sha)
    )


def _schema_problem_field(value: Any, schema: dict[str, Any], path: str = "") -> str | None:
    from app.modules.ai.v3.batch_review_response_schema import _matches

    if _matches(value, schema):
        return None
    if "anyOf" in schema:
        # If the rejected shape matches no branch, identify the shared field only.
        fields = {_schema_problem_field(value, branch, path) for branch in schema["anyOf"]}
        return next(iter(fields)) if len(fields) == 1 else path
    if schema.get("type") == "object" and type(value) is dict:
        for key, child_schema in schema["properties"].items():
            child = path + "/" + _pointer_token(key)
            if key not in value:
                return child
            if (field := _schema_problem_field(value[key], child_schema, child)) is not None:
                return field
    if schema.get("type") == "array" and type(value) is list:
        for index, item in enumerate(value):
            if (field := _schema_problem_field(item, schema["items"], f"{path}/{index}")) is not None:
                return field
    return path


def validate_practical_author_artifact(artifact: Any, response_format: Any) -> bool:
    """Recompute from original bytes and exact schema; never trust receipt alone."""
    if type(artifact) is not PracticalAuthorArtifact or type(artifact.receipt) is not AuthorNormalizationReceipt:
        return False
    try:
        return normalize_practical_author(artifact.raw_text, response_format) == artifact
    except (ValueError, TypeError, RecursionError):
        return False


def author_custody(artifact: PracticalAuthorArtifact, response_format: Any) -> dict[str, Any]:
    if not validate_practical_author_artifact(artifact, response_format):
        raise ValueError('practical_author_custody_invalid')
    # The immutable in-memory receipt uses tuples; the stored JSON protocol uses
    # arrays. Canonicalize before pending finalization compares its readback.
    receipt = {**asdict(artifact.receipt), 'removed_paths': list(artifact.receipt.removed_paths)}
    return {'raw_text': artifact.raw_text, 'normalized_text': artifact.normalized_text,
            'format': json.loads(json.dumps(response_format)), 'receipt': receipt}


def validate_author_custody(value: Any, response: Any, response_format: Any = None) -> bool:
    try:
        if type(value) is not dict or set(value) != {'raw_text', 'normalized_text', 'format', 'receipt'}:
            return False
        fmt = value['format']
        if response_format is not None and json.dumps(fmt, sort_keys=True) != json.dumps(response_format, sort_keys=True):
            return False
        artifact = normalize_practical_author(value['raw_text'], fmt)
        return (artifact.normalized_text == value['normalized_text']
                and asdict(artifact.receipt) == {**value['receipt'], 'removed_paths': tuple(value['receipt']['removed_paths'])}
                and artifact.normalized_value == response)
    except (ValueError, TypeError, KeyError, RecursionError):
        return False
