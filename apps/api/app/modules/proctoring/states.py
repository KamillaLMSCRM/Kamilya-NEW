"""Proctoring domain vocabulary: modes, states, transitions and error codes.

This module is the single source of truth for the state machine described in
``docs/product/contract-modules/PROCTORING-01``. Endpoints must not invent
their own transitions: they call :func:`transition` and let it reject moves
that the contract does not allow.
"""

from __future__ import annotations

from enum import StrEnum


class ProctoringMode(StrEnum):
    """Recording mode attached to a quiz. Default for every new quiz is NONE."""

    NONE = "none"
    CAMERA = "camera"
    DUAL = "dual"


class CameraRole(StrEnum):
    """Camera tracks. ``front`` is the computer, ``side`` is the phone."""

    FRONT = "front"
    SIDE = "side"


class PreparationState(StrEnum):
    OPEN = "open"
    READY = "ready"
    STARTED = "started"
    EXPIRED = "expired"
    ABANDONED = "abandoned"


class SessionState(StrEnum):
    ACTIVE = "active"
    FINALIZING = "finalizing"
    COMPLETED = "completed"
    TECHNICAL_FAILURE = "technical_failure"
    ABORTED = "aborted"


class ReviewDecision(StrEnum):
    CONFIRMED = "confirmed"
    REJECTED = "rejected"
    TECHNICAL_FAILURE = "technical_failure"


class MediaSegmentState(StrEnum):
    PENDING = "pending"
    STORED = "stored"
    MISSING = "missing"


class EventSource(StrEnum):
    SERVER = "server"
    BROWSER = "browser"
    ANALYZER = "analyzer"


class ProctoringErrorCode(StrEnum):
    """Stable error codes shared by API, web and tests."""

    MODE_DISABLED = "proctoring_mode_disabled"
    QUOTA_EXHAUSTED = "proctoring_quota_exhausted"
    CAMERA_REQUIRED = "proctoring_camera_required"
    CAMERA_NOT_READY = "proctoring_camera_not_ready"
    PREPARATION_EXPIRED = "proctoring_preparation_expired"
    PREPARATION_ALREADY_STARTED = "proctoring_preparation_already_started"
    QR_EXPIRED = "proctoring_qr_expired"
    QR_ATTEMPTS_EXCEEDED = "proctoring_qr_attempts_exceeded"
    BINDING_ALREADY_CONFIRMED = "proctoring_binding_already_confirmed"
    SESSION_NOT_ACTIVE = "proctoring_session_not_active"
    DEADLINE_PASSED = "proctoring_deadline_passed"
    DRAFT_VERSION_CONFLICT = "proctoring_draft_version_conflict"
    NOT_REVIEWER = "proctoring_not_reviewer"
    MEDIA_UNAVAILABLE = "proctoring_media_unavailable"
    ANALYSIS_UNAVAILABLE = "proctoring_analysis_unavailable"


class ProctoringTransitionError(ValueError):
    """Raised when a caller tries a state move the contract does not allow."""

    code = "proctoring_invalid_transition"

    def __init__(self, current: str, target: str) -> None:
        super().__init__(f"proctoring transition {current} -> {target} is not allowed")
        self.current = current
        self.target = target


# ``none`` records nothing, so it requires no camera at all.
_MODE_ROLES: dict[ProctoringMode, tuple[CameraRole, ...]] = {
    ProctoringMode.NONE: (),
    ProctoringMode.CAMERA: (CameraRole.FRONT,),
    ProctoringMode.DUAL: (CameraRole.FRONT, CameraRole.SIDE),
}

PREPARATION_TRANSITIONS: dict[PreparationState, frozenset[PreparationState]] = {
    PreparationState.OPEN: frozenset(
        {
            PreparationState.READY,
            PreparationState.EXPIRED,
            PreparationState.ABANDONED,
        }
    ),
    # A camera can drop between the check and the start; the participant goes
    # back to ``open`` and repeats the equipment check.
    PreparationState.READY: frozenset(
        {
            PreparationState.OPEN,
            PreparationState.STARTED,
            PreparationState.EXPIRED,
            PreparationState.ABANDONED,
        }
    ),
    PreparationState.STARTED: frozenset(),
    PreparationState.EXPIRED: frozenset(),
    PreparationState.ABANDONED: frozenset(),
}

SESSION_TRANSITIONS: dict[SessionState, frozenset[SessionState]] = {
    SessionState.ACTIVE: frozenset(
        {
            SessionState.FINALIZING,
            SessionState.COMPLETED,
            SessionState.TECHNICAL_FAILURE,
            SessionState.ABORTED,
        }
    ),
    SessionState.FINALIZING: frozenset(
        {
            SessionState.COMPLETED,
            SessionState.TECHNICAL_FAILURE,
        }
    ),
    SessionState.COMPLETED: frozenset(),
    SessionState.TECHNICAL_FAILURE: frozenset(),
    SessionState.ABORTED: frozenset(),
}

# A session in these states still owns the "one active attempt" slot.
UNFINISHED_SESSION_STATES = frozenset(
    {
        SessionState.ACTIVE,
        SessionState.FINALIZING,
    }
)

# Decisions are append-only, so this only guards a fresh decision.
REVIEW_DECISIONS_REQUIRING_REASON = frozenset(
    {
        ReviewDecision.REJECTED,
        ReviewDecision.TECHNICAL_FAILURE,
    }
)

MIN_REASON_LENGTH = 3


def required_camera_roles(mode: ProctoringMode | str) -> tuple[CameraRole, ...]:
    """Return the mandatory tracks for the mode, in capture order."""

    return _MODE_ROLES[ProctoringMode(mode)]


def requires_second_camera(mode: ProctoringMode | str) -> bool:
    return ProctoringMode(mode) is ProctoringMode.DUAL


def is_unfinished(state: SessionState | str) -> bool:
    return SessionState(state) in UNFINISHED_SESSION_STATES


def can_transition(current: PreparationState | str, target: PreparationState | str) -> bool:
    return PreparationState(target) in PREPARATION_TRANSITIONS[PreparationState(current)]


def can_transition_session(
    current: SessionState | str, target: SessionState | str
) -> bool:
    return SessionState(target) in SESSION_TRANSITIONS[SessionState(current)]


def transition(current: PreparationState | str, target: PreparationState | str) -> PreparationState:
    """Validate and return the new preparation state."""

    if not can_transition(current, target):
        raise ProctoringTransitionError(str(current), str(target))
    return PreparationState(target)


def transition_session(
    current: SessionState | str, target: SessionState | str
) -> SessionState:
    """Validate and return the new session state."""

    if not can_transition_session(current, target):
        raise ProctoringTransitionError(str(current), str(target))
    return SessionState(target)


def requires_decision_reason(
    decision: ReviewDecision | str, *, is_revision: bool = False
) -> bool:
    """Every rejection, technical failure and any revision needs a reason."""

    if is_revision:
        return True
    return ReviewDecision(decision) in REVIEW_DECISIONS_REQUIRING_REASON
