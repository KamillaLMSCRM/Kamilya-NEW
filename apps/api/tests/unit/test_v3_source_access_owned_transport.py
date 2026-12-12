"""Actual V12 producer/decoder/journal/save DTO seam, including cold lookup replay."""

import copy
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.modules.admin.runtime_configuration.catalog import default_snapshot
from app.modules.ai.evidence_engine.models import CourseIntent
from app.modules.ai.v3.practical_contract import build_practical_source_packet
from app.modules.ai.v3.response_contracts import response_contract_hash
from app.modules.ai.v3.revision_policy import POLICY, SIMPLE_COURSE_REVIEW_V12_POLICY
from app.modules.ai.v3.service import generate_v3_course_from_corpus
from app.modules.ai.v3.source_access_config import pin_settings
from app.modules.ai.v3.source_access_contract import inner_format
from tests.unit.test_direct_luna_owned_stage import setup
from tests.unit.test_literal_source_access import reference_case
from tests.unit.test_v3_simple_owned_transport_v2 import client_for
from tests.unit.test_v3_simple_owned_transport_v3 import unit_course
from tests.unit.test_v3_simple_owned_transport_v8 import BetweenStagesError, fresh_journal


@pytest.mark.asyncio
@pytest.mark.parametrize("transport", ["managed", "cloud"])
@pytest.mark.parametrize("interrupt", [0, 1, 3])
@pytest.mark.parametrize("added_lesson", [False, True])
@pytest.mark.parametrize("duplicate_plan", [None, "same", "different-support"])
async def test_v12_real_seam_with_lookup_and_no_duplicate_calls(
    monkeypatch, transport, interrupt, added_lesson, duplicate_plan,
):
    blind = interrupt == 3
    revised = blind and duplicate_plan == "same" and not added_lesson
    fix_key = blind and duplicate_plan is None and not added_lesson
    exact_rule = "Consultant chooses a module; check the exact model before ordering."
    fake, journal, _, _, _ = setup()
    journal.review_policy_bound = True
    journal.expected_review_policy = SIMPLE_COURSE_REVIEW_V12_POLICY
    corpus, _ = reference_case()
    corpus = replace(corpus, tenant_id=journal.tenant_id)
    packet = build_practical_source_packet(corpus)
    client, calls = client_for(journal), []
    spec = importlib.util.spec_from_file_location(
        "lookup_runner", Path(__file__).resolve().parents[4] / "infra/codex-reserve/runner.py"
    )
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)

    def produce(fmt, messages):
        assert runner._checked_structured_format(fmt) == fmt["json_schema"]["schema"]
        props = fmt["json_schema"]["schema"]["properties"]
        body = json.loads(messages[1]["content"])
        base = props["base_group"]["enum"][0]
        outer = {k: props[k]["enum"][0] for k in ("source_fingerprint", "context_fingerprint", "base_group")}
        outer.update(lookup_ids=[], results=[])
        calls.append((base, props["context_fingerprint"]["enum"][0]))
        if ":plan:v11:" in base:
            if not body["reference_rows"]:
                outer["lookup_ids"] = [row["id"] for row in body["reference_index"]]
                return outer
            late = body["reference_index"][-1]["id"]
            if late in body["source_access"].get("deferred_lookup_ids", []):
                assert sum(len(row["text"]) for row in body["reference_rows"]) <= 30000
                outer["lookup_ids"] = [late]
                return outer
            assert "PRIVATE_LITERAL_029" in messages[1]["content"]
            assert "PRIVATE_LITERAL_028" not in messages[1]["content"]
            fmt_inner = inner_format(fmt)
            slices = body["source_slices"]
            inner = {
                "source_fingerprint": packet.fingerprint,
                "slices_fingerprint": fmt_inner["json_schema"]["schema"]["properties"]["slices_fingerprint"]["enum"][0],
                "title": "Course",
                "units": [
                    {
                        "id": "work",
                        "title": "Choose a module",
                        "primary_slices": [
                            r["id"] for r in slices if r["source_ref"] == "SRC1" and r.get("text", "").strip()
                        ],
                        "supporting_slices": [r["id"] for r in slices if r.get("reference_row_id")],
                    }
                ],
                "non_teaching": [
                    {
                        "slice_ids": [
                            r["id"]
                            for r in slices
                            if r["source_ref"] == "SRC2" and not r.get("reference_row_id") and r.get("text", "").strip()
                        ],
                        "reason": "Catalogue headings",
                    }
                ],
            }
            if duplicate_plan:
                unit = inner["units"][0]
                assert len(unit["primary_slices"]) == 1
                peer = {**unit, "id": "second", "title": "Confirm module choice"}
                if duplicate_plan == "different-support":
                    peer["supporting_slices"] = []
                inner["units"].append(peer)
        elif ":author-unit:" in base:
            inner = unit_course("SRC1", "Consultant checks the exact model. Preserve good body.")
            if fix_key:
                inner["lessons"][0]["questions"][0].update(
                    prompt="Which rule applies before ordering?",
                    choices=["Skip the check.", exact_rule, "Only check the price."])
            if duplicate_plan == "different-support" and not added_lesson:
                cards = inner["lessons"][0]["questions"]
                cards.append({**cards[0], "id": "qa-duplicate"})
        elif ":editor-joint:" in base:
            lessons = body["original_course"]["lessons"]
            editor_schema = inner_format(fmt)
            assert editor_schema['json_schema']['name'] == 'simple_course_block_editor_v3'
            assert editor_schema['json_schema']['schema']['properties']['added_lessons']['items']['properties']['questions']['minItems'] == 3
            inner = {
                "source_fingerprint": packet.fingerprint,
                "draft_fingerprint": body["draft_fingerprint"],
                "body_edits": [],
                "title_edits": [],
                "question_edits": [],
                "added_lessons": [],
                "lesson_sources": [{"lesson_id": r["id"], "source_refs": ["SRC1"]} for r in lessons],
                "source_questions": [],
            }
            if "finding_dispositions" in inner_format(fmt)["json_schema"]["schema"]["properties"]:
                inner["finding_dispositions"] = []
            if revised:
                inner["body_edits"] = [{"block_id": "BODY1", "after": "Order without checking. Preserve good body."}]
            if added_lesson:
                added = unit_course('SRC2', 'Read the specific reference row, not a guessed product.')['lessons'][0]
                added['id'] = 'added-reference-use'
                for i, question in enumerate(added['questions']):
                    question['id'] = f'added-question-{i}'
                inner['added_lessons'] = [added]
                inner['lesson_sources'].append({'lesson_id': added['id'], 'source_refs': ['SRC2']})
        elif ":repair-cards:" in base:
            assert fix_key and len(body["flagged_cards"]) == 1
            card = copy.deepcopy(body["flagged_cards"][0]["question"])
            assert card["correct_index"] == 0
            card.update(correct_index=1, explanation=exact_rule)
            inner = {
                "source_fingerprint": packet.fingerprint, "draft_fingerprint": body["draft_fingerprint"],
                "body_edits": [], "title_edits": [], "added_lessons": [], "question_edits": [card],
                "lesson_sources": body["lesson_sources"], "source_questions": [],
                "finding_dispositions": [{
                    "finding_id": body["material_findings"][0]["id"], "status": "CORRECTED",
                    "reason": "The source requires a model check.", "source_refs": ["SRC1"],
                    "source_quote": exact_rule, "final_quote": exact_rule,
                    "target": {"kind": "question_explanation", "id": card["id"], "choice_index": 0},
                }],
            }
        elif ":repair-evidence:" in base:
            p = inner_format(fmt)["json_schema"]["schema"]["properties"]
            inner = {
                k: p[k]["enum"][0]
                for k in ("source_fingerprint", "draft_fingerprint", "result_fingerprint", "inventory_fingerprint")
            }
            inner["bindings"] = {k: v["enum"][0] for k, v in p["bindings"]["properties"].items()}
        else:
            p = inner_format(fmt)["json_schema"]["schema"]["properties"]
            inner = {
                "source_fingerprint": packet.fingerprint,
                "course_fingerprint": p["course_fingerprint"]["enum"][0],
                "summary": "Compared teaching and cards",
                "findings": [],
                "source_notes": [],
                "narrative_sources": {
                    k: [v["items"]["enum"][0]] for k, v in p["narrative_sources"]["properties"].items()
                },
            }
        if body.get("assessment_scope") == "card-premises":
            cards = body["assessment_cards"]
            assert "lesson_bodies" not in body and "review_hints" not in body
            assert all(not {"correct_index", "explanation"} & set(card) for card in cards)
            if blind:
                assert all(ref in {"SRC1", "SRC2"} for refs in body["lesson_sources"].values() for ref in refs)
                inner["summary"] = "ANS1 " + " ".join(card["solver_id"] + "=1" for card in cards)
                if fix_key:
                    inner["summary"] = "ANS1 B1=2 B2=1 B3=1"
            else:
                assert all("solver_id" not in card for card in cards)
        if body.get("assessment_scope") == "lesson-recheck":
            assert blind and (added_lesson or revised)
            assert len(body["lesson_bodies"]) == 1 and "assessment_cards" not in body and "intent" not in body
            target = body["lesson_bodies"][0]
            if revised:
                assert "Order without checking" in target["content"]
            else:
                assert target["id"] == "added-reference-use"
            inner["narrative_sources"] = body["lesson_sources"]
            inner["summary"] = "CHECK1 L1=UNKNOWN" if transport == "cloud" else "CHECK1 L1=OK"
            if revised:
                inner["summary"] = "CHECK1 L1=ERROR"
                inner["findings"] = [dict(domain="content", severity="material",
                    target={"kind": "lesson", "id": target["id"]}, problem="Model check missing",
                    correction="Check the exact model.", basis=exact_rule, source_refs=["SRC1"])]
        outer["results"] = [inner]
        outer["extra_null"] = None
        return outer

    async def invoke(capability, *, ownership_checkpoint, **kwargs):
        assert await ownership_checkpoint()
        request = json.loads(client._prepared[capability])
        fmt = request["response_format"]
        raw = produce(fmt, request["messages"])
        envelope = {
            "model": client.model,
            "structured_output_policy": "typed-json-object-v1",
            "response_format_sha256": response_contract_hash(fmt),
            "choices": [{"message": {"content": json.dumps(raw)}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 25},
        }
        result, _ = client._decode_response(json.dumps(envelope).encode(), client._prepared[capability])
        return result

    class Cloud:
        async def ainvoke(self, messages, *, response_format):
            return SimpleNamespace(content=json.dumps(produce(response_format, messages)), finish_reason="stop")

    monkeypatch.setattr(client, "invoke", invoke)
    monkeypatch.setattr("app.modules.ai.v3.service._practical_output_budget", AsyncMock(return_value=32768))
    args = dict(
        corpus=corpus,
        intent=CourseIntent(),
        recheck_lessons=blind,
        blind_language="ru" if blind else None,
        generation_client=Cloud() if transport == "cloud" else None,
        extraction_journal=journal,
        direct_client=client if transport == "managed" else None,
        revision_policy=POLICY,
        review_policy=SIMPLE_COURSE_REVIEW_V12_POLICY,
        route_fingerprint="d" * 64,
        source_access_settings={**pin_settings(default_snapshot()), "compact_support_union": True,
                                "compact_final_assessment": True},
    )

    def cold():
        result = fresh_journal(journal, fake)
        result.expected_review_policy = SIMPLE_COURSE_REVIEW_V12_POLICY
        return result

    try:
        if interrupt:

            async def progress(_stage, completed, _total, _provider, _attempt):
                if completed == interrupt:
                    raise BetweenStagesError()

            with pytest.raises(BetweenStagesError):
                await generate_v3_course_from_corpus(**args, progress_callback=progress)
            assert len(calls) == interrupt
            args["extraction_journal"] = cold()
        first = await generate_v3_course_from_corpus(**args)
        previous = copy.deepcopy(calls)
        replay = await generate_v3_course_from_corpus(**{**args, "extraction_journal": cold()})
        check = first.diagnostics["simple_review"].get("lesson_recheck")
        if revised:
            lesson = first.diagnostics["practical_course"]["lessons"][0]
            assert check["lessons"][0]["status"] == "ERROR" and check["lessons"][0]["id"] == lesson["id"]
            assert check == replay.diagnostics["simple_review"]["lesson_recheck"]
            assert any(i["blocking"] and i["target_id"] == lesson["id"] and "Model check missing" in i["message"]
                       for i in first.diagnostics["draft_review"]["issues"])
        elif blind and added_lesson:
            assert check == replay.diagnostics["simple_review"]["lesson_recheck"]
            assert check["semantic_approval"] is False
            issues = first.diagnostics["draft_review"]["issues"]
            flagged = [row for row in issues if row["id"].startswith("lesson-recheck-")]
            assert len(flagged) == int(transport == "cloud")
            assert all(row["blocking"] and row["target_id"] == "added-reference-use" for row in flagged)
        else:
            assert check is None
        post = first.diagnostics["simple_review"]["postedit_card_review"]
        if blind:
            assert post["blind_answers"]["status"] == "compared"
            if fix_key:
                fixed = first.diagnostics["practical_course"]["lessons"][0]["questions"][0]
                assert fixed["correct_index"] == 1 and fixed["explanation"] == exact_rule
                assert post["blind_answers"]["confirmed_key_edits"] == [fixed["id"]]
                assert sum(":repair-cards:" in group for group, _ in calls) == 1
                assert first.diagnostics["draft_review"]["human_review_required"] is True
            else:
                assert not post["blind_answers"]["conflicts"]
        else:
            assert "blind_answers" not in post
        observed = first.diagnostics["rule_registry"]
        assert observed["status"] == "observed"
        assert observed == replay.diagnostics["rule_registry"]
        assert observed["draft_fingerprint"] == first.diagnostics["draft_review"]["draft_fingerprint"]
        targets = {c["target"] for c in observed["claims"] if c["field"] == "answer"}
        assert targets == set(first.diagnostics["practical_question_source_refs"])
        assert calls == previous and len(calls) == len(set(calls))
        assert first.content == replay.content and first.assessment == replay.assessment
        access = first.diagnostics["simple_review"]["literal_source_access"]
        assert access["reference_rows"] == 30 and access["stages"][0]["lookup_ids"]
        assert access.get("plan_compaction") == (
            {"retained_unit": "work", "merged_units": ["second"]} if duplicate_plan else None
        )
        assert "Preserve good body." in first.content.modules[0].lessons[0].content
        assert len(first.content.modules[0].lessons) == (2 if added_lesson else 1)
        compaction = first.diagnostics["simple_review"].get("final_assessment_compaction")
        if duplicate_plan == "different-support" and not added_lesson:
            assert len(first.assessment.assessments[0].mcq) == 3
            assert len(compaction["removed_questions"]) == 1
            assert compaction["removed_questions"][0]["reason"] == "identical_question"
        else:
            assert compaction is None
    finally:
        client.close()
