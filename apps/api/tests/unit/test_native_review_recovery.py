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
