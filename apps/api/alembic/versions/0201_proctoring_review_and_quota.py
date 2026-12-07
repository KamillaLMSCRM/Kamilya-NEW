"""Proctoring review, quota and retention, plus tenant-level switches.

Review rows are append-only. Quota is a ledger so a session can be charged at
most once. Tenant settings gain the two mode flags, retention and the period
quota; defaults keep proctoring off for every existing organisation.
"""

import re

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from alembic import op

revision = "0201"
down_revision = "0200"
branch_labels = depends_on = None

TENANT = "tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid"


def schema_name() -> str:
    name = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", name):
        raise ValueError("Unsafe proctoring schema")
    return name


def apply_rls(schema: str, table: str, *, mutable: bool = False) -> None:
    target = f'"{schema}".{table}'
    superadmin = "COALESCE(current_setting('app.is_superadmin',true),'false')='true'"
    op.execute(f"ALTER TABLE {target} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {target} FORCE ROW LEVEL SECURITY")
    op.execute(f"REVOKE ALL ON {target} FROM PUBLIC,lms_app")
    for role in ("anon", "authenticated", "service_role", "lms_recovery"):
        op.execute(
            f"DO $$ BEGIN IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='{role}') "
            f"THEN EXECUTE 'REVOKE ALL ON {target} FROM {role}'; END IF; END $$"
        )
    grants = "SELECT,INSERT,DELETE"
    if mutable:
        grants = f"{grants},UPDATE"
    op.execute(f"GRANT {grants} ON {target} TO lms_app")

    op.execute(
        f"CREATE POLICY {table}_read ON {target} FOR SELECT TO lms_app USING ({TENANT})"
    )
    op.execute(
        f"CREATE POLICY {table}_insert ON {target} FOR INSERT TO lms_app WITH CHECK ({TENANT})"
    )
    if mutable:
        op.execute(
            f"CREATE POLICY {table}_update ON {target} FOR UPDATE TO lms_app "
            f"USING ({TENANT}) WITH CHECK ({TENANT})"
        )
    op.execute(
        f"CREATE POLICY {table}_purge ON {target} FOR DELETE TO lms_app "
        f"USING ({TENANT} AND {superadmin})"
    )


def upgrade() -> None:
    schema = schema_name()

    op.create_table(
        "proctoring_attempt_outcomes",
        sa.Column(
            "quiz_attempt_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quiz_attempts.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(20), nullable=False),
        sa.CheckConstraint(
            "status IN ('pending', 'confirmed', 'rejected', 'technical_failure')",
            name="ck_proctoring_attempt_outcome_status",
        ),
        schema=schema,
    )
    apply_rls(schema, "proctoring_attempt_outcomes", mutable=True)

    op.create_table(
        "proctoring_reviews",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "session_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "reviewer_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("decision", sa.String(20), nullable=False),
        sa.Column("reason", sa.Text, nullable=True),
        sa.Column(
            "previous_review_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_reviews.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "decision IN ('confirmed', 'rejected', 'technical_failure')",
            name="ck_proctoring_review_decision",
        ),
        sa.CheckConstraint(
            "decision = 'confirmed' OR (reason IS NOT NULL AND length(btrim(reason)) >= 3)",
            name="ck_proctoring_review_reason",
        ),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_review_session",
        "proctoring_reviews",
        ["session_id", "created_at"],
        schema=schema,
    )

    op.create_table(
        "proctoring_review_views",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "session_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "reviewer_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("media_role", sa.String(8), nullable=True),
        sa.Column(
            "viewed_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "media_role IS NULL OR media_role IN ('front', 'side')",
            name="ck_proctoring_view_role",
        ),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_view_session",
        "proctoring_review_views",
        ["session_id", "viewed_at"],
        schema=schema,
    )

    op.create_table(
        "proctoring_quota_ledger",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("period_start", sa.Date, nullable=False),
        sa.Column("delta", sa.Integer, nullable=False),
        sa.Column("reason", sa.String(32), nullable=False),
        sa.Column(
            "session_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_sessions.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "reason IN ('start', 'release', 'adjustment')", name="ck_proctoring_quota_reason"
        ),
        sa.CheckConstraint("delta <> 0", name="ck_proctoring_quota_delta"),
        schema=schema,
    )
    op.create_index(
        "uq_proctoring_quota_session",
        "proctoring_quota_ledger",
        ["session_id"],
        unique=True,
        schema=schema,
        postgresql_where=sa.text("session_id IS NOT NULL"),
    )
    op.create_index(
        "ix_proctoring_quota_period",
        "proctoring_quota_ledger",
        ["tenant_id", "period_start"],
        schema=schema,
    )

    op.create_table(
        "proctoring_retention_jobs",
        sa.Column(
            "id",
            UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "session_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_sessions.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("state", sa.String(12), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("attempts", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("last_error", sa.Text, nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "state IN ('pending', 'running', 'done', 'failed')",
            name="ck_proctoring_retention_state",
        ),
        sa.CheckConstraint("attempts >= 0", name="ck_proctoring_retention_attempts"),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_retention_due",
        "proctoring_retention_jobs",
        ["state", "due_at"],
        schema=schema,
    )

    apply_rls(schema, "proctoring_reviews")
    apply_rls(schema, "proctoring_review_views")
    apply_rls(schema, "proctoring_quota_ledger")
    apply_rls(schema, "proctoring_retention_jobs", mutable=True)

    # Background jobs must find due work across tenants without weakening RLS:
    # this function runs as its owner, and every subsequent write still runs
    # under the tenant context set per row.
    op.execute(
        f'''CREATE FUNCTION "{schema}".proctoring_due_retention(p_limit integer)
        RETURNS TABLE(session_id uuid, tenant_id uuid)
        LANGUAGE sql SECURITY DEFINER SET search_path="{schema}",pg_temp AS $$
            SELECT j.session_id, j.tenant_id
            FROM "{schema}".proctoring_retention_jobs AS j
            WHERE j.state = 'pending' AND j.due_at <= now()
            ORDER BY j.due_at
            LIMIT greatest(1, least(p_limit, 500))
        $$'''
    )
    op.execute(
        f'GRANT EXECUTE ON FUNCTION "{schema}".proctoring_due_retention(integer) TO lms_app'
    )

    op.add_column(
        "tenant_settings",
        sa.Column(
            "proctoring_camera_enabled",
            sa.Boolean,
            nullable=False,
            server_default=sa.text("false"),
        ),
        schema=schema,
    )
    op.add_column(
        "tenant_settings",
        sa.Column(
            "proctoring_dual_camera_enabled",
            sa.Boolean,
            nullable=False,
            server_default=sa.text("false"),
        ),
        schema=schema,
    )
    op.add_column(
        "tenant_settings",
        sa.Column(
            "proctoring_retention_days",
            sa.Integer,
            nullable=False,
            server_default=sa.text("30"),
        ),
        schema=schema,
    )
    op.add_column(
        "tenant_settings",
        sa.Column("proctoring_session_quota", sa.Integer, nullable=True),
        schema=schema,
    )
    op.add_column(
        "tenant_settings",
        sa.Column("proctoring_review_grants", JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        schema=schema,
    )
    op.create_check_constraint(
        "ck_tenant_proctoring_retention",
        "tenant_settings",
        "proctoring_retention_days BETWEEN 1 AND 3650",
        schema=schema,
    )
    op.create_check_constraint(
        "ck_tenant_proctoring_quota",
        "tenant_settings",
        "proctoring_session_quota IS NULL OR proctoring_session_quota >= 0",
        schema=schema,
    )


def downgrade() -> None:
    schema = schema_name()
    op.execute(
        f'DROP FUNCTION IF EXISTS "{schema}".proctoring_due_retention(integer)'
    )
    op.drop_constraint(
        "ck_tenant_proctoring_quota", "tenant_settings", type_="check", schema=schema
    )
    op.drop_constraint(
        "ck_tenant_proctoring_retention", "tenant_settings", type_="check", schema=schema
    )
    for column in (
        "proctoring_review_grants",
        "proctoring_session_quota",
        "proctoring_retention_days",
        "proctoring_dual_camera_enabled",
        "proctoring_camera_enabled",
    ):
        op.drop_column("tenant_settings", column, schema=schema)

    for table in (
        "proctoring_attempt_outcomes",
        "proctoring_retention_jobs",
        "proctoring_quota_ledger",
        "proctoring_review_views",
        "proctoring_reviews",
    ):
        op.drop_table(table, schema=schema)
