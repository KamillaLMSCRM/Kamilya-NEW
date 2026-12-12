from __future__ import annotations

from dataclasses import dataclass

from .rule_signals import anchors, literal, signals, tokens

_MAX_COMPARISONS = 40000


class ComparisonLimitError(ValueError):
    pass


@dataclass(frozen=True)
class Evidence:
    ref: str
    text: str


def _jaccard(a: int, b: int, shared: int) -> float:
    union = a + b - shared
    return shared / union if union else 0.0


def _qualifies(a: frozenset[str], b: frozenset[str], shared: frozenset[str]) -> bool:
    if not a or not b or not shared:
        return False
    smaller = min(len(a), len(b))
    if len(shared) < (smaller + 1) // 2:
        return False
    return any(len(w) >= 4 for w in shared)


def _localized_edit(source: str, claim: str) -> bool:
    """Describe an observed change only when its immediate context is stable."""
    a, b = tokens(source), tokens(claim)
    if sorted(a) == sorted(b):
        return False
    prefix = suffix = 0
    limit = min(len(a), len(b))
    while prefix < limit and a[prefix] == b[prefix]:
        prefix += 1
    while prefix + suffix < limit and a[-1 - suffix] == b[-1 - suffix]:
        suffix += 1
    return 2 * (prefix + suffix) >= max(len(a), len(b))


def link(
    rules: list[Evidence], claims: list[tuple[str, tuple[str, ...]]]
) -> list[tuple[str, int | None]]:
    index: dict[str, list[int]] = {}
    for i, r in enumerate(rules):
        index.setdefault(r.ref, []).append(i)

    rule_lits = [literal(r.text) for r in rules]
    rule_anch = [anchors(r.text) for r in rules]
    rule_sig = [signals(r.text) for r in rules]
    comparisons = 0

    def scoped(allowed: tuple[str, ...]) -> list[int]:
        if not allowed:
            return []
        seen: set[str] = set()
        scope: list[int] = []
        for ref in allowed:
            if ref in seen:
                continue
            seen.add(ref)
            scope.extend(index.get(ref, ()))
        return scope

    out: list[tuple[str, int | None]] = []
    for text, allowed in claims:
        claim_anch = anchors(text)
        scope = scoped(allowed)

        if not claim_anch or not scope:
            out.append(("unlinked", None))
            continue

        claim_lit = literal(text)
        claim_sig = signals(text)

        lits: list[int] = []
        for i in scope:
            comparisons += 1
            if comparisons > _MAX_COMPARISONS:
                raise ComparisonLimitError
            if rule_lits[i] == claim_lit:
                lits.append(i)

        if len(lits) == 1:
            out.append(("literal", lits[0]))
            continue
        if len(lits) > 1:
            out.append(("ambiguous", None))
            continue

        scored: list[tuple[float, int]] = []
        for i in scope:
            comparisons += 1
            if comparisons > _MAX_COMPARISONS:
                raise ComparisonLimitError
            shared = claim_anch & rule_anch[i]
            if _qualifies(claim_anch, rule_anch[i], shared):
                scored.append((_jaccard(len(claim_anch), len(rule_anch[i]), len(shared)), i))

        if not scored:
            out.append(("unlinked", None))
            continue

        best = max(s for s, _ in scored)
        tied = [i for s, i in scored if s == best]
        if len(tied) > 1:
            out.append(("ambiguous", None))
            continue

        idx = tied[0]
        if rule_sig[idx] != claim_sig and _localized_edit(rules[idx].text, text):
            out.append(("changed", idx))
        else:
            out.append(("uncertain", idx))

    return out
