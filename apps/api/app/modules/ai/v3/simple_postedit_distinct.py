"""Check post-edit replacements against the bank they will actually join."""
from __future__ import annotations

import copy
import json
import re
from collections.abc import Awaitable, Callable
from typing import Any, cast

from app.modules.ai.v3.practical_contract import _digest

_WORDS = re.compile(r"[^\W_]+")
_NUMBERS = re.compile(r"[+−-]?\d+(?:[.,]\d+)?")
_TEACHING_QUOTES = re.compile(r'["“«]([^"”»\n]{20,})["”»]')


def _terms(value: str) -> set[str]:
    # A short prefix tolerates inflection. Numeric conditions are checked separately.
    return {word[:5] for word in _WORDS.findall(value.casefold()) if len(word) >= 3}


def _answer(card: dict[str, Any]) -> str:
    return cast(str, card["choices"][card["correct_index"]])


def _numbers(text: str) -> set[str]:
    return {value.replace(",", ".").replace("−", "-") for value in _NUMBERS.findall(text)}


def _matches_decision(left: dict[str, Any], right: dict[str, Any]) -> bool:
    first, second = left["prompt"], right["prompt"]
    if first.casefold().split() == second.casefold().split():
        return True
    if not set(left["source_refs"]).intersection(right["source_refs"]):
        return False
    numbers = _numbers(first)
    if numbers != _numbers(second) or _numbers(_answer(left)) != _numbers(_answer(right)):
        return False
    stems = _terms(first), _terms(second)
    keys = _terms(_answer(left)), _terms(_answer(right))
    common_stem = len(stems[0] & stems[1])
    common_key = len(keys[0] & keys[1])
    same_numbered_case = bool(numbers) and keys[0] == keys[1] and common_stem >= 0.30 * len(stems[0] | stems[1])
    return (
        common_stem >= 4
        and (same_numbered_case or (
            common_stem >= 0.56 * min(map(len, stems))
            and common_stem >= 0.40 * len(stems[0] | stems[1])
        ))
        and common_key >= 3
        and common_key >= 0.95 * min(map(len, keys))
        and common_key >= 0.48 * len(keys[0] | keys[1])
    )


def repeat_conflicts(
    course: dict[str, Any], edits: list[dict[str, Any]],
) -> dict[str, list[str]]:
    """Flag proposals, giving existing cards first claim to a tested decision."""
    originals = {q["id"]: q for lesson in course["lessons"] for q in lesson["questions"]}
    changed = {q["id"]: q for q in edits if q["id"] in originals and q != originals[q["id"]]}
    kept = [q for q in originals.values() if q["id"] not in changed]
    conflicts: dict[str, list[str]] = {}
    for qid in originals:
        if qid not in changed:
            continue
        card = changed[qid]
        old = originals[qid]
        peers = [
            q["id"] for q in kept
            if _matches_decision(card, q) and not (
                _matches_decision(old, originals[q["id"]])
                and _matches_decision(card, old)
                and _matches_decision(q, originals[q["id"]])
            )
        ]
        if peers:
            conflicts[qid] = peers
        else:
            kept.append(card)
    return conflicts


async def refine_repeat_edits(
    *,
    course: dict[str, Any],
    proposal: dict[str, Any],
    messages: list[dict[str, str]],
    response_format: dict[str, Any],
    group: str,
    findings: list[dict[str, Any]],
    stage: Callable[..., Awaitable[Any]],
    validate: Callable[[Any], dict[str, Any]],
    encode: Callable[[Any], Any],
    count_stage: Callable[[], Awaitable[Any]] | None,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    conflicts = repeat_conflicts(course, proposal["question_edits"])
    if not conflicts:
        return proposal, None

    targets = set(conflicts)
    comparison_ids = targets.union(*(set(ids) for ids in conflicts.values()))
    candidate_bank = {q["id"]: q for q in proposal["question_edits"]}
    comparison = [
        {"lesson_id": lesson["id"], "question": candidate_bank.get(q["id"], q)}
        for lesson in course["lessons"] for q in lesson["questions"]
        if q["id"] in comparison_ids
    ]
    target_finding_ids = {
        row["id"] for row in findings if row["finding"]["target"]["id"] in targets
    }
    question_by_finding = {row["id"]: row["finding"]["target"]["id"] for row in findings}
    teaching = {q["id"]: lesson["content"] for lesson in course["lessons"] for q in lesson["questions"]
                if q["id"] in targets}
    payload = json.loads(messages[1]["content"])
    payload["flagged_cards"] = [row for row in payload["flagged_cards"] if row["question"]["id"] in targets]
    payload["material_findings"] = [row for row in payload["material_findings"] if row["id"] in target_finding_ids]
    payload.pop("editorial_review")
    payload["duplicate_pairs"] = conflicts
    payload["proposed_bank_comparison"] = encode(comparison)
    payload["other_proposed_cards"] = [
        {"id": q["id"], "prompt": q["prompt"], "correct_choice": _answer(q)}
        for q in proposal["question_edits"] if q["id"] not in targets
    ]
    request = [
        {"role": "system", "content": messages[0]["content"] + (
            "\nThis is the single follow-up for repeat substitutions in duplicate_pairs. "
            "Only the listed keys (question IDs) may receive question_edits. The counterpart IDs are reserved. "
            "Use each target's own teaching, given with the request, to test a DIFFERENT action or decision "
            "than its counterparts and every other planned question. The teaching must explicitly prepare "
            "the learner to solve the card. Put every decisive condition in its stem. In each corrected "
            "finding's reason, identify the exact own-lesson teaching in quotation marks. "
            "If no distinct, taught decision is available, omit that edit and leave the finding unresolved. "
            "Never edit lesson text or a counterpart. Return the original lesson_sources exactly."
        )},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False, sort_keys=True)},
    ]
    followup_group = group.rsplit(":", 1)[0] + ":proposal=" + _digest([group, proposal, conflicts])

    if count_stage:
        await count_stage()
    second = validate(await stage("repair", followup_group, request, response_format, validate))
    invalid_scope = (
        any(second[name] for name in ("body_edits", "title_edits", "added_lessons", "source_questions"))
        or second["lesson_sources"] != proposal["lesson_sources"]
        or any(q["id"] not in targets for q in second["question_edits"])
        or len({q["id"] for q in second["question_edits"]}) != len(second["question_edits"])
        or any(d["finding_id"] not in target_finding_ids for d in second["finding_dispositions"])
    )
    if invalid_scope:
        second = {"question_edits": [], "finding_dispositions": []}
    supported = {
        question_by_finding[row["finding_id"]]
        for row in second["finding_dispositions"]
        if row["status"] == "CORRECTED" and any(
            quote in teaching[question_by_finding[row["finding_id"]]]
            for quote in _TEACHING_QUOTES.findall(row["reason"])
        )
    }
    refined = copy.deepcopy(proposal)
    refined["question_edits"] = [
        q for q in proposal["question_edits"] if q["id"] not in targets
    ] + [q for q in second["question_edits"] if q["id"] in supported]
    withheld = targets - {q["id"] for q in refined["question_edits"]}
    while remaining := repeat_conflicts(course, refined["question_edits"]):
        withheld.update(remaining)
        refined["question_edits"] = [q for q in refined["question_edits"] if q["id"] not in remaining]
    removed_dispositions = {
        row["id"] for row in findings if row["finding"]["target"]["id"] in withheld
    }
    refined["finding_dispositions"] = [
        row for row in proposal["finding_dispositions"]
        if row["finding_id"] not in target_finding_ids | removed_dispositions
    ] + [
        row for row in second["finding_dispositions"] if row["finding_id"] not in removed_dispositions
    ]
    return refined, {"conflicts": conflicts, "withheld": sorted(withheld), "semantic_approval": False}
