"""Check post-edit replacements against the bank they will actually join."""
from __future__ import annotations

import copy
import json
import re
from collections.abc import Awaitable, Callable
from itertools import count
from typing import Any, cast

from app.modules.ai.v3.practical_contract import _digest

_WORDS = re.compile(r"[^\W_]+")
_NUMBERS = re.compile(r"[+−-]?\d+(?:[.,]\d+)?")
_TEACHING_REF = re.compile(r"(?<![\w-])TEACH-[0-9]+(?![\w-])")
_SUPPORT_REF = re.compile(r"(?<![\w-])SUPPORT-[0-9]+(?![\w-])")
_TEACHING_SEGMENT = re.compile(r"(?<=[.!?])\s+|\n+")
_LABEL_SUFFIX = re.compile(r"(?<=[^\W\d_])[-‑–]\d+(?!\w|[.,]\d)")
_CLOCK_TIME = re.compile(r"(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?!\d)")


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
    same_source = bool(set(left["source_refs"]).intersection(right["source_refs"]))
    if not same_source:
        # Form identifiers are labels. Real amounts, times and limits still distinguish cases.
        first, second = _LABEL_SUFFIX.sub("", first), _LABEL_SUFFIX.sub("", second)
    numbers = _numbers(first)
    answers = _answer(left), _answer(right)
    reasons = left.get("explanation") or "", right.get("explanation") or ""
    stems = _terms(first), _terms(second)
    keys = _terms(answers[0]), _terms(answers[1])
    common_stem = len(stems[0] & stems[1])
    common_key = len(keys[0] & keys[1])
    explanations = _terms(reasons[0]), _terms(reasons[1])
    common_explanation = len(explanations[0] & explanations[1])
    same_reason = (
        common_key >= 3 and common_key >= 0.50 * min(map(len, keys))
        and common_explanation >= 7
        and common_explanation >= 0.80 * min(map(len, explanations))
        and common_explanation >= 0.50 * len(explanations[0] | explanations[1])
    )
    if numbers != _numbers(second) or _numbers(answers[0]) != _numbers(answers[1]):
        # A supplied time of day can illustrate a rule without changing the tested decision.
        if not (
            same_reason and not any(_CLOCK_TIME.search(reason) for reason in reasons)
            and _numbers(_CLOCK_TIME.sub("", first)) == _numbers(_CLOCK_TIME.sub("", second))
            and _numbers(_CLOCK_TIME.sub("", answers[0])) == _numbers(_CLOCK_TIME.sub("", answers[1]))
        ):
            return False
    if not same_source:
        same_key = (
            common_key >= 4 and common_key >= 0.90 * min(map(len, keys))
            and common_key >= 0.65 * len(keys[0] | keys[1])
        )
        return (
            common_stem >= 4
            and common_stem >= 0.40 * min(map(len, stems))
            and (same_key or same_reason)
        )
    if same_reason and common_stem >= 4 and common_stem >= 0.40 * min(map(len, stems)):
        return True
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


def _teaching_signature(entry: str) -> tuple[set[str], set[str]]:
    text = _LABEL_SUFFIX.sub("", entry)
    return _terms(text), _numbers(text)


def _word_sequence(value: str) -> str:
    return " " + " ".join(_WORDS.findall(value.casefold())) + " "


def _corroborating_audit_peers(
    decision: dict[str, Any], card: dict[str, Any], bank: list[dict[str, Any]],
) -> list[str] | None:
    """Return confirmed peer IDs, or None for an unverifiable reference."""
    peers = [
        peer for peer in bank if peer["id"] != card["id"]
        and re.search(rf"(?<![\w.-]){re.escape(peer['id'])}(?![\w-])", decision["reason"])
    ]
    if not peers:
        return None
    answer = _answer(card)
    key = _terms(answer)
    premise = _LABEL_SUFFIX.sub("", card["prompt"])
    short_key = _word_sequence(answer)
    short_named_item = (
        2 <= len(key) <= 3 and short_key in _word_sequence(decision["reason"])
        and short_key in _word_sequence(premise)
    )
    lesson_id = next((row["lesson_id"] for row in bank if row["id"] == card["id"]), None)
    matched = []
    for peer in peers:
        peer_answer = peer["correct_answer"]
        other = _terms(peer_answer)
        shared = len(key & other)
        if shared >= 4 and shared >= 0.50 * min(len(key), len(other)):
            matched.append(peer["id"])
            continue
        # A named checklist item can already be covered by a longer answer.
        if short_named_item and peer["lesson_id"] == lesson_id and short_key in _word_sequence(peer_answer):
            peer_premise = _LABEL_SUFFIX.sub("", peer["premise"])
            if (_numbers(premise) == _numbers(peer_premise)
                    and len(_terms(premise) & _terms(peer_premise)) >= 4):
                matched.append(peer["id"])
    return matched


def _lesson_teaching(
    course: dict[str, Any], lesson_ids: set[str],
) -> tuple[dict[str, list[dict[str, str]]], dict[str, list[dict[str, str]]]]:
    segments = {
        lesson["id"]: [
            segment.strip() for segment in _TEACHING_SEGMENT.split(lesson["content"]) if segment.strip()
        ]
        for lesson in course["lessons"]
    }
    signatures = {
        lesson_id: [_teaching_signature(entry) for entry in entries]
        for lesson_id, entries in segments.items()
    }
    numbers = count(1)
    support_numbers = count(1)
    teaching = {}
    supplementary = {}
    for lesson_id, entries in segments.items():
        if lesson_id not in lesson_ids:
            continue
        other_segments = [signature for other_id, sections in signatures.items() if other_id != lesson_id
                          for signature in sections if len(signature[0]) >= 4]
        specific = [
            entry for entry, (terms, values) in zip(entries, signatures[lesson_id], strict=True)
            if not any(
                values == other_values and (common := len(terms & other)) >= 4
                and common >= 0.85 * min(len(terms), len(other))
                and common >= 0.60 * len(terms | other)
                for other, other_values in other_segments
            )
        ]
        teaching[lesson_id] = [
            {"id": f"TEACH-{next(numbers)}", "text": entry} for entry in (specific or entries)
        ]
        if specific:
            shared = [
                {"id": f"SUPPORT-{next(support_numbers)}", "text": entry}
                for entry in entries if entry not in specific
            ]
            if shared:
                supplementary[lesson_id] = shared
    return teaching, supplementary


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
    owner = {q["id"]: lesson["id"] for lesson in course["lessons"] for q in lesson["questions"] if q["id"] in targets}
    teaching, supplementary = _lesson_teaching(course, set(owner.values()))
    payload = json.loads(messages[1]["content"])
    payload["flagged_cards"] = [
        {**row, "question": encode(candidate_bank[row["question"]["id"]])}
        for row in payload["flagged_cards"] if row["question"]["id"] in targets
    ]
    payload.pop("editorial_review")
    payload["material_findings"] = [
        {"id": row["id"], "question_id": question_by_finding[row["id"]], "problem": row["finding"]["problem"]}
        for row in findings if row["id"] in target_finding_ids
    ]
    relevant_refs = {
        ref for row in payload["lesson_sources"] if row["lesson_id"] in teaching for ref in row["source_refs"]
    }
    payload["source_blocks"] = [block for block in payload["source_blocks"] if block["id"] in relevant_refs]
    payload["duplicate_pairs"] = conflicts
    payload["own_lesson_teaching"] = teaching
    if supplementary:
        payload["own_lesson_support"] = supplementary
    payload["proposed_bank_comparison"] = encode(comparison)
    payload["reserved_decisions"] = [
        {"id": current["id"], "lesson_id": lesson["id"], "case": current["prompt"], "key": _answer(current)}
        for lesson in course["lessons"] for q in lesson["questions"]
        if q["id"] not in targets
        for current in (candidate_bank.get(q["id"], q),)
    ]
    request = [
        {"role": "system", "content": messages[0]["content"] + (
            "\nThis is the single follow-up for repeat substitutions in duplicate_pairs. "
            "The supplied flagged_cards are the rejected replacements. Each duplicates its listed counterpart. "
            "Only the listed keys (question IDs) may receive question_edits. The counterpart IDs are reserved. "
            "Use each target's own teaching, given with the request, to test a DIFFERENT action or decision "
            "than its counterparts, the reserved_decisions, AND the other replacements, including across lessons. "
            "Changing the form number, procedure name or participant does not create a different decision "
            "when the learner must apply the same rule. Avoid generic record checks, routine form fields and "
            "cross-references that could be asked about every procedure. For every target, first compare "
            "its teaching items to the decisions already tested in that lesson. Start with an untested "
            "trigger, exception, permission, prohibition or consequence. If the procedure is already covered, "
            "test a different decision within it using a practical case. A question about what to do after "
            "equipment stops can coexist with a question about who can authorize a restart; a rewording of "
            "either answer cannot. For two targets in the same lesson, consider different stages or "
            "conditions. Do not reject an item just because another card mentions the same procedure. "
            "Select one item from own_lesson_teaching "
            "under the target's lesson ID that explicitly prepares the learner to solve the new card. "
            "If that specific scenario also depends on a shared rule taught in the same lesson, "
            "you may cite one item from own_lesson_support as additional evidence. Use the shared rule "
            "to answer a case with a concrete condition from the primary passage. A SUPPORT item is "
            "never sufficient on its own. "
            "Put every decisive condition in the stem and use a single defensible key. In each corrected "
            "finding's reason, write the selected TEACH ID in square brackets, such as [TEACH-3], "
            "and the optional supporting ID as [SUPPORT-2]. "
            "Use an exact approved source quote in source_quote. The source quote and the teaching ID "
            "may come from differently worded passages. Two replacement cards in the same lesson "
            "must use different teaching IDs and check different decisions. "
            "For each target either return a distinct replacement with CORRECTED or explicitly return UNRESOLVED "
            "only if neither an untested rule nor a different practical decision is supported by its lesson. "
            "The card already failed the duplicate check: do not report ALREADY_SATISFIED or NOT_MATERIAL. "
            "Never edit lesson text or a counterpart. Return the original lesson_sources exactly."
        )},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False, sort_keys=True)},
    ]
    followup_group = group.rsplit(":", 1)[0] + ":proposal=" + _digest([group, proposal, conflicts, request])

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
    selected: dict[str, set[str]] = {}
    selected_support: dict[str, set[str]] = {}
    for row in second["finding_dispositions"]:
        if row["status"] == "CORRECTED":
            qid = question_by_finding[row["finding_id"]]
            selected.setdefault(qid, set()).update(_TEACHING_REF.findall(row["reason"]))
            selected_support.setdefault(qid, set()).update(_SUPPORT_REF.findall(row["reason"]))
    supported: set[str] = set()
    used: set[tuple[str, str]] = set()
    for q in second["question_edits"]:
        qid = q["id"]
        refs = selected.get(qid, set())
        if len(refs) != 1:
            continue
        anchor = next(iter(refs))
        lesson_id = owner[qid]
        support = selected_support.get(qid, set())
        if len(support) > 1 or not support <= {row["id"] for row in supplementary.get(lesson_id, [])}:
            continue
        identity = lesson_id, anchor
        if identity not in used and any(row["id"] == anchor for row in teaching[lesson_id]):
            used.add(identity)
            supported.add(qid)
    refined = copy.deepcopy(proposal)
    refined["question_edits"] = [
        q for q in proposal["question_edits"] if q["id"] not in targets
    ] + [q for q in second["question_edits"] if q["id"] in supported]
    withheld = targets - {q["id"] for q in refined["question_edits"]}
    while remaining := repeat_conflicts(course, refined["question_edits"]):
        withheld.update(remaining)
        refined["question_edits"] = [q for q in refined["question_edits"] if q["id"] not in remaining]
    replacements = targets - withheld
    audit_rejections: dict[str, dict[str, Any]] = {}
    if replacements:
        edits = {q["id"]: q for q in refined["question_edits"]}
        decisions = [
            {
                "id": card["id"],
                "lesson_id": lesson["id"],
                "premise": card["prompt"],
                "correct_answer": _answer(card),
                "explanation": card["explanation"],
            }
            for lesson in course["lessons"] for q in lesson["questions"]
            for card in (edits.get(q["id"], q),)
        ]
        checks = [row for row in payload["material_findings"] if row["question_id"] in replacements]
        audit_payload = {
            "repeat_audit_only": True,
            "duplicate_pairs": conflicts,
            "source_fingerprint": proposal["source_fingerprint"],
            "draft_fingerprint": proposal["draft_fingerprint"],
            "lesson_sources": payload["lesson_sources"],
            "material_findings": checks,
            "final_bank": decisions,
        }
        audit_request = [
            {"role": "system", "content": (
                "Independently check the listed replacement questions in material_findings against every "
                "other card in final_bank. Group them by the rule, decision or action that makes the key "
                "correct. Changing a form, time used only in an example, equipment label, actor or wording "
                "is a repeat unless answering requires a materially different condition or action. "
                "A question whose correct answer adds a generic documentation step to the same solution "
                "still repeats that decision. A threshold boundary, different authorization decision, "
                "or exception can be independently useful. Distinguish the immediate trigger and required "
                "action. Testing which role keeps a resource and testing which person checks an authorization "
                "date are distinct. Testing whether a fault was fixed and testing whether its control result "
                "was documented are distinct prerequisites. For each listed finding, return ALREADY_SATISFIED "
                "only if that card tests a distinct decision within this bank. Return UNRESOLVED if it "
                "repeats another; in the reason give the peer's ID and the shared decision. Use an exact "
                "excerpt from the replacement stem in final_quote. Use no source quote or source references "
                "for this comparison. Copy source_fingerprint, draft_fingerprint and lesson_sources exactly. "
                "Leave all edit arrays and source_questions empty. Do not re-author the bank."
            )},
            {"role": "user", "content": json.dumps(audit_payload, ensure_ascii=False, sort_keys=True)},
        ]
        audit_group = group.rsplit(":", 1)[0] + ":proposal=" + _digest([followup_group, audit_request])
        if count_stage:
            await count_stage()
        audit = validate(await stage("repair", audit_group, audit_request, response_format, validate))
        indexed = {row["finding_id"]: row for row in audit["finding_dispositions"]}
        valid_scope = (
            not any(audit[key] for key in ("body_edits", "title_edits", "added_lessons", "source_questions", "question_edits"))
            and audit["lesson_sources"] == proposal["lesson_sources"]
            and all(audit[name] == proposal[name] for name in ("source_fingerprint", "draft_fingerprint"))
            and len(indexed) == len(audit["finding_dispositions"])
            and set(indexed) == {row["id"] for row in checks}
        )
        for row in checks:
            qid = row["question_id"]
            decision = indexed.get(row["id"])
            peers: list[str] | None = None
            if (not valid_scope or decision is None or decision["target"]["id"] != qid
                    or not decision["final_quote"].strip() or decision["final_quote"] not in edits[qid]["prompt"]):
                reason = "invalid_audit"
            elif decision["status"] == "ALREADY_SATISFIED":
                continue
            elif decision["status"] == "UNRESOLVED":
                peers = _corroborating_audit_peers(decision, edits[qid], decisions)
                if peers == []:
                    continue
                reason = "missing_peer" if peers is None else "repeat"
            else:
                reason = "invalid_audit"
            withheld.add(qid)
            audit_rejections[row["id"]] = {
                "question_id": qid, "reason": reason, "peer_ids": sorted(peers or []),
            }
        refined["question_edits"] = [q for q in refined["question_edits"] if q["id"] not in withheld]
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
    return refined, {"conflicts": conflicts, "withheld": sorted(withheld),
                     "audited_replacements": sorted(replacements), "audit_rejections": audit_rejections,
                     "semantic_approval": False}
