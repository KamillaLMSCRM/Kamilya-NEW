"""Advisory snapshot. A literal link never constitutes semantic approval."""
from __future__ import annotations

import json
import re
from typing import Any

from app.modules.ai.direct_source import DirectSourceCorpus
from app.modules.ai.v3.practical_contract import PracticalSourcePacket, _digest
from app.modules.ai.v3.rule_links import ComparisonLimitError, Evidence, link
from app.modules.ai.v3.rule_signals import locations, signals
from app.modules.ai.v3.simple_source_origin import source_origin_blocks
from app.modules.source_editorial_review.domain import ApprovedEditorialDocument

_POLICY = "approved-rule-shadow-v1"
_LIMIT = 1200
_BREAK = re.compile(r"\n|(?<=[.!?;])(?=[ \t])")
Row = dict[str, Any]


class _LimitError(Exception):
    pass


def _segments(text: str) -> list[tuple[int, int, str]]:
    if len(text) > 180_000:
        raise _LimitError
    parts: list[tuple[int, int, str]] = []
    start = 0
    for line in text.splitlines(keepends=True):
        # Keep table cells attached to their row, even if they contain punctuation.
        cursor = start
        start += len(line)
        line = line.rstrip("\r\n")
        for piece in [line] if "|" in line else _BREAK.split(line):
            value = piece.strip()
            if value:
                left = cursor + len(piece) - len(piece.lstrip())
                if len(parts) >= _LIMIT or len(value) > 4096:
                    raise _LimitError
                parts.append((left, left + len(value), value))
            cursor += len(piece)
    return parts


def _decisions(approval: ApprovedEditorialDocument) -> tuple[list[tuple[int, int, Row]], list[str]]:
    ranges = []
    unbound = []
    if len(approval.spans) * len(approval.decision_context) > 40_000:
        raise _LimitError
    for row in approval.decision_context:
        key = _digest([approval.approval_id, row["item_id"]])[:24]
        details = {"id": key, "decision": row["decision"]}
        found = False
        for span in approval.spans:
            if row["start"] is None:
                break
            left = max(row["start"], span["raw_start"])
            right = min(row["end"], span["raw_end"])
            if left >= right:
                continue
            a, b = span["working_start"], span["working_end"]
            if span["item_id"] is None:
                a += left - span["raw_start"]
                b = a + right - left
            if a < b:
                ranges.append((a, b, details))
                found = True
        if not found:
            unbound.append(key)
    return ranges, unbound


def _registry(packet: PracticalSourcePacket, corpus: DirectSourceCorpus, course: Row,
              mapping: dict[str, list[str]]) -> Row:
    if sum(len(b.text) for b in packet.blocks) > 180_000 or len(packet.blocks) > _LIMIT:
        raise _LimitError
    origins = source_origin_blocks(packet, corpus)
    documents: list[Row] = []
    decisions: dict[str, list[tuple[int, int, Row]]] = {}
    for doc in corpus.documents:
        approval = doc.editorial_document
        if not isinstance(approval, ApprovedEditorialDocument) or not approval.approval_id:
            raise ValueError("approval_missing")
        decisions[doc.doc_id], unbound = _decisions(approval)
        documents.append({"document": doc.doc_id, "revision": doc.source_revision,
                          "approval": approval.approval_id, "working_sha256": approval.working_sha256,
                          "decisions_sha256": _digest(approval.decision_context), "unlocated": unbound})
    evidence: list[Evidence] = []
    rules: list[Row] = []
    effort = 0
    for block, origin in zip(packet.blocks, origins, strict=True):
        spans = decisions[block.doc_id]
        segments = origin["segments"]
        offset = block.start
        for segment in segments:
            for left, right, value in _segments(segment["text"]):
                if not any(c.isalnum() for c in value):
                    continue
                a, b = offset + left, offset + right
                effort += len(spans)
                if len(rules) >= _LIMIT or effort > 80_000:
                    raise _LimitError
                bindings = {d["id"]: d for start, end, d in spans if start < b and a < end}
                facets = locations(value, a)
                rule_id = _digest([packet.fingerprint, block.block_id, a, b, value])[:24]
                rules.append({"id": rule_id, "ref": block.block_id, "start": a, "end": b,
                              "origin": segment["origin"], "decisions": list(bindings.values()),
                              "kind": "table_row" if "|" in value else "candidate" if facets or bindings else "context",
                              "features": facets,
                              "lesson_matches": [], "quiz_matches": [], "possible": []})
                evidence.append(Evidence(block.block_id, value))
            offset += len(segment["text"])

    allowed = {b.block_id for b in packet.blocks}
    claims: list[Row] = []
    check: list[tuple[str, tuple[str, ...]]] = []
    size = 0
    for lesson in course["lessons"]:
        lid = lesson["id"]
        fields = [("lesson", lid, lesson["content"], mapping[lid])]
        for card in lesson["questions"]:
            fields.extend((kind, card["id"], text, card["source_refs"]) for kind, text in (
                ("prompt", card["prompt"]), ("answer", card["choices"][card["correct_index"]]),
                ("explanation", card["explanation"])))
        for kind, target, text, refs in fields:
            size += len(text)
            if size > 180_000:
                raise _LimitError
            if any(ref not in allowed for ref in refs):
                raise ValueError("unknown_reference")
            for left, right, statement in _segments(text):
                if len(check) >= _LIMIT:
                    raise _LimitError
                effort += len(refs)
                if effort > 100_000:
                    raise _LimitError
                check.append((statement, tuple(refs)))
                claims.append({"lesson": lid, "target": target, "field": kind, "start": left, "end": right})

    for index, (status, candidate) in enumerate(link(evidence, check)):
        claim = claims[index]
        claim["status"] = status
        if candidate is None:
            continue
        rule = rules[candidate]
        claim["rule"] = rule["id"]
        if status == "literal":
            rule["lesson_matches" if claim["field"] == "lesson" else "quiz_matches"].append(index)
        else:
            rule["possible"].append(index)
            if status == "changed":
                original, proposed = signals(evidence[candidate].text), signals(check[index][0])
                claim["differences"] = [key for key in original if original[key] != proposed[key]]

    for rule in rules:
        rule["coverage"] = ("literal" if rule["lesson_matches"] else
                            "review" if rule["possible"] else "quiz_only" if rule["quiz_matches"] else "missing")
    return {"documents": documents, "rules": rules, "claims": claims,
            "blocks": {b.block_id: b.doc_id for b in packet.blocks},
            "summary": {"rules": len(rules), "claims": len(claims),
                        "without_literal_lesson": sum(not r["lesson_matches"] for r in rules),
                        "without_literal_source": sum(c["status"] != "literal" for c in claims)}}


def shadow_registry(packet: PracticalSourcePacket, corpus: DirectSourceCorpus, course: Row,
                    mapping: dict[str, list[str]], draft_fingerprint: str) -> Row:
    base: Row = {"policy": _POLICY, "advisory": True, "source_fingerprint": packet.fingerprint,
                 "draft_fingerprint": draft_fingerprint}
    try:
        if draft_fingerprint != _digest(course):
            raise ValueError("stale_draft")
        data = _registry(packet, corpus, course, mapping)
        if not data["rules"] or not data["claims"]:
            return {**base, "status": "insufficient"}
        if len(json.dumps(data, ensure_ascii=False).encode()) > 384_000:
            raise _LimitError
        return {**base, "status": "observed", **data, "registry_sha256": _digest([base, data])}
    except (_LimitError, ComparisonLimitError):
        return {**base, "status": "limit"}
    except Exception:
        # Existing approval and publication checks are outside this boundary.
        return {**base, "status": "unavailable"}
