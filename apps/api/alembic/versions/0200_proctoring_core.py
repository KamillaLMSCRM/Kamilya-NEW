"""Create the proctoring core: policy snapshots, preparations, sessions, media.

Additive only. Existing quizzes keep working: no existing column changes and
``proctoring_policies.mode`` defaults to ``none`` at the application level.
"""

import re

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from alembic import op

revision = "0200"
down_revision = "0199"
branch_labels = depends_on = None

TENANT = "tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid"
USER = "user_id=NULLIF(current_setting('app.user_id',true),'')::uuid"


def schema_name() -> str:
    name = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", name):
        raise ValueError("Unsafe proctoring schema")
    return name


def apply_rls(
    schema: str,
    table: str,
    *,
    scope: str,
    reviewer_read: bool = False,
    mutable: bool = False,
    system_update: bool = False,
) -> None:
    """Install RLS for one proctoring table.

    ``scope`` decides who owns a row:

    * ``tenant`` — organisation-wide row (policies, reviews, quota, retention).
    * ``user`` — owned by the participant directly (preparations, sessions).
    * ``session`` — owned through ``session_id`` (bindings, media, events,
      drafts); used where the row has no ``user_id`` column of its own.

    Review endpoints set the reviewer flag and the granted target IDs for
    the current transaction. The flag alone never reveals a session.
    Updates stay tenant-scoped where a background task (deadline close,
    retention) must move a row without an authenticated participant.
    """

    target = f'"{schema}".{table}'
    superadmin = "COALESCE(current_setting('app.is_superadmin',true),'false')='true'"
    reviewer = "COALESCE(current_setting('app.proctoring_reviewer',true),'false')='true'"
    scope_check = (
        "assignment_id=ANY(string_to_array(NULLIF(current_setting('app.proctoring_assignments',true),''),',')::uuid[]) "
        "OR enrollment_id=ANY(string_to_array(NULLIF(current_setting('app.proctoring_enrollments',true),''),',')::uuid[])"
    )
    owner = (
        f"EXISTS (SELECT 1 FROM \"{schema}\".proctoring_sessions AS s "
        f"WHERE s.id = {table}.session_id "
        f"AND s.user_id = NULLIF(current_setting('app.user_id',true),'')::uuid)"
    )

    if scope == "tenant":
        read_condition = TENANT
        write_condition = TENANT
    elif scope == "user":
        readers = USER + (f" OR ({reviewer} AND ({scope_check}))" if reviewer_read else "")
        read_condition = f"{TENANT} AND ({readers} OR {superadmin})"
        write_condition = TENANT if system_update else f"{TENANT} AND {USER}"
    elif scope == "session":
        session_visible = (
            f'EXISTS (SELECT 1 FROM "{schema}".proctoring_sessions AS s '
            f'WHERE s.id={table}.session_id AND s.tenant_id={table}.tenant_id)'
        )
        reviewer_access = reviewer
        if table == "proctoring_media_segments":
            reviewer_access += " AND current_setting('app.proctoring_view_media',true)='true'"
        readers = owner + (f" OR ({reviewer_access} AND {session_visible})" if reviewer_read else "")
        read_condition = f"{TENANT} AND ({readers} OR {superadmin})"
        write_condition = TENANT
    else:  # pragma: no cover - guarded by callers
        raise ValueError(f"Unsupported proctoring RLS scope: {scope}")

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
        f"CREATE POLICY {table}_read ON {target} FOR SELECT TO lms_app "
        f"USING ({read_condition})"
    )
    op.execute(
        f"CREATE POLICY {table}_insert ON {target} FOR INSERT TO lms_app "
        f"WITH CHECK ({write_condition})"
    )
    if mutable:
        op.execute(
            f"CREATE POLICY {table}_update ON {target} FOR UPDATE TO lms_app "
            f"USING ({write_condition}) WITH CHECK ({write_condition})"
        )
    op.execute(
        f"CREATE POLICY {table}_purge ON {target} FOR DELETE TO lms_app "
        f"USING ({TENANT} AND {superadmin})"
    )


def upgrade() -> None:
    schema = schema_name()

    op.create_table(
        "proctoring_policies",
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
            "quiz_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quizzes.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("required_camera_roles", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("retention_days", sa.Integer, nullable=False),
        sa.Column("notification_version", sa.String(32), nullable=False),
        sa.Column(
            "content_release_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.content_releases.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("fingerprint", sa.String(64), nullable=False),
        sa.Column(
            "created_by",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "tenant_id", "quiz_id", "version", name="uq_proctoring_policy_version"
        ),
        sa.CheckConstraint("mode IN ('none', 'camera', 'dual')", name="ck_proctoring_policy_mode"),
        sa.CheckConstraint(
            "retention_days BETWEEN 1 AND 3650", name="ck_proctoring_policy_retention"
        ),
        sa.CheckConstraint(
            "jsonb_typeof(required_camera_roles) = 'array'",
            name="ck_proctoring_policy_roles_array",
        ),
        sa.CheckConstraint(
            "fingerprint ~ '^[0-9a-f]{64}$'", name="ck_proctoring_policy_fingerprint"
        ),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_policy_quiz",
        "proctoring_policies",
        ["tenant_id", "quiz_id"],
        schema=schema,
    )

    op.create_table(
        "proctoring_preparations",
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
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "quiz_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quizzes.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "policy_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_policies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "assignment_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quiz_assignments.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "enrollment_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.enrollments.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("state", sa.String(16), nullable=False, server_default=sa.text("'open'")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "state IN ('open', 'ready', 'started', 'expired', 'abandoned')",
            name="ck_proctoring_preparation_state",
        ),
        sa.CheckConstraint(
            "assignment_id IS NOT NULL OR enrollment_id IS NOT NULL",
            name="ck_proctoring_preparation_target",
        ),
        schema=schema,
    )
    op.create_index(
        "uq_proctoring_preparation_open",
        "proctoring_preparations",
        ["tenant_id", "user_id", "quiz_id"],
        unique=True,
        schema=schema,
        postgresql_where=sa.text("state IN ('open', 'ready')"),
    )

    op.create_table(
        "proctoring_sessions",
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
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "quiz_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quizzes.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "preparation_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_preparations.id", ondelete="RESTRICT"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "policy_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.proctoring_policies.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "assignment_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quiz_assignments.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "enrollment_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.enrollments.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "quiz_attempt_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.quiz_attempts.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("state", sa.String(16), nullable=False, server_default=sa.text("'active'")),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("deadline_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finalized_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("gap_started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("gap_seconds", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("media_provider", sa.String(32), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("media_external_id", sa.String(128), nullable=True),
        sa.Column("quota_period_start", sa.Date, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "state IN ('active', 'finalizing', 'completed', 'technical_failure', 'aborted')",
            name="ck_proctoring_session_state",
        ),
        sa.CheckConstraint(
            "assignment_id IS NOT NULL OR enrollment_id IS NOT NULL",
            name="ck_proctoring_session_target",
        ),
        sa.CheckConstraint("gap_seconds >= 0", name="ck_proctoring_session_gap"),
        schema=schema,
    )
    op.create_index(
        "uq_proctoring_session_active_assignment",
        "proctoring_sessions",
        ["tenant_id", "assignment_id", "user_id"],
        unique=True,
        schema=schema,
        postgresql_where=sa.text(
            "assignment_id IS NOT NULL AND state IN ('active', 'finalizing')"
        ),
    )
    op.create_index(
        "uq_proctoring_session_active_enrollment",
        "proctoring_sessions",
        ["tenant_id", "enrollment_id", "quiz_id"],
        unique=True,
        schema=schema,
        postgresql_where=sa.text(
            "enrollment_id IS NOT NULL AND state IN ('active', 'finalizing')"
        ),
    )
    op.create_index(
        "ix_proctoring_session_review",
        "proctoring_sessions",
        ["tenant_id", "state", "started_at"],
        schema=schema,
    )

    op.create_table(
        "proctoring_camera_bindings",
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
        sa.Column("role", sa.String(8), nullable=False),
        sa.Column("generation", sa.Integer, nullable=False),
        sa.Column("token_sha256", sa.String(64), nullable=False),
        sa.Column(
            "issued_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("device_label", sa.String(64), nullable=True),
        sa.CheckConstraint("role IN ('front', 'side')", name="ck_proctoring_binding_role"),
        sa.CheckConstraint("generation > 0", name="ck_proctoring_binding_generation"),
        sa.CheckConstraint(
            "token_sha256 ~ '^[0-9a-f]{64}$'", name="ck_proctoring_binding_token"
        ),
        sa.UniqueConstraint(
            "session_id", "role", "generation", name="uq_proctoring_binding_generation"
        ),
        schema=schema,
    )
    op.create_index(
        "uq_proctoring_binding_active",
        "proctoring_camera_bindings",
        ["session_id", "role"],
        unique=True,
        schema=schema,
        postgresql_where=sa.text("revoked_at IS NULL"),
    )

    op.create_table(
        "proctoring_media_segments",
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
        sa.Column("role", sa.String(8), nullable=False),
        sa.Column("generation", sa.Integer, nullable=False),
        sa.Column("segment_index", sa.Integer, nullable=False),
        sa.Column("byte_size", sa.BigInteger, nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("state", sa.String(12), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("capture_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_ms", sa.Integer, nullable=False),
        sa.Column(
            "received_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("role IN ('front', 'side')", name="ck_proctoring_segment_role"),
        sa.CheckConstraint(
            "state IN ('pending', 'stored', 'missing')", name="ck_proctoring_segment_state"
        ),
        sa.CheckConstraint("segment_index >= 0", name="ck_proctoring_segment_index"),
        sa.CheckConstraint("byte_size > 0", name="ck_proctoring_segment_size"),
        sa.CheckConstraint("sha256 ~ '^[0-9a-f]{64}$'", name="ck_proctoring_segment_checksum"),
        sa.CheckConstraint("duration_ms BETWEEN 1 AND 60000", name="ck_proctoring_segment_duration"),
        sa.UniqueConstraint(
            "session_id",
            "role",
            "generation",
            "segment_index",
            name="uq_proctoring_segment_identity",
        ),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_segment_session",
        "proctoring_media_segments",
        ["session_id", "role", "segment_index"],
        schema=schema,
    )

    op.create_table(
        "proctoring_events",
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
        sa.Column("role", sa.String(8), nullable=True),
        sa.Column("event_type", sa.String(48), nullable=False),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("detector_version", sa.String(32), nullable=True),
        sa.Column("payload", JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "role IS NULL OR role IN ('front', 'side')", name="ck_proctoring_event_role"
        ),
        sa.CheckConstraint(
            "source IN ('server', 'browser', 'analyzer')", name="ck_proctoring_event_source"
        ),
        sa.CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at", name="ck_proctoring_event_interval"
        ),
        sa.CheckConstraint("jsonb_typeof(payload) = 'object'", name="ck_proctoring_event_payload"),
        schema=schema,
    )
    op.create_index(
        "ix_proctoring_event_session",
        "proctoring_events",
        ["session_id", "started_at"],
        schema=schema,
    )

    op.create_table(
        "proctoring_answer_drafts",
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
        sa.Column(
            "user_id",
            UUID(as_uuid=True),
            sa.ForeignKey(f"{schema}.users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("answers", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("version >= 0", name="ck_proctoring_draft_version"),
        sa.CheckConstraint("jsonb_typeof(answers) = 'array'", name="ck_proctoring_draft_answers"),
        schema=schema,
    )

    apply_rls(schema, "proctoring_policies", scope="tenant")
    apply_rls(
        schema,
        "proctoring_preparations",
        scope="user",
        mutable=True,
        system_update=True,
    )
    apply_rls(
        schema,
        "proctoring_sessions",
        scope="user",
        reviewer_read=True,
        mutable=True,
        system_update=True,
    )
    apply_rls(schema, "proctoring_camera_bindings", scope="session", mutable=True)
    apply_rls(
        schema,
        "proctoring_media_segments",
        scope="session",
        reviewer_read=True,
        mutable=True,
    )
    apply_rls(
        schema,
        "proctoring_events",
        scope="session",
        reviewer_read=True,
    )
    apply_rls(schema, "proctoring_answer_drafts", scope="session", mutable=True)

    install_segment_immutability(schema)


def install_segment_immutability(schema: str) -> None:
    """A confirmed segment cannot be rewritten.

    Retries are legitimate, but they must return the previous result. The
    trigger rejects a second write that changes identity or bytes, so a race
    between two tabs cannot silently replace accepted evidence.
    """

    op.execute(
        f'''CREATE FUNCTION "{schema}".proctoring_segment_immutable() RETURNS trigger
        LANGUAGE plpgsql SET search_path="{schema}",pg_temp AS $$
        BEGIN
            IF OLD.state IN ('stored', 'missing') AND (
                NEW.session_id IS DISTINCT FROM OLD.session_id
                OR NEW.role IS DISTINCT FROM OLD.role
                OR NEW.generation IS DISTINCT FROM OLD.generation
                OR NEW.segment_index IS DISTINCT FROM OLD.segment_index
                OR NEW.sha256 IS DISTINCT FROM OLD.sha256
                OR NEW.byte_size IS DISTINCT FROM OLD.byte_size
                OR NEW.duration_ms IS DISTINCT FROM OLD.duration_ms
            ) THEN
                RAISE EXCEPTION 'proctoring_segment_immutable'
                    USING ERRCODE='check_violation';
            END IF;
            RETURN NEW;
        END $$'''
    )
    op.execute(
        f'''CREATE TRIGGER proctoring_segment_immutable
        BEFORE UPDATE ON "{schema}".proctoring_media_segments
        FOR EACH ROW EXECUTE FUNCTION "{schema}".proctoring_segment_immutable()'''
    )


def downgrade() -> None:
    schema = schema_name()
    op.execute(f'DROP FUNCTION IF EXISTS "{schema}".proctoring_segment_immutable() CASCADE')
    for table in (
        "proctoring_answer_drafts",
        "proctoring_events",
        "proctoring_media_segments",
        "proctoring_camera_bindings",
        "proctoring_sessions",
        "proctoring_preparations",
        "proctoring_policies",
    ):
        op.drop_table(table, schema=schema)
