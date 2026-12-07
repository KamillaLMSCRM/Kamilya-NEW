"""Structural contract for the proctoring migrations.

Runs without a database: reads the migration sources and asserts the
invariants that are easy to lose in a later edit — every proctoring table is
tenant-scoped, has RLS+FORCE RLS, exposes a bounded policy set, and the
revision chain stays linear.
"""

import re
from pathlib import Path

from app.modules.proctoring.models import ProctoringSession
from app.modules.proctoring.states import SessionState

MIGRATIONS = Path(__file__).parents[1] / "alembic" / "versions"

CORE = MIGRATIONS / "0200_proctoring_core.py"
REVIEW = MIGRATIONS / "0201_proctoring_review_and_quota.py"


def test_session_state_column_fits_every_state() -> None:
    state_type = ProctoringSession.__table__.c.state.type
    assert max(len(state.value) for state in SessionState) <= state_type.length

PROCTORING_TABLES = {
    "proctoring_policies",
    "proctoring_preparations",
    "proctoring_sessions",
    "proctoring_camera_bindings",
    "proctoring_media_segments",
    "proctoring_events",
    "proctoring_answer_drafts",
    "proctoring_attempt_outcomes",
    "proctoring_reviews",
    "proctoring_review_views",
    "proctoring_quota_ledger",
    "proctoring_retention_jobs",
}


def _source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _created_tables(source: str) -> set[str]:
    return set(re.findall(r'op\.create_table\(\s*"([a-z_]+)"', source))


def _secured_tables(source: str) -> set[str]:
    return set(re.findall(r'apply_rls\(\s*schema,\s*"([a-z_]+)"', source))


def test_revision_chain_is_linear_and_continues_after_staff_sync():
    core = _source(CORE)
    review = _source(REVIEW)
    staff_sync = (MIGRATIONS / "0199_staff_sync_source_sequence.py").read_text(encoding="utf-8")
    assert 'revision = "0199"' in staff_sync
    assert 'down_revision = "0198"' in staff_sync
    assert 'revision = "0200"' in core
    assert 'down_revision = "0199"' in core
    assert 'revision = "0201"' in review
    assert 'down_revision = "0200"' in review


def test_every_proctoring_table_is_created_and_registered():
    created = _created_tables(_source(CORE)) | _created_tables(_source(REVIEW))
    assert created == PROCTORING_TABLES


def test_every_proctoring_table_gets_rls():
    for path in (CORE, REVIEW):
        source = _source(path)
        created = _created_tables(source)
        secured = _secured_tables(source)
        assert created == secured, f"{path.name}: tables without apply_rls()"


def test_every_proctoring_table_is_tenant_scoped():
    for path in (CORE, REVIEW):
        blocks = _source(path).split("op.create_table(")[1:]
        assert blocks
        for block in blocks:
            name = re.match(r'\s*"([a-z_]+)"', block).group(1)
            assert '"tenant_id"' in block, f"{name} has no tenant_id column"
            assert "ondelete=\"CASCADE\"" in block, f"{name} tenant FK must cascade"


def test_rls_is_forced_and_granted_only_to_runtime_role():
    for path in (CORE, REVIEW):
        source = _source(path)
        assert "ENABLE ROW LEVEL SECURITY" in source
        assert "FORCE ROW LEVEL SECURITY" in source
        assert "REVOKE ALL ON {target} FROM PUBLIC,lms_app" in source
        assert "GRANT {grants} ON {target} TO lms_app" in source
        assert "REVOKE ALL ON {target} FROM {role}" in source


def test_policies_are_bounded_to_read_insert_update_and_purge():
    for path in (CORE, REVIEW):
        source = _source(path)
        assert "_read ON {target} FOR SELECT" in source
        assert "_insert ON {target} FOR INSERT" in source
        assert "_purge ON {target} FOR DELETE" in source
        # Purge stays a superadmin action; ordinary tenants never delete rows.
        assert "USING ({TENANT} AND {superadmin})" in source


def test_reviewer_access_requires_the_request_flag():
    source = _source(CORE)
    assert "app.proctoring_reviewer" in source
    assert "reviewer_read=True" in source
    # Rows without their own user_id are owned through the session, and drafts
    # are never readable by a reviewer: only the participant and the session.
    assert 'apply_rls(schema, "proctoring_answer_drafts", scope="session", mutable=True)' in source
    assert 'scope="session"' in source


def test_confirmed_segments_are_immutable_in_the_database():
    source = _source(CORE)
    assert "proctoring_segment_immutable" in source
    assert "BEFORE UPDATE ON" in source
    assert "RAISE EXCEPTION 'proctoring_segment_immutable'" in source
    assert "NEW.sha256 IS DISTINCT FROM OLD.sha256" in source
    assert "NEW.byte_size IS DISTINCT FROM OLD.byte_size" in source
    assert "DROP FUNCTION IF EXISTS" in source


def test_single_unfinished_attempt_is_enforced_by_partial_indexes():
    source = _source(CORE)
    assert "uq_proctoring_session_active_assignment" in source
    assert "uq_proctoring_session_active_enrollment" in source
    assert "state IN ('active', 'finalizing')" in source


def test_one_active_binding_per_role_and_quota_debit_per_session():
    assert "uq_proctoring_binding_active" in _source(CORE)
    review = _source(REVIEW)
    assert "uq_proctoring_quota_session" in review
    assert "postgresql_where=sa.text(\"session_id IS NOT NULL\")" in review


def test_cross_tenant_retention_scan_is_a_definer_function():
    source = _source(REVIEW)
    assert "proctoring_due_retention" in source
    assert "SECURITY DEFINER" in source
    assert "GRANT EXECUTE ON FUNCTION" in source
    assert "DROP FUNCTION IF EXISTS" in source


def test_tenant_switches_default_to_proctoring_off():
    review = _source(REVIEW)
    for column in (
        "proctoring_camera_enabled",
        "proctoring_dual_camera_enabled",
        "proctoring_retention_days",
        "proctoring_session_quota",
    ):
        assert column in review
    assert 'server_default=sa.text("false")' in review
    assert 'server_default=sa.text("30")' in review
