"""SQLAlchemy models for proctoring.

Schema mirrors migrations ``0199_proctoring_core`` and
``0200_proctoring_review_and_quota``. Every table is tenant-scoped, has
RLS+FORCE RLS installed by those migrations, and is reachable only through
``app.modules.proctoring`` services.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

import sqlalchemy as sa
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ProctoringPolicy(Base):
    """Immutable snapshot of the conditions attached to a quiz version.

    Rows are never updated: changing conditions inserts a new ``version``.
    ``fingerprint`` makes two snapshots comparable without diffing JSON.
    """

    __tablename__ = "proctoring_policies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="RESTRICT"), nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    mode: Mapped[str] = mapped_column(String(16), nullable=False)
    required_camera_roles: Mapped[list[str]] = mapped_column(
        JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")
    )
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False)
    notification_version: Mapped[str] = mapped_column(String(32), nullable=False)
    content_release_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("content_releases.id", ondelete="RESTRICT"),
        nullable=True,
    )
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        UniqueConstraint("tenant_id", "quiz_id", "version", name="uq_proctoring_policy_version"),
        CheckConstraint(
            "mode IN ('none', 'camera', 'dual')", name="ck_proctoring_policy_mode"
        ),
        CheckConstraint(
            "retention_days BETWEEN 1 AND 3650", name="ck_proctoring_policy_retention"
        ),
        CheckConstraint(
            "jsonb_typeof(required_camera_roles) = 'array'",
            name="ck_proctoring_policy_roles_array",
        ),
        CheckConstraint(
            "fingerprint ~ '^[0-9a-f]{64}$'", name="ck_proctoring_policy_fingerprint"
        ),
        Index("ix_proctoring_policy_quiz", "tenant_id", "quiz_id"),
    )


class ProctoringPreparation(Base):
    """Equipment check before the attempt. Never consumes quota or a session."""

    __tablename__ = "proctoring_preparations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="RESTRICT"), nullable=False
    )
    policy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_policies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_assignments.id", ondelete="RESTRICT"), nullable=True
    )
    enrollment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("enrollments.id", ondelete="RESTRICT"), nullable=True
    )
    state: Mapped[str] = mapped_column(String(16), nullable=False, server_default=sa.text("'open'"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "state IN ('open', 'ready', 'started', 'expired', 'abandoned')",
            name="ck_proctoring_preparation_state",
        ),
        CheckConstraint(
            "assignment_id IS NOT NULL OR enrollment_id IS NOT NULL",
            name="ck_proctoring_preparation_target",
        ),
        Index(
            "uq_proctoring_preparation_open",
            "tenant_id",
            "user_id",
            "quiz_id",
            unique=True,
            postgresql_where=sa.text("state IN ('open', 'ready')"),
        ),
    )


class ProctoringSession(Base):
    """A started, quota-consuming attempt. One attempt owns at most one row."""

    __tablename__ = "proctoring_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quizzes.id", ondelete="RESTRICT"), nullable=False
    )
    preparation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_preparations.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )
    policy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_policies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_assignments.id", ondelete="RESTRICT"), nullable=True
    )
    enrollment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("enrollments.id", ondelete="RESTRICT"), nullable=True
    )
    quiz_attempt_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_attempts.id", ondelete="RESTRICT"), nullable=True
    )
    state: Mapped[str] = mapped_column(
        String(16), nullable=False, server_default=sa.text("'active'")
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    deadline_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    gap_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    gap_seconds: Mapped[int] = mapped_column(Integer, nullable=False, server_default=sa.text("0"))
    media_provider: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default=sa.text("'pending'")
    )
    media_external_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    quota_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "state IN ('active', 'finalizing', 'completed', 'technical_failure', 'aborted')",
            name="ck_proctoring_session_state",
        ),
        CheckConstraint(
            "assignment_id IS NOT NULL OR enrollment_id IS NOT NULL",
            name="ck_proctoring_session_target",
        ),
        CheckConstraint("gap_seconds >= 0", name="ck_proctoring_session_gap"),
        Index(
            "uq_proctoring_session_active_assignment",
            "tenant_id",
            "assignment_id",
            "user_id",
            unique=True,
            postgresql_where=sa.text(
                "assignment_id IS NOT NULL AND state IN ('active', 'finalizing')"
            ),
        ),
        Index(
            "uq_proctoring_session_active_enrollment",
            "tenant_id",
            "enrollment_id",
            "quiz_id",
            unique=True,
            postgresql_where=sa.text(
                "enrollment_id IS NOT NULL AND state IN ('active', 'finalizing')"
            ),
        ),
        Index("ix_proctoring_session_review", "tenant_id", "state", "started_at"),
    )


class ProctoringCameraBinding(Base):
    """One confirmed device per role. Replacement rotates ``generation``."""

    __tablename__ = "proctoring_camera_bindings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    role: Mapped[str] = mapped_column(String(8), nullable=False)
    generation: Mapped[int] = mapped_column(Integer, nullable=False)
    token_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    device_label: Mapped[str | None] = mapped_column(String(64), nullable=True)

    __table_args__ = (
        CheckConstraint("role IN ('front', 'side')", name="ck_proctoring_binding_role"),
        CheckConstraint("generation > 0", name="ck_proctoring_binding_generation"),
        CheckConstraint(
            "token_sha256 ~ '^[0-9a-f]{64}$'", name="ck_proctoring_binding_token"
        ),
        UniqueConstraint(
            "session_id", "role", "generation", name="uq_proctoring_binding_generation"
        ),
        Index(
            "uq_proctoring_binding_active",
            "session_id",
            "role",
            unique=True,
            postgresql_where=sa.text("revoked_at IS NULL"),
        ),
    )


class ProctoringMediaSegment(Base):
    """Acknowledged media fragment. Bytes live outside the database."""

    __tablename__ = "proctoring_media_segments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    role: Mapped[str] = mapped_column(String(8), nullable=False)
    generation: Mapped[int] = mapped_column(Integer, nullable=False)
    segment_index: Mapped[int] = mapped_column(Integer, nullable=False)
    byte_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    state: Mapped[str] = mapped_column(
        String(12), nullable=False, server_default=sa.text("'pending'")
    )
    capture_started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint("role IN ('front', 'side')", name="ck_proctoring_segment_role"),
        CheckConstraint("state IN ('pending', 'stored', 'missing')", name="ck_proctoring_segment_state"),
        CheckConstraint("segment_index >= 0", name="ck_proctoring_segment_index"),
        CheckConstraint("byte_size > 0", name="ck_proctoring_segment_size"),
        CheckConstraint("sha256 ~ '^[0-9a-f]{64}$'", name="ck_proctoring_segment_checksum"),
        CheckConstraint("duration_ms BETWEEN 1 AND 60000", name="ck_proctoring_segment_duration"),
        UniqueConstraint(
            "session_id",
            "role",
            "generation",
            "segment_index",
            name="uq_proctoring_segment_identity",
        ),
        Index("ix_proctoring_segment_session", "session_id", "role", "segment_index"),
    )


class ProctoringEvent(Base):
    """Technical or analyzer event on a track. Append-only."""

    __tablename__ = "proctoring_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    role: Mapped[str | None] = mapped_column(String(8), nullable=True)
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)
    source: Mapped[str] = mapped_column(String(16), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    detector_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, server_default=sa.text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "role IS NULL OR role IN ('front', 'side')", name="ck_proctoring_event_role"
        ),
        CheckConstraint(
            "source IN ('server', 'browser', 'analyzer')", name="ck_proctoring_event_source"
        ),
        CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at", name="ck_proctoring_event_interval"
        ),
        CheckConstraint("jsonb_typeof(payload) = 'object'", name="ck_proctoring_event_payload"),
        Index("ix_proctoring_event_session", "session_id", "started_at"),
    )


class ProctoringAnswerDraft(Base):
    """Versioned server-side answer draft for a proctored attempt."""

    __tablename__ = "proctoring_answer_drafts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=sa.text("0"))
    answers: Mapped[list[Any]] = mapped_column(
        JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint("version >= 0", name="ck_proctoring_draft_version"),
        CheckConstraint("jsonb_typeof(answers) = 'array'", name="ck_proctoring_draft_answers"),
    )


class ProctoringAttemptOutcome(Base):
    """Recognition status for an immutable quiz attempt, independent of video access."""

    __tablename__ = "proctoring_attempt_outcomes"

    quiz_attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quiz_attempts.id", ondelete="CASCADE"), primary_key=True
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'rejected', 'technical_failure')",
            name="ck_proctoring_attempt_outcome_status",
        ),
    )


class ProctoringReview(Base):
    """Reviewer decision. Append-only: revisions add a row."""

    __tablename__ = "proctoring_reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    reviewer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    previous_review_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("proctoring_reviews.id", ondelete="RESTRICT"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "decision IN ('confirmed', 'rejected', 'technical_failure')",
            name="ck_proctoring_review_decision",
        ),
        CheckConstraint(
            "decision = 'confirmed' OR (reason IS NOT NULL AND length(btrim(reason)) >= 3)",
            name="ck_proctoring_review_reason",
        ),
        Index("ix_proctoring_review_session", "session_id", "created_at"),
    )


class ProctoringReviewView(Base):
    """Audit of every media view (PR-12). Append-only."""

    __tablename__ = "proctoring_review_views"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    reviewer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    media_role: Mapped[str | None] = mapped_column(String(8), nullable=True)
    viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "media_role IS NULL OR media_role IN ('front', 'side')",
            name="ck_proctoring_view_role",
        ),
        Index("ix_proctoring_view_session", "session_id", "viewed_at"),
    )


class ProctoringQuotaLedger(Base):
    """One debit per started session; adjustments are explicit rows."""

    __tablename__ = "proctoring_quota_ledger"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    delta: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(32), nullable=False)
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="RESTRICT"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "reason IN ('start', 'release', 'adjustment')", name="ck_proctoring_quota_reason"
        ),
        CheckConstraint("delta <> 0", name="ck_proctoring_quota_delta"),
        Index(
            "uq_proctoring_quota_session",
            "session_id",
            unique=True,
            postgresql_where=sa.text("session_id IS NOT NULL"),
        ),
        Index("ix_proctoring_quota_period", "tenant_id", "period_start"),
    )


class ProctoringRetentionJob(Base):
    """Deletion schedule for one session's media."""

    __tablename__ = "proctoring_retention_jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("proctoring_sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    state: Mapped[str] = mapped_column(
        String(12), nullable=False, server_default=sa.text("'pending'")
    )
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default=sa.text("0"))
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "state IN ('pending', 'running', 'done', 'failed')",
            name="ck_proctoring_retention_state",
        ),
        CheckConstraint("attempts >= 0", name="ck_proctoring_retention_attempts"),
        Index("ix_proctoring_retention_due", "state", "due_at"),
    )
