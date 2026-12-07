"""Allow the existing technical_failure state to fit in a recording session."""

import re

import sqlalchemy as sa
from alembic import op

revision = "0202"
down_revision = "0201"
branch_labels = None
depends_on = None


def _schema() -> str:
    schema = op.get_context().version_table_schema or "public"
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", schema):
        raise ValueError("Invalid migration schema")
    return schema


def upgrade() -> None:
    op.alter_column("proctoring_sessions", "state", existing_type=sa.String(16), type_=sa.String(20), schema=_schema())


def downgrade() -> None:
    op.alter_column("proctoring_sessions", "state", existing_type=sa.String(20), type_=sa.String(16), schema=_schema())
