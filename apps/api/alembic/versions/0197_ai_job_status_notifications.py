"""Send a tenant-scoped wakeup after a change to a generation job commits."""

import re

from alembic import op

revision = "0197"
down_revision = "0196"
branch_labels = depends_on = None


def schema_name() -> str:
    name = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", name):
        raise ValueError("Invalid schema for generation job notifications")
    return name


def upgrade() -> None:
    schema = schema_name()
    op.execute(f"""
        CREATE FUNCTION "{schema}".notify_ai_job_status() RETURNS trigger
        LANGUAGE plpgsql SET search_path = pg_catalog AS $$
        BEGIN
            IF TG_OP IN ('UPDATE', 'DELETE') THEN
                PERFORM pg_notify('kamilya_ai_job_status', OLD.tenant_id::text);
            END IF;
            IF TG_OP IN ('INSERT', 'UPDATE') THEN
                PERFORM pg_notify('kamilya_ai_job_status', NEW.tenant_id::text);
            END IF;
            RETURN NULL;
        END;
        $$
    """)
    op.execute(f"""
        CREATE TRIGGER kamilya_ai_job_status_changed
        AFTER INSERT OR UPDATE OR DELETE ON "{schema}".ai_jobs
        FOR EACH ROW EXECUTE FUNCTION "{schema}".notify_ai_job_status()
    """)


def downgrade() -> None:
    schema = schema_name()
    op.execute(f'DROP TRIGGER kamilya_ai_job_status_changed ON "{schema}".ai_jobs')
    op.execute(f'DROP FUNCTION "{schema}".notify_ai_job_status()')
