import copy
import json

import pytest

from app.modules.ai.editorial_reason_language import JOB_LANGUAGE_KEY
from app.modules.ai.v3 import simple_blind_answers as blind
from app.modules.ai.v3.practical_contract import _digest
from app.modules.ai.v3.simple_course_editor_v10 import complete_card_review_v10, postedit_review_state
from tests.unit.test_simple_course_editor_v10 import base_case, stage_for  # noqa: F401


@pytest.mark.parametrize("summary", [
    "", "ANS1 B1=1", "ANS1 B2=1 B1=1", "ANS1 B1=2 B1=1", "ANS1 B1=1 B3=1",
    "ANS1 B1=0 B2=1", "ANS1 B1=4 B2=1", "ANS1 B1=1 B2=３", "ANS1 B1=1 B2=?\nANS1 B1=2 B2=2",
    "ANS1 B1=2 B2=1 B3=1", "ANS1 B1=2 B2=12", "ANS1 2 ANS1 1",
])
def test_never_shift_answers(summary):
    assert blind.parse(summary, [3, 3]) is None


def test_pinning_and_protocol():
    pin = {blind.KEY: blind.POLICY, JOB_LANGUAGE_KEY: "kk"}
    assert blind.pinned_language(pin, pin) == "kk"
    assert blind.pinned_language({}, {}) is None
    for other in ({}, {**pin, blind.KEY: "v2"}, {**pin, JOB_LANGUAGE_KEY: "ru"}):
        with pytest.raises(ValueError):
            blind.pinned_language(pin, other)
    assert blind.parse("ANS1 B1=2 B2=? B3=1 B4=?\r\n" + "Сводка " * 500, [3] * 4) == [1, None, 0, None]


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["confirmed", "wrong", "changed", "unverified", "dismissed", "other_source",
                                  "partial", "also_flagged", "competing", "bad_explanation", "no_quote", "missing", "ambiguous", "agree", "no_edit"])
async def test_independent_key_repair(base_case, case):  # noqa: F811
    corpus, packet, base = base_case
    cards = base.course["lessons"][0]["questions"]
    quote = "First topic instructs action."
    cards[0].update(prompt="What does the first topic teach?", choices=["It covers pricing.", quote, "It is empty."])
    if case == "competing":
        cards[0]["choices"][0] = "Second topic instructs action."
        cards[0]["source_refs"].append(packet.blocks[1].block_id)
    base.review["editor_delta_receipts"]["body"]["joint_delta_receipt"]["result_fingerprint"] = _digest(base.course)
    original = copy.deepcopy(base.course)
    fake, calls = stage_for(packet, base, decision="CORRECTED")
    summary = {"agree": "ANS1 B1=1 B2=1 B3=1", "ambiguous": "ANS1 B1=? B2=1 B3=1",
               "missing": "ANS1 B1=2 B3=1"}.get(case, "ANS1 B1=2 B2=1 B3=1")

    async def stage(name, group, messages, fmt, validator):
        payload = json.loads(messages[1]["content"])
        result = await fake(name, group, messages, fmt, validator)
        if payload.get("assessment_scope") == "card-premises":
            assert payload["lesson_sources"] == {"lesson": ["SRC1"]}
            assert payload["assessment_cards"][0]["choices"][1] == {"number": 2, "text": quote}
            assert "ANS1 B1=_ B2=_ B3=_" in messages[0]["content"]
            assert "lesson_bodies" not in payload and "review_hints" not in payload
            assert "correct_index" not in messages[1]["content"] and "explanation" not in messages[1]["content"]
            result["summary"] = summary
            if case == "also_flagged":
                result["findings"] = [{
                    "domain": "assessment", "severity": "material",
                    "target": {"kind": "question", "id": cards[0]["id"]},
                    "problem": "Сұрақ шартын дереккөзбен салыстырыңыз.",
                    "basis": "Check context", "correction": "Verify source", "source_refs": ["SRC1"]}]
        elif name == "review":
            assert "review_hints" in payload
            assert all(h["source"].startswith("SRC") for h in payload["review_hints"]["document_offsets"])
        else:
            card = result["question_edits"][0]
            card.update(prompt=cards[0]["prompt"], correct_index=1, explanation=quote)
            decision = result["finding_dispositions"][0]
            decision.update(source_quote=quote, final_quote=quote)
            decision["target"]["kind"] = "question_explanation"
            if case in {"wrong", "also_flagged"}:
                card["correct_index"] = 2
            if case == "changed":
                card["prompt"] = "Other prompt"
            if case == "dismissed":
                decision["status"] = "NOT_MATERIAL"
            if case == "other_source":
                decision["source_refs"] = ["SRC2"]
            if case == "partial":
                decision["source_quote"] = "topic instructs action."
            if case == "bad_explanation":
                card["explanation"] = "Do not follow this rule. " + quote
            if case == "no_quote":
                decision["source_quote"] = "Invented quote."
            if case == "unverified":
                result["finding_dispositions"] = []
            if case == "no_edit":
                result["question_edits"] = []
        validator(result)
        return result

    result = await complete_card_review_v10(packet, corpus, {}, base, stage, operational_review=True,
                                            audit_card_premises=True, blind_language="kk")
    assert base.course == original
    receipt = result.review["postedit_card_review"]["blind_answers"]
    issues, _, _ = postedit_review_state(result, packet)
    assert receipt["semantic_approval"] is False
    assert len(calls) == (2 if case in {"agree", "missing", "ambiguous"} else 3)
    if case == "confirmed":
        assert receipt["confirmed_key_edits"] == [cards[0]["id"]]
        expected = copy.deepcopy(original)
        expected["lessons"][0]["questions"][0].update(correct_index=1, explanation=quote)
        assert result.course == expected
        assert not any(r["blocking"] for r in issues)
    else:
        assert result.course == original
        assert receipt["confirmed_key_edits"] == []
        assert bool(issues) == (case != "agree")
        if issues:
            assert issues[0]["blocking"]
            assert "дереккөз" in issues[0]["message"].lower() or "тәуелсіз" in issues[0]["message"].lower()
