"""Wake document review readers after an editorial event commits."""

import re

from alembic import op

revision = "0198"
down_revision = "0197"
branch_labels = depends_on = None


def schema_name() -> str:
    name = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", name):
        raise ValueError("Invalid schema for source review notifications")
    return f'"{name}"'


def upgrade() -> None:
    schema = schema_name()
    op.execute("SET LOCAL lock_timeout='5s'")
    op.execute(f"""
        CREATE FUNCTION {schema}.notify_source_review_status() RETURNS trigger
        LANGUAGE plpgsql SET search_path = pg_catalog AS $$
        BEGIN
            IF TG_TABLE_NAME = 'document_editorial_events' THEN
                PERFORM pg_notify('kamilya_source_review_status', NEW.tenant_id::text || ':' || NEW.document_id::text);
            ELSE
                PERFORM pg_notify('kamilya_source_review_status', OLD.tenant_id::text || ':' || OLD.id::text);
            END IF;
            RETURN NULL;
        END;
        $$
    """)
    op.execute(f"""
        CREATE TRIGGER kamilya_source_review_event
        AFTER INSERT ON {schema}.document_editorial_events
        FOR EACH ROW EXECUTE FUNCTION {schema}.notify_source_review_status()
    """)
    op.execute(f"""
        CREATE TRIGGER kamilya_source_review_document
        AFTER UPDATE OF content_sha256, version, lifecycle_status OR DELETE ON {schema}.documents
        FOR EACH ROW EXECUTE FUNCTION {schema}.notify_source_review_status()
    """)


def downgrade() -> None:
    schema = schema_name()
    op.execute(f"DROP TRIGGER kamilya_source_review_document ON {schema}.documents")
    op.execute(f"DROP TRIGGER kamilya_source_review_event ON {schema}.document_editorial_events")
    op.execute(f"DROP FUNCTION {schema}.notify_source_review_status()")
