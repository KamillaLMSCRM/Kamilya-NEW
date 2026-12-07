"""Contract tests for the proctoring state machine.

These are pure unit tests: no database, no app process. They pin the
transitions that docs/product/contract-modules/PROCTORING-01 allows, so a
later endpoint cannot quietly widen them.
"""

import pytest

from app.modules.proctoring.states import (
    CameraRole,
    PreparationState,
    ProctoringErrorCode,
    ProctoringMode,
    ProctoringTransitionError,
    ReviewDecision,
    SessionState,
    can_transition,
    can_transition_session,
    is_unfinished,
    required_camera_roles,
    requires_decision_reason,
    requires_second_camera,
    transition,
    transition_session,
)


def test_default_mode_records_nothing():
    assert ProctoringMode.NONE == "none"
    assert required_camera_roles(ProctoringMode.NONE) == ()
    assert requires_second_camera(ProctoringMode.NONE) is False


def test_camera_mode_requires_front_track_only():
    assert required_camera_roles(ProctoringMode.CAMERA) == (CameraRole.FRONT,)
    assert requires_second_camera(ProctoringMode.CAMERA) is False


def test_dual_mode_requires_both_tracks():
    roles = required_camera_roles(ProctoringMode.DUAL)
    assert roles == (CameraRole.FRONT, CameraRole.SIDE)
    assert requires_second_camera(ProctoringMode.DUAL) is True


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError):
        required_camera_roles("phone")


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (PreparationState.OPEN, PreparationState.READY),
        (PreparationState.OPEN, PreparationState.EXPIRED),
        (PreparationState.OPEN, PreparationState.ABANDONED),
        (PreparationState.READY, PreparationState.OPEN),
        (PreparationState.READY, PreparationState.STARTED),
    ],
)
def test_preparation_allows_only_contract_transitions(current, target):
    assert can_transition(current, target) is True
    assert transition(current, target) == target


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (PreparationState.STARTED, PreparationState.OPEN),
        (PreparationState.EXPIRED, PreparationState.READY),
        (PreparationState.ABANDONED, PreparationState.OPEN),
        (PreparationState.OPEN, PreparationState.STARTED),
    ],
)
def test_preparation_rejects_everything_else(current, target):
    assert can_transition(current, target) is False
    with pytest.raises(ProctoringTransitionError) as error:
        transition(current, target)
    assert error.value.code == "proctoring_invalid_transition"
    assert error.value.current == current
    assert error.value.target == target


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (SessionState.ACTIVE, SessionState.FINALIZING),
        (SessionState.ACTIVE, SessionState.COMPLETED),
        (SessionState.ACTIVE, SessionState.TECHNICAL_FAILURE),
        (SessionState.ACTIVE, SessionState.ABORTED),
        (SessionState.FINALIZING, SessionState.COMPLETED),
        (SessionState.FINALIZING, SessionState.TECHNICAL_FAILURE),
    ],
)
def test_session_allows_only_contract_transitions(current, target):
    assert can_transition_session(current, target) is True
    assert transition_session(current, target) == target


@pytest.mark.parametrize(
    "terminal",
    [
        SessionState.COMPLETED,
        SessionState.TECHNICAL_FAILURE,
        SessionState.ABORTED,
    ],
)
def test_closed_session_never_moves_again(terminal):
    for target in SessionState:
        assert can_transition_session(terminal, target) is False


def test_unfinished_sessions_hold_the_attempt_slot():
    assert is_unfinished(SessionState.ACTIVE) is True
    assert is_unfinished(SessionState.FINALIZING) is True
    for closed in (
        SessionState.COMPLETED,
        SessionState.TECHNICAL_FAILURE,
        SessionState.ABORTED,
    ):
        assert is_unfinished(closed) is False


def test_reason_is_mandatory_for_refusal_and_failure_only():
    assert requires_decision_reason(ReviewDecision.CONFIRMED) is False
    assert requires_decision_reason(ReviewDecision.REJECTED) is True
    assert requires_decision_reason(ReviewDecision.TECHNICAL_FAILURE) is True


def test_any_revision_needs_a_reason_even_when_confirming():
    assert requires_decision_reason(ReviewDecision.CONFIRMED, is_revision=True) is True


def test_error_codes_are_stable_strings():
    assert ProctoringErrorCode.QUOTA_EXHAUSTED == "proctoring_quota_exhausted"
    assert ProctoringErrorCode.NOT_REVIEWER == "proctoring_not_reviewer"
    assert ProctoringErrorCode.DRAFT_VERSION_CONFLICT == "proctoring_draft_version_conflict"
