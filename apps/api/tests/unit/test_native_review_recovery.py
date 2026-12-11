import json

import pytest

from app.modules.ai.v3.native_review_recovery import normalize_retained_review
from app.modules.ai.v3.stage_checkpoint import _digest

SOURCE = "a" * 64
CONTEXT = "b" * 64
BASE = f"practical:simple:review-unit:v9:{SOURCE}:plan={'c' * 64}:unit={'d' * 64}"
PLAN = {
    "stage": "review",
    "group_id": f"practical:simple:lookup:v12:{SOURCE}:base={_digest(BASE)}:context={CONTEXT}:round=0:output=16384",
}
INNER = {
    "course_fingerprint": "e" * 64,
    "findings": [],
    "narrative_sources": {"lesson-1": ["SRC1"]},
    "source_notes": [],
    "summary": "Retained unit review.",
}
REPLY = {"source_fingerprint": SOURCE, "context_fingerprint": CONTEXT, "base_group": BASE,
         "lookup_ids": [], "results": [INNER]}


def payload() -> str:
    return json.dumps(REPLY)


def test_recovers_only_redundant_bindings_on_retained_unit_review():
    original = payload()
    duplicate = f'"source_fingerprint": "{SOURCE}", '
    captured = "{" + duplicate + original[1:]
    recovered = normalize_retained_review(PLAN, captured)
    assert recovered == {**REPLY, "results": [{**INNER, "source_fingerprint": SOURCE}]}


@pytest.mark.parametrize("kind", ["review-content:v9", "review-bank:v10", "repair-address:v9"])
def test_recovers_only_the_owned_global_content_review(kind):
    base = f"practical:simple:{kind}:{SOURCE}:unit={'c' * 64}"
    plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    reply = {**REPLY, "base_group": base}
    if kind == "review-content:v9":
        assert normalize_retained_review(plan, json.dumps(reply)) == {
            **reply, "results": [{**INNER, "source_fingerprint": SOURCE}],
        }
    else:
        with pytest.raises(ValueError):
            normalize_retained_review(plan, json.dumps(reply))


@pytest.mark.parametrize("bad", [
    lambda raw: '{"source_fingerprint": "' + "f" * 64 + '", ' + raw[1:],
    lambda raw: '{"lookup_ids": [], ' + raw[1:],
    lambda raw: raw.replace('"findings": []', '"findings": [], "findings": []'),
    lambda raw: raw.replace('"findings": []', '"findings": [], "source_fingerprint": "' + "f" * 64 + '"'),
    lambda raw: raw.replace('"findings": []', '"findings": [], "other": null'),
    lambda raw: raw.replace('"findings": []', '"findings": NaN'),
    lambda raw: raw.replace('"findings": []', '"findings": [1e999]'),
    lambda raw: raw.replace(CONTEXT, "f" * 64),
])
def test_declines_conflicting_bindings_malformed_or_other_duplicate_fields(bad):
    with pytest.raises(ValueError):
        normalize_retained_review(PLAN, bad(payload()))


def test_declines_an_unrelated_protocol():
    with pytest.raises(ValueError):
        normalize_retained_review({**PLAN, "stage": "repair"}, payload())


def test_final_branch_recovers_empty_lesson_sources_without_relaxing_other_editors():
    from app.modules.ai.v3.simple_course_block_editor import block_editor_format
    from app.modules.ai.v3.source_access_contract import access_format, legacy_final_branch_format, matches_access

    draft = "d" * 64
    base = f"practical:simple:branch-review:v12:{SOURCE}:unit={draft}"
    plan = {**PLAN, "stage": "repair",
            "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    change = {"id": "q1", "prompt": "What determines which route applies?",
              "choices": ["The stated condition", "The order of the answers", "The time of day"],
              "correct_index": 0, "explanation": "Apply the documented condition.", "source_refs": ["SRC1"]}
    result = {"source_fingerprint": SOURCE, "draft_fingerprint": draft,
              "body_edits": [{"block_id": "BODY1", "after": "Use the applicable branch."}],
              "title_edits": [], "question_edits": [change], "added_lessons": [],
              "lesson_sources": [], "source_questions": []}
    reply = {**REPLY, "base_group": base, "results": [result]}
    old = access_format(block_editor_format(["SRC1"], SOURCE, draft, ["BODY1"]), SOURCE, CONTEXT, base, [])
    new = access_format(block_editor_format(["SRC1"], SOURCE, draft, ["BODY1"], final_branch=True),
                        SOURCE, CONTEXT, base, [])
    assert legacy_final_branch_format(new) == old
    assert not matches_access(reply, old)
    assert matches_access(reply, new)
    assert normalize_retained_review(plan, json.dumps(reply)) == reply
    change["source_refs"] = ["SRC2"]
    assert not matches_access(reply, new)
    result["draft_fingerprint"] = "f" * 64
    with pytest.raises(ValueError, match="native_final_branch_scope_invalid"):
        normalize_retained_review(plan, json.dumps(reply))


def test_content_review_can_restore_completed_fields_from_the_outer_envelope():
    base = f"practical:simple:review-content:v9:{SOURCE}:unit={'d' * 64}"
    plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    note = {"question": "Check explicitly stated scope.", "source_refs": ["SRC1"]}
    reply = {**REPLY, "base_group": base, "summary": INNER["summary"], "source_notes": [note],
             "results": [{k: v for k, v in INNER.items() if k not in {"summary", "source_notes"}}]}
    expected = {**REPLY, "base_group": base,
                "results": [{**INNER, "source_fingerprint": SOURCE, "source_notes": [note]}]}
    assert normalize_retained_review(plan, json.dumps(reply)) == expected

    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps({**reply, "other_field": []}))
    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps({**reply, "results": [INNER]}))
    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps({**reply, "summary": []}))
    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps({**reply, "results": [{**reply["results"][0],
                                                                            "course_fingerprint": "invalid"}]}))
    with pytest.raises(ValueError):
        normalize_retained_review(PLAN, json.dumps({**reply, "base_group": BASE}))
