from copy import deepcopy

import pytest

from app.modules.ai.editorial_reason_language import (
    DISPLAY_TRANSLATIONS_KEY,
    REASON_SEPARATOR,
    localize_review_reasons,
    reason_digest,
    with_reason_language,
)
from app.modules.courses.video_practice import public_course_metadata


@pytest.mark.parametrize(("locale", "name"), [("ru", "Russian"), ("kk", "Kazakh")])
def test_reason_instructions_keep_old_job_inputs_and_quotes(locale, name):
    messages = [{"role": "system", "content": "Original"}, {"role": "user", "content": "Source"}]
    fmt = {"json_schema": {"schema": {"properties": {"finding_dispositions": {"type": "array"}}}}}
    assert with_reason_language(messages, fmt, None) == messages
    assert with_reason_language(messages, {"type": "json_object"}, locale) == messages
    localized = with_reason_language(messages, fmt, locale)
    assert f"reason entirely in {name}" in localized[0]["content"]
    assert "quotes in their original wording" in localized[0]["content"]
    assert localized[1] == messages[1]
    assert messages[0]["content"] == "Original"


@pytest.mark.parametrize(
    ("language", "problem", "correct", "other", "fallback"),
    [
        (
            "ru", "Уточните условие.", "В уроке уточнили условие договора.",
            "Сабақта шарттың талабын нақтыладық.", "на русском",
        ),
        (
            "kk", "Шарттың талабын нақтылаңыз.", "Сабақта шарттың талабын нақтыладық.",
            "В уроке уточнили условие договора.", "қазақша",
        ),
    ],
)
def test_review_preserves_valid_reason_and_uses_only_a_current_translation(language, problem, correct, other, fallback):
    reason = 'The original clause "Только после проверки" was clarified.'
    row = {"id": "review", "kind": "editorial_review", "message": problem + REASON_SEPARATOR + reason}
    manifest = {"draft_fingerprint": "a" * 64, "observations": [row]}
    original = deepcopy(manifest)
    metadata = {DISPLAY_TRANSLATIONS_KEY: {"review": {
        "language": language, "reason_sha256": reason_digest(reason),
        "draft_fingerprint": manifest["draft_fingerprint"], "text": correct,
    }}}
    assert localize_review_reasons(manifest, metadata, language)["observations"][0]["message"].endswith(correct)
    assert manifest == original
    assert DISPLAY_TRANSLATIONS_KEY not in public_course_metadata(metadata)

    for invalid in [{"draft_fingerprint": "b" * 64}, {"reason_sha256": "c" * 64}, {"text": other}]:
        altered = deepcopy(metadata)
        altered[DISPLAY_TRANSLATIONS_KEY]["review"].update(invalid)
        displayed = localize_review_reasons(manifest, altered, language)["observations"][0]["message"]
        assert fallback in displayed and "original clause" not in displayed

    for inconsistent in [reason, other, correct + " An English sentence follows."]:
        row["message"] = problem + REASON_SEPARATOR + inconsistent
        displayed = localize_review_reasons(manifest, {}, language)["observations"][0]["message"]
        assert fallback in displayed
    row["message"] = problem + REASON_SEPARATOR + correct
    assert localize_review_reasons(manifest, {}, language)["observations"][0] == row


def test_postedit_reason_is_identified_by_the_exact_stored_message():
    problem = "В уроке не указан срок."
    reason = "The corrected wording adds a deadline."
    row = {"id": "simple-v10-post-1", "kind": "editorial_review", "message": problem + "\n" + reason}
    manifest = {"observations": [row]}
    analysis = {"evidence_v3": {"simple_review": {"postedit_card_review": {"repair_receipt": {
        "finding_dispositions": [{"id": "1", "finding": {"problem": problem}, "decision": {"reason": reason}}],
    }}}}}
    message = localize_review_reasons(manifest, analysis, "ru")["observations"][0]["message"]
    assert message.startswith(problem + REASON_SEPARATOR)
    assert "на русском" in message
