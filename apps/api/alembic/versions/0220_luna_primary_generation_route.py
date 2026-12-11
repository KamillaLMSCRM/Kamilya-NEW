"""Allow Luna to precede DeepSeek in the persisted managed route.

Revision ID: 0220
Revises: 0198
"""

import re
from itertools import combinations

from alembic import op

revision = "0220"
down_revision = "0198"
branch_labels = None
depends_on = None

_CONSTRAINT = "ck_generation_model_routing_array"
_ALLOWED = '["deepseek","qwen38_flash_next","glm53_flash","chatgpt_reserve"]'
_DEEPSEEK_FIRST = "ordered_model_ids ->> 0 = 'deepseek'"
_LUNA_FIRST = (
    "ordered_model_ids ->> 0 = 'chatgpt_reserve' "
    "AND ordered_model_ids ->> 1 = 'deepseek'"
)


def _replace_constraint(primary_condition: str) -> None:
    schema = op.get_context().opts.get("version_table_schema") or "public"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", schema):
        raise ValueError("Unsafe generation-model-routing schema")
    table = f'"{schema}".generation_model_routing'
    uniqueness = " AND ".join(
        f"(jsonb_array_length(ordered_model_ids) <= {right} "
        f"OR ordered_model_ids ->> {left} <> ordered_model_ids ->> {right})"
        for left, right in combinations(range(4), 2)
    )
    op.execute(
        f"ALTER TABLE {table} DROP CONSTRAINT {_CONSTRAINT}, "
        f"ADD CONSTRAINT {_CONSTRAINT} CHECK ("
        "jsonb_typeof(ordered_model_ids) = 'array' "
        "AND jsonb_array_length(ordered_model_ids) BETWEEN 1 AND 4 "
        f"AND (({primary_condition}) IS TRUE) "
        f"AND ordered_model_ids <@ '{_ALLOWED}'::jsonb AND {uniqueness})"
    )


def upgrade() -> None:
    _replace_constraint(f"{_DEEPSEEK_FIRST} OR ({_LUNA_FIRST})")


def downgrade() -> None:
    # Restore the previous route in the admin API before downgrading.
    _replace_constraint(_DEEPSEEK_FIRST)
