import copy
import json

import pytest

from app.modules.admin.runtime_configuration.catalog import default_snapshot
from app.modules.ai.v3.simple_branch_consistency import _nearest, reconcile_branch_outputs
from app.modules.ai.v3.simple_course_editor import SimpleCourseResult
from app.modules.ai.v3.simple_joint_related_source import companion_branch_targets
from app.modules.ai.v3.source_access_config import checked_settings, pin_settings
from tests.unit.test_literal_source_access import reference_case
from tests.unit.test_v3_simple_owned_transport_v3 import unit_course


@pytest.mark.parametrize(
    ("body", "exception"),
    [
        ("Срок хранения 30 дней", "кроме случаев досрочного возврата"),
        ("Сақтау мерзімі 30 күн", "немесе шарттағы арнайы мерзім қолданылады"),
    ],
)
def test_short_literal_must_match_the_whole_statement(body, exception):
    rows = [{"id": "other", "text": "Общее время 30 дней."}, {"id": "own", "text": body + "."}]
    clause = [{"quote": body + "."}]
    assert _nearest(rows, clause, 8) == [rows[1]]
    assert _nearest(rows, clause, 8, exact_short=False) == []
    assert _nearest(rows, [{"quote": "30"}], 8) == []
    payload = {
        "companion_source_refs": ["SRC1"],
        "source_blocks": [{"id": "SRC1", "segments": [{"text": body + ", " + exception}]}],
        "original_course": {"lessons": [{"id": "L", "title": "Scope", "body_blocks": rows}]},
    }
    assert not companion_branch_targets(payload, {"body_edits": []})
    targets = companion_branch_targets(payload, {"body_edits": []}, exact_short=True)
    assert [target["block_id"] for _, target in targets] == ["own"]


def test_scope_is_pinned_and_existing_job_stays_legacy():
    pinned = pin_settings(default_snapshot())
    assert checked_settings(pinned)["trace_branch_scope"] is True
    del pinned["trace_branch_scope"]
    assert "trace_branch_scope" not in checked_settings(pinned)
    with pytest.raises(ValueError):
        checked_settings({**pinned, "trace_branch_scope": "false"})


@pytest.mark.asyncio
async def test_short_corrected_body_and_linked_cards_reach_actual_validator():
    _, packet = reference_case()
    ref = packet.blocks[0].block_id
    course = unit_course(ref, "Срок хранения 30 дней.")
    saved = copy.deepcopy(course)
    result = SimpleCourseResult(course, course, {}, [], [], {}, [{"lesson_id": "lesson", "source_refs": [ref]}])
    calls = []

    async def counted():
        calls.append("planned")

    async def stage(name, group, messages, fmt, validate):
        payload = json.loads(messages[1]["content"])
        assert name == "repair" and ":branch-review:" in group
        assert payload["paragraphs"][0]["text"] == course["lessons"][0]["content"]
        assert [q["id"] for q in payload["assessment_cards"]] == ["q0", "q1", "q2"]
        calls.append("validated")
        reply = {key: payload[key] for key in ("source_fingerprint", "draft_fingerprint")}
        reply.update(
            body_edits=[], question_edits=[], title_edits=[], lesson_sources=[], added_lessons=[], source_questions=[]
        )
        validate(reply)
        return reply

    clauses = [{"source_ref": "SRC1", "quote": "Срок хранения не должен превышать месяца."}]
    assert await reconcile_branch_outputs(packet, result, clauses, stage, counted) is result
    assert await reconcile_branch_outputs(packet, result, [], stage, counted, touched=set()) is result
    assert calls == []
    updated = await reconcile_branch_outputs(
        packet, result, clauses, stage, counted, touched={("lesson", course["lessons"][0]["content"])}
    )
    assert updated.course == saved == course
    assert updated.review["branch_scope"]["omitted_questions"] == []
    assert calls == ["planned", "validated"]


@pytest.mark.asyncio
async def test_overlong_edit_cannot_disappear_or_trigger_an_unbounded_call():
    _, packet = reference_case()
    ref = packet.blocks[0].block_id
    body = "Длинный абзац " * 300
    course = unit_course(ref, body)
    result = SimpleCourseResult(course, course, {}, [], [], {}, [{"lesson_id": "lesson", "source_refs": [ref]}])

    async def unexpected(*args):
        pytest.fail("Oversize text must stay outside the review call")

    updated = await reconcile_branch_outputs(
        packet,
        result,
        [{"source_ref": "SRC1", "quote": "Срок хранения 30 дней."}],
        unexpected,
        unexpected,
        touched={("lesson", body.strip())},
    )
    scope = updated.review["branch_scope"]
    assert scope["omitted_paragraphs"] == ["BODY1"]
    assert scope["omitted_questions"] == ["q0", "q1", "q2"]
    assert not scope["paragraphs"] and not scope["questions"]
