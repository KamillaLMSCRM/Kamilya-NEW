"""Remove proven repeats from the published projection of a reviewed compact test."""
from __future__ import annotations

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
    scope = {"не", "ни", "до", "перед", "после", "без", "только", "кроме", "not", "before", "after", "unless"}
    if (set(_words(condition)) & scope) != (set(_words(peer_condition)) & scope):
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


def compact_final_questions(course: dict[str, Any]) -> list[dict[str, Any]]:
    """Update the owned output copy, leaving the reviewed input and retained cards intact."""
    lesson, = course["lessons"]
    retained: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []
    for card in sorted(lesson["questions"], key=lambda q: -len(_words(_answer(q)))):
        duplicate = next(((peer, kind) for peer in retained if (kind := _repeat_kind(card, peer))), None)
        if duplicate is None:
            retained.append(card)
        else:
            peer, kind = duplicate
            removed.append({"question": card, "retained_question_id": peer["id"], "reason": kind})
    if removed:
        removed_ids = {row["question"]["id"] for row in removed}
        lesson["questions"] = [card for card in lesson["questions"] if card["id"] not in removed_ids]
    return removed
