import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.modules.ai.v3 import lesson_recheck as audit
from app.modules.ai.v3.practical_contract import _digest

GOLD = json.loads((Path(__file__).parent / "fixtures/lesson_recheck.json").read_text(encoding="utf8"))


def test_pinned_preserves_legacy_and_rejects_drift():
    assert not audit.enabled({}, {})
    marker = {audit.KEY: audit.POLICY}
    assert audit.enabled(marker, marker)
    for other in ({}, {audit.KEY: "other"}, {audit.KEY: None}):
        with pytest.raises(ValueError):
            audit.enabled(marker, other)
        with pytest.raises(ValueError):
            audit.enabled(other, marker)


@pytest.mark.parametrize("value", [
    "CHECK1 L1=OK", "CHECK1 L2=OK L1=ERROR", "CHECK1 L1=OK L1=ERROR", "CHECK1 L1=OK L3=OK",
    "CHECK1 L1=OK L2=OK\nCHECK1 L1=OK L2=OK", "CHECK1 L1=OK L2=ОК", "CHECK1 L1=OK  L2=OK",
    "CHECK1 L1=OK L2=YES", "CHECK1 L1=UNKNOWN L2=OK L3=OK", "partial", "",
])
def test_no_positional_guessing(value):
    assert audit.parse(value, 2) is None
    assert audit.parse("CHECK1 L1=OK L2=ERROR\r\nDone", 2) == ["OK", "ERROR"]


def test_changed_only_and_hidden_context():
    draft = {"lessons": [
        {"id": "a", "title": "Title", "content": "Original", "questions": ["secret"]},
        {"id": "b", "title": "Work", "content": "X\nY"},
        {"id": "c", "title": "Title", "content": "Text"},
    ]}
    final = copy.deepcopy(draft)
    final["lessons"][0]["questions"] = ["new"]
    final["lessons"][1]["content"] = "X Y"
    final["lessons"][2]["title"] = "Revised"
    final["lessons"].insert(1, {"id": "d", "title": "Extra", "content": "Other", "correct_index": 0})
    assert audit.changed_ids(draft, final) == ["d", "b", "c"]
    body = dict(lesson_bodies=final["lessons"], intent="leak", assessment_cards=["leak"], review_hints=["leak"])
    messages = [{"content": "leak"}, {"content": json.dumps(body)}]
    projected = audit.project(messages, ["d", "b"], {"b": ["SRC2"], "d": ["SRC1"]})
    assert all(x not in str(projected) for x in ("leak", "Original", "correct_index", "questions"))
    assert "CHECK1 L1=_ L2=_" in projected[0]["content"]
    assert [b["audit_id"] for b in json.loads(projected[1]["content"])["lesson_bodies"]] == ["L1", "L2"]
    assert json.loads(messages[1]["content"]) == body


def test_gold_coverage():
    assert len(GOLD) == len({r["id"] for r in GOLD}) == 12
    assert {(r["defect"], r["lang"]) for r in GOLD} == {
        (d, lang) for lang in ("ru", "kk") for d in ("actor", "row", "deadline", "exception", "percent", "negation")
    }


@pytest.mark.parametrize("row", GOLD, ids=lambda r: r["id"])
def test_reference_and_attack_receipts(row):
    source = row["source"]
    assert source and row["faithful"] != row["corrupted"]
    packet = SimpleNamespace(blocks=[SimpleNamespace(block_id="own", text=source),
                                     SimpleNamespace(block_id="other", text=source)], fingerprint="a"*64)
    draft = dict(lessons=[dict(id="task", title="T", content="old")])
    mapping = {"task": ["own"]}
    for status, field in (("OK", "faithful"), ("ERROR", "corrupted"), ("UNKNOWN", "corrupted")):
        course = dict(lessons=[dict(id="task", title="T", content=row[field])])
        fp = _digest(course)
        reply = dict(source_fingerprint=packet.fingerprint, course_fingerprint=fp, summary=f"CHECK1 L1={status}",
                     findings=[], source_notes=[], narrative_sources=mapping)
        if status == "ERROR":
            reply["findings"].append(dict(domain="content", severity="material", target=dict(kind="lesson", id="task"),
                source_refs=["own"], basis=source, problem="Review", correction=row["faithful"]))
        report = audit.assess(reply, ["task"], mapping, packet, fp)
        assert report["lessons"][0]["status"] == status
        assert report["semantic_approval"] is False
        result = SimpleNamespace(draft=draft, course=course, review={"lesson_recheck": {**report, "language": row["lang"]}})
        issues = audit.review_issues(result, packet, mapping)
        assert len(issues) == int(status != "OK")
        if issues:
            assert issues[0]["blocking"] and issues[0]["target_id"] == "task"
        with pytest.raises(ValueError, match="stale"):
            audit.review_issues(result, packet, {"task": ["other"]})
        if status == "ERROR":
            for change in (dict(source_refs=["other"]), dict(basis="Fabrication"), dict(target=dict(id="wrong", kind="lesson"))):
                bad = {**reply, "findings": [{**reply["findings"][0], **change}]}
                assert audit.assess(bad, ["task"], mapping, packet, fp)["lessons"][0]["status"] == "UNKNOWN"
            for change in (dict(summary="CHECK1 L1=OK"), dict(source_fingerprint="wrong"), dict(findings=[])):
                assert audit.assess({**reply, **change}, ["task"], mapping, packet, fp)["lessons"][0]["status"] == "UNKNOWN"
        course["lessons"][0]["content"] = "changed"
        with pytest.raises(ValueError, match="stale"):
            audit.review_issues(result, packet, mapping)
