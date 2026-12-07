"""Proctoring domain module."""

from __future__ import annotations

from app.modules.proctoring.states import (
    CameraRole,
    EventSource,
    MediaSegmentState,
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

__all__ = [
    "CameraRole",
    "EventSource",
    "MediaSegmentState",
    "PreparationState",
    "ProctoringErrorCode",
    "ProctoringMode",
    "ProctoringTransitionError",
    "ReviewDecision",
    "SessionState",
    "can_transition",
    "can_transition_session",
    "is_unfinished",
    "required_camera_roles",
    "requires_decision_reason",
    "requires_second_camera",
    "transition",
    "transition_session",
]
