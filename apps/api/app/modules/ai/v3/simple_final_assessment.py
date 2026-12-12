"""Remove proven repeats from the published projection of a reviewed compact test."""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from app.modules.ai.v3.simple_postedit_distinct import _WORDS, _answer, _numbers, _terms


def _words(text: str) -> list[str]:
    return _WORDS.findall(text.casefold())


def _without_phrase(words: list[str], phrase: list[str]) -> Counter[str] | None:
    positions = [i for i in range(len(words) - len(phrase) + 1) if words[i:i + len(phrase)] == phrase]
    if len(positions) != 1:
        return None
    index = positions[0]
    return Counter(words[:index] + words[index + len(phrase):])


_SCOPE = frozenset(
    "не ни без до перед после кроме если только спустя через исключением во время при отсутствии "
    "емес жоқ тек дейін кейін бұрын соң басқа қоспағанда болмаса дейінгі кейінгі "
    "not before after unless except only without".split()
)
# Very narrow paraphrase allowance: a comparison of two labels can name the
# inspection and optional descriptive modifiers without changing its predicate.
_COMPARISON = {"расходятся", "совпадают", "различаются"}


def _same_facts(left: str, right: str) -> bool:
    def split(text: str) -> tuple[str, list[str]]:
        parts = re.split(r"(?<=[.!?])\s+", text.strip().casefold())
        return " ".join(parts[:-1]), _words(parts[-1])

    first, question = split(left)
    second, other = split(right)
    if not first or not second:
        return False
    # Extra conditions may be in the question itself, after the factual stem.
    if question != other:
        # Even matching prepositions can bind different events or units.
        if any(w in _SCOPE or w.isdecimal() for w in question + other):
            return False
        if question[:2] == other[:2] or question[-2:] == other[-2:]:
            return False
    if first == second:
        return True

    def comparison(text: str) -> list[str]:
        words = _words(text.removeprefix("при осмотре "))
        if not words or words[-1] not in _COMPARISON or any(w in _SCOPE for w in words):
            return []
        return [word for word in words if word not in {"в", "на"}]

    a, b = comparison(first), comparison(second)
    if not a or not b or a[-1] != b[-1] or min(len(a), len(b)) < 5:
        return False
    short, long = sorted((a, b), key=len)
    if len(long) - len(short) > 2:
        return False
    index = 0
    for word in long:
        if index < len(short) and short[index] == word:
            index += 1
        elif word not in {"грузовой", "ящика", "упаковки", "товарной"}:
            return False
    return index == len(short)


def _repeat_kind(card: dict[str, Any], peer: dict[str, Any]) -> str | None:
    if set(card["source_refs"]) != set(peer["source_refs"]):
        return None
    prompt, peer_prompt = card["prompt"], peer["prompt"]
    answer, peer_answer = _answer(card), _answer(peer)
    short, long = _words(answer), _words(peer_answer)
    if answer.casefold().split() == peer_answer.casefold().split() and prompt.casefold().split() == peer_prompt.casefold().split():
        return "identical_question"
    if not 2 <= len(short) < len(long) or _numbers(answer) or _numbers(prompt) != _numbers(peer_prompt):
        return None
    condition, peer_condition = prompt.split(".", 1)[0], peer_prompt.split(".", 1)[0]
    condition_words, peer_condition_words = _terms(condition), _terms(peer_condition)
    shared = condition_words & peer_condition_words
    if len(shared) < 4 or len(shared) * 3 < 2 * min(len(condition_words), len(peer_condition_words)):
        return None
    if not _same_facts(prompt, peer_prompt):
        return None
    remainder = _without_phrase(long, short)
    if remainder is None:
        return None
    # The longer card must test this exact distinction. Merely mentioning the
    # shorter answer inside a longer correct answer does not prove a repeat.
    for index, choice in enumerate(card["choices"]):
        if index == card["correct_index"]:
            continue
        opposite = _words(choice)
        if opposite and any(
            _without_phrase(_words(other), opposite) == remainder
            for n, other in enumerate(peer["choices"]) if n != peer["correct_index"]
        ):
            return "same_answer_distinction"
    return None


def compact_final_questions(course: dict[str, Any], *, protected: set[str] | None = None) -> list[dict[str, Any]]:
    """Update the owned output copy, leaving the reviewed input and retained cards intact."""
    lesson, = course["lessons"]
    retained: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []
    for card in sorted(lesson["questions"], key=lambda q: -len(_words(_answer(q)))):
        duplicate = next(((peer, kind) for peer in retained if (kind := _repeat_kind(card, peer))), None)
        if duplicate is None or (protected and card["id"] in protected):
            retained.append(card)
        else:
            peer, kind = duplicate
            removed.append({"question": card, "retained_question_id": peer["id"], "reason": kind})
    if removed:
        by_id = {card["id"]: card for card in retained}
        if len(by_id) != len(retained) or any(
            row["question"]["id"] in by_id
            or row["retained_question_id"] not in by_id
            or set(row["question"]["source_refs"]) != set(by_id[row["retained_question_id"]]["source_refs"])
            for row in removed
        ):
            raise ValueError("simple_compaction_coverage_invalid")
        removed_ids = {row["question"]["id"] for row in removed}
        lesson["questions"] = [card for card in lesson["questions"] if card["id"] not in removed_ids]
    return removed
