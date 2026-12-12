"""Add optional non-secret stage overrides to the existing RLS singleton."""
import re

from alembic import op

revision = "0221"
down_revision = "0220"
branch_labels = depends_on = None


def _table() -> str:
    schema = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", schema):
        raise ValueError("invalid_schema")
    return f'"{schema}".generation_model_routing'


def upgrade() -> None:
    op.execute(f"ALTER TABLE {_table()} ADD COLUMN stage_queues JSONB NOT NULL DEFAULT '{{}}'::jsonb "
               "CONSTRAINT ck_stage_queues_object CHECK (jsonb_typeof(stage_queues) = 'object')")


def downgrade() -> None:
    # Application rollback keeps the column and operator settings intact.
    op.execute(f"DO $$ BEGIN IF EXISTS (SELECT 1 FROM {_table()} WHERE stage_queues <> '{{}}'::jsonb) "
               "THEN RAISE EXCEPTION 'stage queues must be reset before downgrade'; END IF; END $$")
    op.execute(f"ALTER TABLE {_table()} DROP COLUMN stage_queues")
