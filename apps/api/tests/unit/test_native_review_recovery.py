import json

import pytest

from app.modules.ai.v3.native_review_recovery import is_operational_bank_review, normalize_retained_review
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

def test_bank_premise_review_recovers_an_omitted_inner_source_fingerprint():
    course = "e" * 64
    base = f"practical:simple:review-bank:v10:{SOURCE}:unit={course}"
    plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    reply = {**REPLY, "base_group": base}
    bindings = {"lesson-1": ["owned-ref"]}

    restored = normalize_retained_review(plan, json.dumps(reply), premise_sources=bindings)
    assert restored == {**reply, "results": [{**INNER, "source_fingerprint": SOURCE, "narrative_sources": bindings}]}

    request = {"source_fingerprint": SOURCE, "course_fingerprint": course,
               "lesson_bodies": [{"id": "lesson-1"}], "assessment_cards": [{"id": "question-1"}]}
    messages = [{"role": "system", "content": ""}, {"role": "user", "content": json.dumps(request)}]
    assert is_operational_bank_review(plan, messages)
    assert normalize_retained_review(plan, json.dumps(reply), operational_bank=True) == {
        **reply, "results": [{**INNER, "source_fingerprint": SOURCE}],
    }
    messages[1]["content"] = json.dumps({**request, "assessment_scope": "card-premises"})
    assert not is_operational_bank_review(plan, messages)

    for conflict in (None, "f" * 64):
        wrong_source = {**reply, "results": [{**INNER, "source_fingerprint": conflict}]}
        with pytest.raises(ValueError, match="native_review_recovery_binding_invalid"):
            normalize_retained_review(plan, json.dumps(wrong_source), premise_sources=bindings)
    with pytest.raises(ValueError, match="native_review_premise_bindings_unverified"):
        normalize_retained_review(plan, json.dumps(reply))
    with pytest.raises(ValueError, match="native_review_premise_bindings_unverified"):
        normalize_retained_review(plan, json.dumps(reply), premise_sources={"other-lesson": ["owned-ref"]})
    with pytest.raises(ValueError, match="native_review_premise_scope_invalid"):
        normalize_retained_review(plan, json.dumps({**reply, "results": [{**INNER, "course_fingerprint": "f" * 64}]}),
                                  premise_sources=bindings)

def test_bank_premise_review_ignores_only_a_vacuous_course_target():
    course = "e" * 64
    base = f"practical:simple:review-bank:v10:{SOURCE}:unit={course}"
    plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    placeholder = {"kind": "course", "id": "course"}
    result = {**INNER, "target": placeholder}
    reply = {**REPLY, "base_group": base, "results": [result]}
    bindings = {"lesson-1": ["owned-ref"]}
    restored = normalize_retained_review(plan, json.dumps(reply), premise_sources=bindings)
    assert restored == {**reply, "results": [{**INNER, "source_fingerprint": SOURCE, "narrative_sources": bindings}]}

    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps(reply), operational_bank=True)
    for update in (
        {"target": {"kind": "question", "id": "q1"}},
        {"target": {"kind": "course", "id": "course", "body": "new"}},
        {"findings": [{"domain": "assessment", "target": {"kind": "question", "id": "q1"}}]},
        {"source_notes": [{"question": "Outstanding source question"}]},
    ):
        changed = {**reply, "results": [{**result, **update}]}
        with pytest.raises(ValueError):
            normalize_retained_review(plan, json.dumps(changed), premise_sources=bindings)

def test_semantic_plan_recovers_only_empty_non_teaching_slices_owned_by_request():
    from app.modules.ai.v3.native_review_recovery import semantic_plan_blank_scope
    from app.modules.ai.v3.response_contracts import matches_transport_contract
    from app.modules.ai.v3.simple_semantic_source_plan import _plan_format
    from app.modules.ai.v3.source_access_contract import access_format

    catalog = "d" * 64
    base = f"practical:simple:plan:v11:{SOURCE}"
    plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    scope_payload = {"source_fingerprint": SOURCE, "slices_fingerprint": catalog,
                     "source_slices": [{"id": "S1", "text": "Action"}, {"id": "S2", "text": " \n"},
                                       {"id": "S3", "text": "Header"}, {"id": "S4", "text": "\n"},
                                       {"id": "S5", "reference_row_id": "ROW1"}]}
    messages = [{"role": "system", "content": ""}, {"role": "user", "content": json.dumps(scope_payload)}]
    scope = semantic_plan_blank_scope(plan, messages)
    assert scope == (catalog, frozenset({"S2", "S4"}))
    unit = {"id": "U1", "title": "Action", "primary_slices": ["S1"], "supporting_slices": ["S5"]}
    sources = [{"slice_ids": ["S2", "S3"], "reason": "Header"}, {"slice_ids": ["S4"], "reason": "Separator"}]
    result = {"source_fingerprint": SOURCE, "slices_fingerprint": catalog, "title": "Course",
              "units": [unit], "non_teaching": sources}
    raw = {**REPLY, "base_group": base, "results": [result]}
    restored = normalize_retained_review(plan, json.dumps(raw), semantic_blank_scope=scope)
    assert restored == {**raw, "results": [{**result, "non_teaching": [{"slice_ids": ["S3"], "reason": "Header"}]}]}
    fmt = access_format(_plan_format(["S1", "S3", "S5"], SOURCE, catalog), SOURCE, CONTEXT, base, [])
    assert matches_transport_contract(restored, fmt)

    for slice_id in ("S999", "S5"):
        extra = {**raw, "results": [{**result, "non_teaching": [{"slice_ids": [slice_id], "reason": "Retain"}]}]}
        normalized = normalize_retained_review(plan, json.dumps(extra), semantic_blank_scope=scope)
        assert normalized == extra
        if slice_id == "S999":
            assert not matches_transport_contract(normalized, fmt)
    taught_blank = {**raw, "results": [{**result, "units": [{**unit, "primary_slices": ["S2"]}]}]}
    assert not matches_transport_contract(
        normalize_retained_review(plan, json.dumps(taught_blank), semantic_blank_scope=scope), fmt,
    )
    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps(raw))
    with pytest.raises(ValueError):
        normalize_retained_review(plan, json.dumps(raw), semantic_blank_scope=("e" * 64, frozenset({"S2"})))


@pytest.mark.parametrize("conflict", [None, "source_fingerprint", "draft_fingerprint"])
def test_retained_joint_editor_restores_only_exact_request_bindings(conflict):
    from app.modules.ai.v3.simple_course_block_editor import block_editor_format
    from app.modules.ai.v3.source_access_contract import access_format, matches_access

    draft = "9" * 64
    base = f"practical:simple:editor-joint:v9:{SOURCE}:unit={'d' * 64}"
    plan = {**PLAN, "stage": "repair", "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(base))}
    fmt = access_format(block_editor_format(["SRC1"], SOURCE, draft, ["BODY1"], ["F1"]),
                        SOURCE, CONTEXT, base, [])
    result = {"body_edits": [], "title_edits": [], "question_edits": [], "added_lessons": [],
              "lesson_sources": [{"lesson_id": "L1", "source_refs": ["SRC1"]}],
              "source_questions": [], "finding_dispositions": []}
    reply = {**REPLY, "base_group": base, "results": [result]}
    if conflict:
        result[conflict] = "0" * 64
        with pytest.raises(ValueError):
            normalize_retained_review(plan, json.dumps(reply), joint_editor_format=fmt)
        return
    restored = normalize_retained_review(plan, json.dumps(reply), joint_editor_format=fmt)
    assert matches_access(restored, fmt)
    assert restored["results"] == [{**result, "source_fingerprint": SOURCE, "draft_fingerprint": draft}]


@pytest.mark.parametrize(("field", "value", "accepted"), [
    ("additionalProperties", False, True),
    ("additionalProperties", True, False),
    ("additionalProperties", 0, False),
    ("unknown_flag", False, False),
])
def test_retained_unit_review_accepts_only_schema_keyword_echo(field, value, accepted):
    result = {**INNER, "source_fingerprint": SOURCE, field: value}
    raw = json.dumps({**REPLY, "results": [result]})
    if accepted:
        assert normalize_retained_review(PLAN, raw) == {
            **REPLY, "results": [{**INNER, "source_fingerprint": SOURCE}],
        }
    else:
        with pytest.raises(ValueError, match="native_review_recovery_binding_invalid"):
            normalize_retained_review(PLAN, raw)
    unrelated = BASE.replace("review-unit:v9", "review-content:v9").replace(f":plan={'c' * 64}", "")
    unrelated_plan = {**PLAN, "group_id": PLAN["group_id"].replace(_digest(BASE), _digest(unrelated))}
    with pytest.raises(ValueError, match="native_review_recovery_binding_invalid"):
        normalize_retained_review(unrelated_plan, json.dumps({**REPLY, "base_group": unrelated, "results": [result]}))
