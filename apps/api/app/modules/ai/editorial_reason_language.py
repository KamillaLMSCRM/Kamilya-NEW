"""Language requirements for displayed editorial explanations."""

from __future__ import annotations

import re
from hashlib import sha256
from typing import Any

JOB_LANGUAGE_KEY = "v3_editorial_reason_language"
DISPLAY_TRANSLATIONS_KEY = "editorial_reason_translations"
REASON_SEPARATOR = "\nРешение ИИ-редактора: "
_NAMES = {"ru": "Russian", "kk": "Kazakh", "en": "English"}
_SCRIPT = {"ru": "ru", "kk": "kk", "en": "latin"}
_UNAVAILABLE = {
    "ru": "ИИ-редактор не предоставил пояснение на русском. Сверьте замечание с уроком и источником.",
    "kk": "ИИ редакторы қазақша түсіндірме бермеді. Ескертуді сабақпен және дереккөзбен салыстырыңыз.",
    "en": "The AI editor did not provide an English explanation. Compare the finding with the lesson and source.",
}
_LITERAL = re.compile(r'«[^»\n]*»|"[^"\n]*"|https?://\S+|\b[A-Z]+\d+\b')


def with_reason_language(
    messages: list[dict[str, str]], response_format: dict[str, Any], language: object
) -> list[dict[str, str]]:
    if not isinstance(language, str) or language not in _NAMES:
        return messages
    properties = response_format.get("json_schema", {}).get("schema", {}).get("properties", {})
    if "finding_dispositions" not in properties:
        return messages
    instruction = (
        f" Write every finding_dispositions reason entirely in {_NAMES[language]}, "
        "the language selected for this course. Explain the decision in that language. "
        "Keep exact source and final quotes in their original wording."
    )
    return [{**messages[0], "content": messages[0]["content"] + instruction}, *messages[1:]]


def reason_digest(reason: str) -> str:
    return sha256(reason.encode("utf-8")).hexdigest()


def reason_matches_language(reason: str, language: str) -> bool:
    from app.modules.ai.source_analysis import dominant_language

    prose = _LITERAL.sub(" ", reason).casefold()
    if dominant_language(prose) != _SCRIPT[language]:
        return False
    # A short quoted term is fine; a separate English sentence is not.
    return all(
        dominant_language(sentence) in (None, _SCRIPT[language])
        for sentence in re.split(r"(?<=[.!?])\s+|\n", prose)
        if len(sentence.split()) >= 3
    )


def _postedit_messages(analysis: dict[str, Any]) -> dict[str, tuple[str, str]]:
    messages = {}
    for owner in (analysis.get("evidence_v3"), analysis.get("diagnostics")):
        if not isinstance(owner, dict):
            continue
        review = owner.get("simple_review")
        post = review.get("postedit_card_review") if isinstance(review, dict) else None
        receipt = post.get("repair_receipt") if isinstance(post, dict) else None
        rows = receipt.get("finding_dispositions") if isinstance(receipt, dict) else None
        if not isinstance(rows, list):
            continue
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                continue
            finding, decision = row.get("finding"), row.get("decision")
            problem = finding.get("problem") if isinstance(finding, dict) else None
            reason = decision.get("reason") if isinstance(decision, dict) else None
            if isinstance(problem, str) and isinstance(reason, str):
                messages["simple-v10-post-" + row["id"]] = (problem, reason)
    return messages


def localize_review_reasons(
    manifest: dict[str, Any] | None, analysis: dict[str, Any], language: object
) -> dict[str, Any] | None:
    """Project localized explanations without rewriting the model's record."""
    if manifest is None or not isinstance(language, str) or language not in _NAMES:
        return manifest
    observations = manifest.get("observations")
    if not isinstance(observations, list):
        return manifest
    translations = analysis.get(DISPLAY_TRANSLATIONS_KEY)
    postedit_messages = _postedit_messages(analysis)
    localized = []
    for row in observations:
        if not isinstance(row, dict) or row.get("kind") != "editorial_review":
            localized.append(row)
            continue
        message = row.get("message")
        identity = row.get("id")
        if not isinstance(message, str) or not isinstance(identity, str):
            localized.append(row)
            continue
        problem, separator, reason = message.partition(REASON_SEPARATOR)
        if not separator and (postedit := postedit_messages.get(identity)):
            if message == "\n".join(postedit):
                problem, reason = postedit
                separator = REASON_SEPARATOR
        if not separator or reason_matches_language(reason, language):
            localized.append(row)
            continue
        entry = translations.get(identity) if isinstance(translations, dict) else None
        text = entry.get("text") if isinstance(entry, dict) else None
        if (
            isinstance(entry, dict)
            and isinstance(text, str)
            and entry.get("language") == language
            and entry.get("reason_sha256") == reason_digest(reason)
            and isinstance(entry.get("draft_fingerprint"), str)
            and entry.get("draft_fingerprint") == manifest.get("draft_fingerprint")
            and reason_matches_language(text, language)
        ):
            translated = text
        else:
            translated = _UNAVAILABLE[language]
        localized.append({**row, "message": problem + separator + translated})
    return {**manifest, "observations": localized}
