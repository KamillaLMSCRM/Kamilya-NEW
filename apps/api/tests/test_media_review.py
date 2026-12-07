"""Reviewer decisions map to explicit terminal states, never to a silent default."""

from __future__ import annotations

import pytest

from app.modules.media import service


def test_confirmed_and_rejected_finish_the_recording() -> None:
    assert service.review_target_state("confirmed") == "completed"
    assert service.review_target_state("rejected") == "completed"


def test_technical_failure_opens_a_retake() -> None:
    assert service.review_target_state("technical_failure") == "technical_failure"


def test_unknown_decision_is_rejected_early() -> None:
    with pytest.raises(service.MediaError) as error:
        service.review_target_state("approved")

    assert error.value.code == "proctoring_review_decision_unknown"
    assert error.value.status_code == 400
