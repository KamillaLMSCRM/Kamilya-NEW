import copy
import json

import pytest

from app.modules.ai.v3.practical_contract import _digest, build_practical_source_packet
from app.modules.ai.v3.simple_course_editor import SimpleCourseResult
from app.modules.ai.v3.simple_course_editor_v10 import complete_card_review_v10, postedit_review_state
from app.modules.ai.v3.simple_editor_findings import compile_finding_dispositions, inventory
from tests.unit.test_v3_simple_owned_transport_v3 import synthetic_corpus, unit_course


@pytest.fixture
def base_case():
    corpus = synthetic_corpus("tenant", mixed_origin=True)
    packet = build_practical_source_packet(corpus)
    image = "![Caption a](source-asset:asset-" + "a" * 64 + ")"
    draft = unit_course(packet.blocks[0].block_id, "Preserved lesson.\n\n" + image)
    original = copy.deepcopy(draft)
    original["lessons"][0]["questions"][2]["prompt"] = "Parent correction"
    sources = [{"lesson_id": original["lessons"][0]["id"], "source_refs": [packet.blocks[0].block_id]}]
    receipt = {
        "application_status": "applied",
        "joint_delta_receipt": {
            "source_fingerprint": packet.fingerprint,
            "draft_fingerprint": _digest(draft),
            "result_fingerprint": _digest(original),
        },
    }
    parent = {
        "source_fingerprint": packet.fingerprint,
        "draft_fingerprint": _digest(draft),
        "unverified_source_questions": [],
        "unapplied_review_findings": [],
        "review_finding_dispositions": [],
    }
    base = SimpleCourseResult(
        draft=draft,
        course=original,
        plan={},
        source_questions=[],
        changes=[],
        review={"editor_delta_receipts": {"body": receipt}, "revision_receipt": parent, "proposals": []},
        lesson_sources=sources,
    )
    return corpus, packet, base


def stage_for(packet, base, *, findings=None, edit=True, bad_edit=False, source_note=False, decision=None):
    calls = []

    async def stage(name, group, messages, fmt, validator):
        calls.append((name, group))
        payload = json.loads(messages[1]["content"])
        if ":review-bank:" in group:
            value = {
                "source_fingerprint": packet.fingerprint,
                "course_fingerprint": _digest(base.course),
                "summary": "Literal comparison",
                "findings": copy.deepcopy(findings or []),
                "source_notes": [],
                "narrative_sources": {lesson["id"]: ["SRC2"] for lesson in base.course["lessons"]},
            }
        else:
            assert ":repair-cards:" in group
            card = copy.deepcopy(payload["flagged_cards"][0]["question"])
            if bad_edit:
                body_edits = [{"block_id": "BODY1", "after": "discarded body"}]
            else:
                body_edits = []
            if edit:
                card["prompt"] = "Corrected card prompt"
            value = {
                "source_fingerprint": packet.fingerprint,
                "draft_fingerprint": _digest(base.course),
                "body_edits": body_edits,
                "title_edits": [],
                "added_lessons": [],
                "question_edits": [card] if edit else [],
                "lesson_sources": payload["lesson_sources"],
                "source_questions": [{"question": "Editor speculation", "source_refs": ["SRC1"]}]
                if source_note
                else [],
                "finding_dispositions": [],
            }
            if decision:
                value["finding_dispositions"] = [
                    {
                        "finding_id": payload["material_findings"][0]["id"],
                        "status": decision,
                        "reason": "Source supports it",
                        "source_refs": ["SRC1"],
                        "source_quote": packet.blocks[0].text.strip(),
                        "target": {"kind": "question_prompt", "id": card["id"], "choice_index": 0},
                        "final_quote": card["prompt"],
                    }
                ]
        validator(value)
        return value

    return stage, calls


def finding(qid, problem="First problem"):
    return {
        "domain": "assessment",
        "severity": "material",
        "target": {"kind": "question", "id": qid},
        "problem": problem,
        "basis": "Source comparison",
        "correction": "Check this card",
        "source_refs": ["SRC1"],
    }


@pytest.mark.asyncio
async def test_operational_review_repairs_equivalent_percentage_choices_even_if_model_missed_them(base_case):
    corpus, packet, base = base_case
    question = base.course["lessons"][0]["questions"][0]
    question["prompt"] = "Which values belong in the Units and Threshold columns?"
    question["choices"] = ["120 units and 12.50%", "120 units and 12.5%", "12.50 units and 120%"]
    question["correct_index"] = 0
    base.review["editor_delta_receipts"]["body"]["joint_delta_receipt"]["result_fingerprint"] = _digest(base.course)
    replay, calls = stage_for(packet, base)

    async def stage(name, group, messages, fmt, validator):
        if name == "review":
            return await replay(name, group, messages, fmt, validator)
        payload = json.loads(messages[1]["content"])
        assert len(payload["flagged_cards"]) == 1
        assert payload["flagged_cards"][0]["question"]["id"] == question["id"]
        value = await replay(name, group, messages, fmt, validator)
        value["question_edits"][0]["choices"][1] = "120 units and 10.25%"
        validator(value)
        return value

    result = await complete_card_review_v10(packet, corpus, {}, base, stage, operational_review=True)
    assert [name for name, _ in calls] == ["review", "repair"]
    expected = copy.deepcopy(base.course)
    expected["lessons"][0]["questions"][0]["prompt"] = "Corrected card prompt"
    expected["lessons"][0]["questions"][0]["choices"][1] = "120 units and 10.25%"
    assert result.course == expected


@pytest.mark.asyncio
async def test_operational_stem_review_can_repair_a_premise_without_exposing_answers_or_lesson_bodies(base_case):
    corpus, packet, base = base_case
    question = base.course["lessons"][0]["questions"][0]
    normal, _ = stage_for(packet, base)
    premise, _ = stage_for(packet, base, findings=[finding(question["id"], "Incorrect scenario actor")])
    seen = []

    async def stage(name, group, messages, fmt, validator):
        payload = json.loads(messages[1]["content"])
        if payload.get("assessment_scope") == "card-premises":
            assert "lesson_bodies" not in payload
            assert {key for card in payload["assessment_cards"] for key in card}.isdisjoint(
                {"correct_index", "explanation"},
            )
            assert payload["assessment_cards"][0]["prompt"] == question["prompt"]
            seen.append("premises")
            return await premise(name, group, messages, fmt, validator)
        seen.append(name)
        return await normal(name, group, messages, fmt, validator)

    result = await complete_card_review_v10(
        packet, corpus, {}, base, stage, operational_review=True, audit_card_premises=True,
    )
    assert seen == ["review", "premises", "repair"]
    actual = result.course["lessons"][0]
    expected = base.course["lessons"][0]
    assert actual["content"] == expected["content"]
    assert actual["questions"][1:] == expected["questions"][1:]
    assert actual["questions"][0]["prompt"] == "Corrected card prompt"


@pytest.mark.asyncio
async def test_clean_bank_keeps_course_and_skips_correction(base_case):
    corpus, packet, base = base_case
    source_question = {"question": "Existing source hold", "source_refs": [packet.blocks[0].block_id]}
    base.source_questions.append(source_question)
    stage, calls = stage_for(packet, base)
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, observations, source_hold = postedit_review_state(result, packet)
    assert len(calls) == 1 and result.course == base.course and result.lesson_sources == base.lesson_sources
    assert result.source_questions == [source_question] and not issues and not observations and not source_hold


@pytest.mark.asyncio
async def test_safe_card_fix_retains_distinct_findings_and_upstream_holds(base_case):
    corpus, packet, base = base_case
    qid = base.course["lessons"][0]["questions"][0]["id"]
    base.source_questions.append({"question": "Prior source question", "source_refs": [packet.blocks[0].block_id]})
    base.review["revision_receipt"]["unverified_source_questions"].append({"id": "prior", "question": "Prior hold"})
    source_finding = {
        "domain": "source",
        "severity": "material",
        "target": {"kind": "source", "id": "SRC1"},
        "problem": "Reviewer source uncertainty",
        "basis": "Source",
        "correction": "Review",
        "source_refs": ["SRC1"],
    }
    stage, calls = stage_for(
        packet,
        base,
        findings=[finding(qid), finding(qid, "Second problem"), source_finding],
        source_note=True,
        decision="CORRECTED",
    )
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, observations, source_hold = postedit_review_state(result, packet)
    assert len(calls) == 2 and source_hold
    assert result.source_questions == base.source_questions and result.lesson_sources == base.lesson_sources
    assert (
        result.review["revision_receipt"]["unverified_source_questions"]
        == base.review["revision_receipt"]["unverified_source_questions"]
    )
    assert result.course["lessons"][0]["content"] == base.course["lessons"][0]["content"]
    assert result.course["lessons"][0]["title"] == base.course["lessons"][0]["title"]
    assert result.course["lessons"][0]["questions"][1:] == base.course["lessons"][0]["questions"][1:]
    qissues = [i for i in [*issues, *observations] if i["target_id"] == qid]
    assert len(qissues) == 2 and len({i["id"] for i in qissues}) == 2
    assert any(not i["blocking"] for i in qissues) and any(i["blocking"] for i in qissues)
    assert all(i['blocking'] for i in issues) and all(not i['blocking'] for i in observations)
    assert any(o["message"] == "Editor speculation" and not o["blocking"] for o in observations)


@pytest.mark.asyncio
async def test_out_of_scope_correction_preserves_course_and_exposes_blocker(base_case):
    corpus, packet, base = base_case
    qid = base.course["lessons"][0]["questions"][0]["id"]
    stage, _ = stage_for(packet, base, findings=[finding(qid)], bad_edit=True)
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, _, _ = postedit_review_state(result, packet)
    assert result.course == base.course and result.review["postedit_card_review"]["application_status"] == "unapplied"
    assert any(i["blocking"] and i["target_id"] == qid for i in issues)


@pytest.mark.asyncio
async def test_noop_not_material_is_unverified_model_claim(base_case):
    corpus, packet, base = base_case
    qid = base.course["lessons"][0]["questions"][0]["id"]
    stage, _ = stage_for(packet, base, findings=[finding(qid)], edit=False, decision="NOT_MATERIAL")
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, observations, _ = postedit_review_state(result, packet)
    assert result.course == base.course and not issues and len(observations) == 1 and not observations[0]["blocking"]
    assert observations[0]["evidence"]["unverified"] and not observations[0]["evidence"]["semantic_approval"]


@pytest.mark.asyncio
async def test_unsupported_body_finding_does_not_block_scoped_card_fix_or_disappear(base_case):
    corpus, packet, base = base_case
    qid = base.course["lessons"][0]["questions"][0]["id"]
    body = {
        "domain": "content",
        "severity": "material",
        "target": {"kind": "lesson", "id": base.course["lessons"][0]["id"]},
        "problem": "Body claim",
        "basis": "Source",
        "correction": "Review",
        "source_refs": ["SRC1"],
    }
    stage, _ = stage_for(packet, base, findings=[finding(qid), body])
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, _, _ = postedit_review_state(result, packet)
    assert result.course["lessons"][0]["questions"][0]["prompt"] == "Corrected card prompt"
    assert any(i["blocking"] and "Body claim" in i["message"] for i in issues)


@pytest.mark.asyncio
async def test_prior_question_disposition_revalidates_after_edit_and_body_claim_survives(base_case):
    corpus, packet, base = base_case
    q = base.draft["lessons"][0]["questions"][0]
    lesson = base.draft["lessons"][0]
    ref = packet.blocks[0].block_id
    previous = {
        "findings": [
            {
                "domain": "assessment",
                "severity": "material",
                "target": {"kind": "question", "id": q["id"]},
                "problem": "Prior card",
                "basis": "Source",
                "correction": "Check",
                "source_refs": [ref],
            },
            {
                "domain": "content",
                "severity": "material",
                "target": {"kind": "lesson", "id": lesson["id"]},
                "problem": "Prior body",
                "basis": "Source",
                "correction": "Check",
                "source_refs": [ref],
            },
        ]
    }
    rows = inventory(packet.fingerprint, _digest(base.draft), [("prior", previous)])
    source_quote = packet.blocks[0].text.strip()
    decisions = [
        {
            "finding_id": rows[0]["id"],
            "status": "ALREADY_SATISFIED",
            "reason": "Present",
            "source_refs": [ref],
            "source_quote": source_quote,
            "target": {"kind": "question_prompt", "id": q["id"], "choice_index": 0},
            "final_quote": q["prompt"],
        },
        {
            "finding_id": rows[1]["id"],
            "status": "ALREADY_SATISFIED",
            "reason": "Present",
            "source_refs": [ref],
            "source_quote": source_quote,
            "target": {"kind": "lesson_content", "id": lesson["id"], "choice_index": 0},
            "final_quote": "Preserved lesson.",
        },
    ]
    old = compile_finding_dispositions(rows, decisions, packet, base.draft, base.course)
    assert all(row["model_resolved"] for row in old)
    base.review["revision_receipt"]["review_finding_dispositions"] = old
    stage, _ = stage_for(packet, base, findings=[finding(q["id"])])
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    receipt = result.review["revision_receipt"]
    current = receipt["review_finding_dispositions"]
    assert not current[0]["model_resolved"] and current[1]["model_resolved"]
    assert all(row["result_fingerprint"] == _digest(result.course) for row in current)
    assert any(row["finding"]["problem"] == "Prior card" for row in receipt["unapplied_review_findings"])
    assert receipt["pre_postedit_finding_dispositions"] == old


@pytest.mark.asyncio
@pytest.mark.parametrize("fault", ["source", "draft", "before", "question", "body", "sources"])
async def test_tampered_postedit_ancestry_fails(base_case, fault):
    corpus, packet, base = base_case
    qid = base.course["lessons"][0]["questions"][0]["id"]
    stage, _ = stage_for(packet, base, findings=[finding(qid)])
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    result = copy.deepcopy(result)
    post = result.review["postedit_card_review"]
    if fault == "source":
        post["source_fingerprint"] = "0" * 64
    elif fault == "draft":
        post["pipeline_draft_fingerprint"] = "0" * 64
    elif fault == "before":
        post["reviewed_course_fingerprint"] = "0" * 64
    elif fault == "question":
        post["before_questions"][qid]["prompt"] += " tamper"
    elif fault == "body":
        result.course["lessons"][0]["content"] += " tamper"
    else:
        result.lesson_sources[0]["source_refs"] = [packet.blocks[1].block_id]
    with pytest.raises(ValueError):
        postedit_review_state(result, packet)


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["question", "lesson", "course"])
async def test_unsupported_source_target_stays_visible_beside_safe_card_fix(base_case, kind):
    corpus, packet, base = base_case
    lesson = base.course["lessons"][0]
    qid = lesson["questions"][0]["id"]
    unsupported = finding(qid, "Unsupported source-target finding")
    unsupported["domain"] = "source"
    unsupported["target"] = {
        "kind": kind,
        "id": qid if kind == "question" else lesson["id"] if kind == "lesson" else "course",
    }
    stage, _ = stage_for(packet, base, findings=[finding(qid), unsupported], decision="CORRECTED")
    result = await complete_card_review_v10(packet, corpus, {}, base, stage)
    issues, _, source_hold = postedit_review_state(result, packet)
    assert result.course["lessons"][0]["questions"][0]["prompt"] == "Corrected card prompt"
    assert result.review["postedit_card_review"]["application_status"] == "applied"
    matching = [row for row in issues if "Unsupported source-target finding" in row["message"]]
    assert len(matching) == 1 and matching[0]["blocking"] and matching[0]["evidence"]["unverified"]
    assert not source_hold
    assert result.course["lessons"][0]["content"] == lesson["content"]
    assert result.course["lessons"][0]["questions"][1:] == lesson["questions"][1:]


@pytest.mark.asyncio
@pytest.mark.parametrize("followup", [
    "distinct", "audit_rejects", "audit_false_alarm", "audit_has_edit",
    "repeat", "foreign_teaching", "peer_change", "own_support", "foreign_support", "support_only",
])
async def test_postedit_reserves_peer_and_requires_teaching_for_repeat_replacement(base_case, followup, monkeypatch):
    from app.modules.ai.v3 import simple_postedit_distinct
    from app.modules.ai.v3.practical_model_view import PracticalModelView

    corpus, packet, base = base_case
    lesson = base.course["lessons"][0]
    target, reserved, wider = lesson["questions"]
    lesson["content"] = "Record a rejected batch in the quality register before closing the inspection."
    with_support = followup in {"own_support", "foreign_support", "support_only"}
    if with_support:
        shared = "Record only actions that actually took place."
        lesson["content"] += " " + shared
        classify = simple_postedit_distinct._lesson_teaching

        def lesson_teaching(course, lesson_ids):
            comparison = {"id": "other", "content": shared}
            return classify({"lessons": [*course["lessons"], comparison]}, lesson_ids | {"other"})

        monkeypatch.setattr(simple_postedit_distinct, "_lesson_teaching", lesson_teaching)
    target["prompt"] = "What does the section say about the end of a shift?"
    reserved["prompt"] = "What should you check before handing the current shift over?"
    wider["prompt"] = "Who verifies the identification number before admission?"
    base.review["editor_delta_receipts"]["body"]["joint_delta_receipt"]["result_fingerprint"] = _digest(base.course)
    replay, calls = stage_for(packet, base, findings=[finding(target["id"], "Repeated question")], decision="CORRECTED")
    visible = []
    audits = []

    async def stage(name, group, messages, fmt, validator):
        payload = json.loads(messages[1]["content"])
        if payload.get("repeat_audit_only"):
            calls.append((name, group))
            audits.append(payload)
            assert {card["id"] for card in payload["final_bank"]} == {target["id"], reserved["id"], wider["id"]}
            assert all("choices" not in card for card in payload["final_bank"])
            value = {
                **{key: payload[key] for key in ("source_fingerprint", "draft_fingerprint", "lesson_sources")},
                **{key: [] for key in ("body_edits", "title_edits", "added_lessons", "source_questions")},
                "question_edits": [PracticalModelView(packet).encode(target)] if followup == "audit_has_edit" else [],
                "finding_dispositions": [{
                    "finding_id": payload["material_findings"][0]["id"],
                    "status": "UNRESOLVED" if followup in {"audit_rejects", "audit_false_alarm"} else "ALREADY_SATISFIED",
                    "reason": f"Potential repeat of {reserved['id']}." if followup == "audit_false_alarm"
                              else "The replacement tests the rejected-batch recording rule.",
                    "source_quote": "", "source_refs": [],
                    "target": {"kind": "question_prompt", "id": target["id"], "choice_index": 0},
                    "final_quote": "Where do you record a rejected batch",
                }],
            }
            validator(value)
            return value
        value = await replay(name, group, messages, fmt, validator)
        if name == "review":
            return value
        card = value["question_edits"][0]
        if "duplicate_pairs" not in payload:
            card.update(prompt=reserved["prompt"], choices=reserved["choices"], correct_index=reserved["correct_index"])
        else:
            visible.append(payload)
            assert payload["duplicate_pairs"] == {target["id"]: [reserved["id"]]}
            assert payload["flagged_cards"][0]["question"]["prompt"] == reserved["prompt"]
            assert {row["question"]["id"] for row in payload["proposed_bank_comparison"]} == {
                target["id"], reserved["id"],
            }
            own_teaching = payload["own_lesson_teaching"][lesson["id"]]
            if with_support:
                assert own_teaching == [{"id": "TEACH-1", "text": lesson["content"].removesuffix(" " + shared)}]
                assert payload["own_lesson_support"][lesson["id"]] == [{"id": "SUPPORT-1", "text": shared}]
            else:
                assert own_teaching == [{"id": "TEACH-1", "text": lesson["content"]}]
            if followup == "repeat":
                card["prompt"] = reserved["prompt"]
            else:
                card["prompt"] = "Where do you record a rejected batch before closing the inspection?"
                card["choices"] = ["In the quality register", "In the staffing record", "In the delivery note"]
                card["correct_index"] = 0
            if followup == "peer_change":
                card["id"] = reserved["id"]
            reasons = {
                "foreign_teaching": "[TEACH-9] Outside wording the learner never saw.",
                "own_support": "[TEACH-1] [SUPPORT-1] apply the reporting rule.",
                "foreign_support": "[TEACH-1] [SUPPORT-2] apply the wrong lesson rule.",
                "support_only": "[SUPPORT-1] only gives the shared rule.",
            }
            value["finding_dispositions"][0]["reason"] = reasons.get(
                followup, "TEACH-1 supports the section-specific record.",
            )
        value["finding_dispositions"][0]["final_quote"] = card["prompt"]
        validator(value)
        return value

    result = await complete_card_review_v10(packet, corpus, {}, base, stage, repair_card_repeats=True)
    expected_audit = followup in {"distinct", "audit_rejects", "audit_false_alarm", "audit_has_edit", "own_support"}
    assert len(visible) == 1 and len(audits) == int(expected_audit)
    assert [name for name, _ in calls] == ["review", "repair", "repair"] + ["repair"] * expected_audit
    assert len({group for _, group in calls}) == len(calls)
    out = result.course["lessons"][0]
    assert out["content"] == lesson["content"] and out["questions"][1:] == lesson["questions"][1:]
    receipt = result.review["postedit_card_review"]["repeat_repair"]
    assert receipt["conflicts"] == {target["id"]: [reserved["id"]]}
    if followup in {"audit_rejects", "audit_has_edit"}:
        finding_id = audits[0]["material_findings"][0]["id"]
        assert receipt["audit_rejections"] == {
            finding_id: {
                "question_id": target["id"],
                "reason": "missing_peer" if followup == "audit_rejects" else "invalid_audit",
                "peer_ids": [],
            },
        }
    else:
        assert receipt["audit_rejections"] == {}
    if followup in {"distinct", "audit_false_alarm", "own_support"}:
        assert out["questions"][0]["prompt"].startswith("Where do you record")
        assert not receipt["withheld"]
    else:
        assert out["questions"][0] == target
        assert receipt["withheld"] == [target["id"]]
        issues, _, _ = postedit_review_state(result, packet)
        assert any(item.get("target_id") == target["id"] for item in issues)


def test_repeat_projection_preserves_different_numeric_scenarios(base_case):
    from app.modules.ai.v3.simple_postedit_distinct import repeat_conflicts

    _, _, base = base_case
    first, second, third = base.course["lessons"][0]["questions"]
    first["prompt"] = "The pressure reads 2,3 bar before starting. What does the operator do?"
    first["choices"][first["correct_index"]] = "Stop the pump and tell the shift supervisor."
    second["prompt"] = "Which form should be signed when a shift ends?"
    third["prompt"] = "The pressure reads 2.5 bar before starting. What does the operator do?"
    proposal = {**first, "id": second["id"], "prompt": "Before starting the pressure reads 2.3 bar. What does the operator do?"}
    assert repeat_conflicts(base.course, [proposal]) == {second["id"]: [first["id"]]}
    assert repeat_conflicts(base.course, [{**proposal, "prompt": proposal["prompt"].replace("2.3", "2.4")}]) == {}


def test_repeat_projection_catches_same_check_across_disjoint_source_refs(base_case):
    from app.modules.ai.v3.simple_postedit_distinct import repeat_conflicts

    _, _, base = base_case
    first, second, third = base.course["lessons"][0]["questions"]
    first["prompt"] = "Перед завершением этапа допуска какая проверка записи в ОП-1 предусмотрена?"
    first["choices"][first["correct_index"]] = "Проверить читаемость, наличие времени и соответствие записи наблюдению."
    first["explanation"] = "Запись проверяют на читаемость, наличие времени и соответствие наблюдению."
    first["source_refs"] = ["source-1"]
    proposal = {
        **first, "id": second["id"], "source_refs": ["source-5"],
        "prompt": "Перед завершением этапа пуска под нагрузкой что проверить в записи ОП-5?",
        "choices": ["Читаемость, наличие времени и соответствие записи наблюдению.", "Передать форму", "Уведомить смену"],
        "correct_index": 0,
    }
    assert repeat_conflicts(base.course, [proposal]) == {second["id"]: [first["id"]]}
    paraphrase = {
        **proposal, "prompt": "Перед завершением этапа допуска оператор проверяет запись в ОП-5. Каким требованиям она должна соответствовать?",
        "choices": ["Быть читаемой, содержать время и соответствовать наблюдению.", "Передать форму", "Уведомить смену"],
        "explanation": "Перед завершением этапа проверяют читаемость записи, наличие времени и её соответствие наблюдению.",
    }
    assert repeat_conflicts(base.course, [paraphrase]) == {second["id"]: [first["id"]]}
    assert repeat_conflicts(base.course, [{
        **proposal, "prompt": "Перед завершением этапа пуска под нагрузкой через 20 секунд что проверить в записи ОП-5?",
    }]) == {}
    assert third["id"] != proposal["id"]


@pytest.mark.parametrize(
    ("variation", "repeated"),
    [
        ("confirmed checklist item", True),
        ("different action", False),
        ("different starting condition", False),
        ("different numeric limit", False),
        ("different lesson", False),
        ("missing shared phrase", False),
        ("same words in a different phrase", False),
    ],
)
def test_repeat_audit_corroborates_short_checklist_key(variation, repeated):
    from app.modules.ai.v3.simple_postedit_distinct import _corroborating_audit_peers

    replacement = {
        "id": "replacement",
        "prompt": (
            "Пол сухой; обходчик уже проверил свободный выход и целостность ограждений, "
            "но ещё не проверил доступ к выключателю. Какой пункт проверки остаётся?"
        ),
        "choices": ["Доступ к выключателю."],
        "correct_index": 0,
    }
    own = {"id": replacement["id"], "lesson_id": "inspection"}
    peer = {
        "id": "peer",
        "lesson_id": "inspection",
        "premise": "Пол сухой. Что дежурный обходчик должен проверить перед пуском насосов и отметить в листе ОП-2?",
        "correct_answer": "Свободный выход, целостность ограждений и доступ к выключателю.",
    }
    decision = {"reason": "Повторяет peer: обе карточки про контроль сухого помещения, включая доступ к выключателю."}
    if variation == "different action":
        replacement["choices"] = ["Отметить свободный выход."]
    elif variation == "different starting condition":
        peer["premise"] = "Что оформляет инструктор при отказе в допуске после обучения?"
    elif variation == "different numeric limit":
        replacement["prompt"] += " Прошло 20 секунд."
        peer["premise"] += " Прошло 60 секунд."
    elif variation == "different lesson":
        peer["lesson_id"] = "authorization"
    elif variation == "missing shared phrase":
        decision["reason"] = "Повторяет peer по общей тематике."
    elif variation == "same words in a different phrase":
        peer["correct_answer"] = "Доступ к площадке, целостность ограждений и указатель к выключателю."

    assert _corroborating_audit_peers(decision, replacement, [own, peer]) == (["peer"] if repeated else [])


def test_followup_prefers_teaching_specific_to_each_lesson():
    from app.modules.ai.v3.simple_postedit_distinct import _lesson_teaching

    course = {"lessons": [
        {"id": "a", "content": "Проверить читаемость и время записи в ОП-1. При проливе перекрыть проход."},
        {"id": "b", "content": "Проверить читаемость и время записи в ОП-7. При отказе сообщить начальнику смены."},
    ]}
    teaching, support = _lesson_teaching(course, {"a"})
    assert teaching == {"a": [{"id": "TEACH-1", "text": "При проливе перекрыть проход."}]}
    assert support == {"a": [{"id": "SUPPORT-1", "text": "Проверить читаемость и время записи в ОП-1."}]}
    course["lessons"][0]["content"] += " При давлении 2,4 бар выполнить обычную проверку пуска."
    course["lessons"][1]["content"] += " При давлении 1,8 бар выполнить обычную проверку пуска."
    teaching, _ = _lesson_teaching(course, {"a"})
    assert [item["text"] for item in teaching["a"]] == [
        "При проливе перекрыть проход.", "При давлении 2,4 бар выполнить обычную проверку пуска.",
    ]


def test_cross_lesson_repeat_recognizes_same_empty_field_rule():
    from app.modules.ai.v3.simple_postedit_distinct import _matches_decision

    first = {
        "prompt": "Начальник смены проверил удостоверение, подписал допуск и передал оператору ключи. "
                  "Поле о выполненном действии в ОП-1 осталось пустым. Что можно заключить по этой отметке?",
        "choices": ["Записи об этом действии нет; поле само по себе не подтверждает "
                    "его выполнение или разрешение продолжать работу."],
        "correct_index": 0, "source_refs": ["source-1"],
        "explanation": "Пустое поле означает отсутствие записи и не подтверждает ни выполнение действия, "
                       "ни разрешение продолжать работу.",
    }
    second = {
        "prompt": "В листе ОП-2 поле результата проверки помещения осталось пустым. Коллега говорит, "
                  "что осмотр уже провели. Можно ли считать проверку выполненной и запуск разрешённым?",
        "choices": ["Нет. Пустое поле не подтверждает выполнение проверки или разрешение продолжать работу."],
        "correct_index": 0, "source_refs": ["source-2"],
        "explanation": "Пустое поле означает отсутствие записи. По нему нельзя заключить, что проверка "
                       "выполнена или что работы разрешено продолжать.",
    }
    assert _matches_decision(first, second)


def test_example_clock_values_do_not_hide_repeated_handover_decision():
    from app.modules.ai.v3.simple_postedit_distinct import _matches_decision

    first = {
        "prompt": "Участок фактически передают новой смене. Как оформить отметку, сохранив сведения для сверки?",
        "choices": ["Указать время фактической передачи и сохранить предыдущую запись для сверки."],
        "correct_index": 0, "source_refs": ["source-1"],
        "explanation": "Новая отметка должна относиться ко времени фактической передачи, "
                       "а предыдущая запись сохраняется для сверки.",
    }
    second = {
        **first,
        "prompt": "При передаче участка другой смене отметку внесли в 06:55, но фактически участок "
                  "передали в 07:10. Как оформить новую отметку?",
        "choices": ["Указать время фактической передачи — 07:10 — и сохранить предыдущую запись для сверки."],
    }
    assert _matches_decision(first, second)
    assert not _matches_decision(first, {**second, "explanation": "В регламенте дано точное время 07:10."})
