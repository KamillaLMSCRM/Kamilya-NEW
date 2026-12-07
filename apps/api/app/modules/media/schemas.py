"""Request and response models for the media module."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class PreparationCreate(BaseModel):
    quiz_id: UUID
    policy_id: UUID
    assignment_id: UUID | None = None
    enrollment_id: UUID | None = None
    ttl_seconds: int = Field(default=1800, ge=60, le=7200)


class PreparationOut(BaseModel):
    id: UUID
    state: str
    expires_at: datetime
    roles: list[str]


class TicketOut(BaseModel):
    ticket: str
    role: str
    generation: int
    expires_at: datetime
    prefix: str


class PreparationRoleStatus(BaseModel):
    role: str
    delivered: bool


class PreparationStatusOut(BaseModel):
    id: UUID
    state: str
    ready: bool
    roles: list[PreparationRoleStatus]


class QuizProctoringOut(BaseModel):
    """Everything the computer needs to run or skip the recording step."""

    enabled: bool
    reason: str | None = None
    policy_id: UUID | None = None
    mode: str | None = None
    camera_roles: list[str] = Field(default_factory=list)
    retention_days: int | None = None
    preparation_id: UUID | None = None
    session_id: UUID | None = None
    session_state: str | None = None


class ReviewQueueItem(BaseModel):
    session_id: UUID
    quiz_id: UUID
    quiz_title: str | None = None
    student_name: str | None = None
    state: str
    started_at: datetime
    finalized_at: datetime | None = None
    gap_seconds: int = 0


class ReviewIn(BaseModel):
    decision: str = Field(pattern="^(confirmed|rejected|technical_failure)$")
    reason: str | None = Field(default=None, max_length=1000)


class ReviewOut(BaseModel):
    session_id: UUID
    decision: str
    state: str
    created_at: datetime


class PolicyOut(BaseModel):
    quiz_id: UUID
    version: int
    mode: str
    retention_days: int
    notification_version: str
    camera_roles: list[str]


class PolicyIn(BaseModel):
    mode: str = Field(pattern="^(none|camera|dual)$")
    retention_days: int = Field(ge=1, le=3650)
    notification_version: str = Field(min_length=1, max_length=32)


class PresignSegment(BaseModel):
    index: int = Field(ge=0)
    key: str
    url: str


class PresignRequest(BaseModel):
    role: str
    generation: int = Field(default=1, ge=1)
    indexes: list[int] = Field(min_length=1, max_length=50)
    session_id: UUID | None = None
    preparation_id: UUID | None = None


class PresignResponse(BaseModel):
    segments: list[PresignSegment]
    expires_in: int


class ConfirmRequest(BaseModel):
    role: str
    generation: int = Field(default=1, ge=1)
    index: int = Field(ge=0)
    size: int = Field(gt=0)
    sha256: str = Field(min_length=64, max_length=64)
    capture_started_at: datetime
    duration_ms: int = Field(gt=0, le=60_000)
    session_id: UUID | None = None
    preparation_id: UUID | None = None


class ConfirmResponse(BaseModel):
    accepted: bool
    code: str | None = None
    gap: bool = False


class SessionCreate(BaseModel):
    preparation_id: UUID
    duration_minutes: int = Field(gt=0, le=480)


class SessionOut(BaseModel):
    id: UUID
    state: str
    started_at: datetime
    deadline_at: datetime
    quiz_id: UUID


class FinalizeResponse(BaseModel):
    state: str
    upload_window_ends_at: datetime


class PlaybackSegment(BaseModel):
    index: int
    url: str
    duration_ms: int
    capture_started_at: datetime


class PlaybackResponse(BaseModel):
    role: str
    state: str
    timeline: dict[str, Any]
    segments: list[PlaybackSegment]
    assembled_url: str | None = None


class EventIn(BaseModel):
    session_id: UUID | None = None
    preparation_id: UUID | None = None
    role: str | None = None
    event_type: str = Field(min_length=1, max_length=48)
    source: str = Field(pattern="^(server|browser|analyzer)$")
    started_at: datetime
    ended_at: datetime | None = None
    detector_version: str | None = Field(default=None, max_length=32)
    payload: dict[str, Any] = Field(default_factory=dict)


class EventOut(BaseModel):
    accepted: bool


class HealthOut(BaseModel):
    session_id: UUID
    state: str
    segments_stored: int
    segments_missing: int
    gap_seconds: int
    assembled: bool
