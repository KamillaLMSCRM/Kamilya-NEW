from uuid import uuid4

from sqlalchemy import TIMESTAMP, Boolean, CheckConstraint, Column, ForeignKey, Integer, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class TenantSettings(Base):
    __tablename__ = "tenant_settings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    logo_url = Column(Text, nullable=True)
    primary_color = Column(Text, nullable=True)
    default_language = Column(Text, nullable=False, default="ru")
    self_enrollment = Column(Text, nullable=False, default="false")
    quiz_pass_threshold = Column(Text, nullable=False, default="80")
    invite_expiry_days = Column(Integer, nullable=False, default=3)
    # Per-tenant monthly LLM budget in USD cents (audit §6.3).
    # Default 5000 = $50/month. Set to 0 to disable the gate entirely
    # (call sites will skip the check when this is 0).
    # Override per-tenant via UPDATE tenant_settings SET monthly_llm_budget_usd_cents = X.
    monthly_llm_budget_usd_cents = Column(Integer, nullable=False, default=5000)
    # Proctoring is opt-in per organisation; both flags default to off so
    # existing tenants keep the plain quiz flow (PR-19, plan V2 §1).
    proctoring_camera_enabled = Column(Boolean, nullable=False, default=False, server_default="false")
    proctoring_dual_camera_enabled = Column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    proctoring_retention_days = Column(Integer, nullable=False, default=30, server_default="30")
    proctoring_session_quota = Column(Integer, nullable=True)
    proctoring_review_grants: Mapped[dict[str, object]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default="{}"
    )
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("default_language IN ('ru', 'kk', 'en')", name="ck_tenant_lang"),
        CheckConstraint(
            "invite_expiry_days BETWEEN 1 AND 30",
            name="ck_tenant_invite_expiry",
        ),
        CheckConstraint("monthly_llm_budget_usd_cents >= 0", name="ck_tenant_llm_budget_nonneg"),
        CheckConstraint(
            "proctoring_retention_days BETWEEN 1 AND 3650",
            name="ck_tenant_proctoring_retention",
        ),
        CheckConstraint(
            "proctoring_session_quota IS NULL OR proctoring_session_quota >= 0",
            name="ck_tenant_proctoring_quota",
        ),
    )
