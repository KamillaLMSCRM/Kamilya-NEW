"""Persist the last successfully applied sequence for ordered staff feeds."""

import sqlalchemy as sa

from alembic import op

revision = "0199"
down_revision = "0198"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("staff_sync_identities", sa.Column("last_source_sequence", sa.BigInteger(), nullable=True))
    op.create_check_constraint(
        "ck_staff_sync_source_sequence", "staff_sync_identities", "last_source_sequence > 0",
    )


def downgrade() -> None:
    op.drop_constraint("ck_staff_sync_source_sequence", "staff_sync_identities", type_="check")
    op.drop_column("staff_sync_identities", "last_source_sequence")
