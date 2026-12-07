from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.errors import register_error_handlers
from app.models.users import User
from app.modules.staff_sync import router as staff_sync_router
from app.modules.staff_sync.auth import StaffSyncContext, hash_staff_sync_token
from app.modules.staff_sync.schemas import StaffSyncEventRequest
from app.modules.staff_sync.service import (
    StaffSyncConflictError,
    _apply_employee_fields,
    canonical_event_sha256,
    integrity_conflict_code,
    process_event,
    require_next_sequence,
)


def _upsert_payload() -> dict:
    return {
        "event_id": "evt-001",
        "source": "tenant-hr",
        "action": "upsert",
        "external_employee_id": "employee-42",
        "effective_at": datetime(2026, 8, 26, 10, 0, tzinfo=UTC),
        "employee": {
            "personnel_number": "0042",
            "first_name": "Synthetic",
            "last_name": "Employee",
            "email": "synthetic@example.kz",
            "position_external_key": "position-operator",
        },
    }


def test_staff_sync_event_hash_is_deterministic_and_sensitive_to_change():
    first = StaffSyncEventRequest.model_validate(_upsert_payload())
    second = StaffSyncEventRequest.model_validate(dict(reversed(list(_upsert_payload().items()))))
    assert canonical_event_sha256(first) == canonical_event_sha256(second)

    changed = _upsert_payload()
    changed["employee"] = {**changed["employee"], "last_name": "Changed"}
    assert canonical_event_sha256(first) != canonical_event_sha256(
        StaffSyncEventRequest.model_validate(changed)
    )


@pytest.mark.parametrize("optional_fields", [{}, {"email": None, "phone": " ", "hire_date": None}])
def test_partial_hr_upsert_preserves_contact_and_hire_date(optional_fields):
    current = User(
        personnel_number="0042", first_name="Old", last_name="Employee",
        email="original@example.kz", phone="+77000000042", hire_date=date(2025, 1, 20),
        email_verified_at=datetime(2025, 1, 20, tzinfo=UTC),
    )
    payload = _upsert_payload()
    payload["employee"].pop("email")
    payload["employee"].update(optional_fields)
    request = StaffSyncEventRequest.model_validate(payload)
    assert request.employee is not None

    assert _apply_employee_fields(current, request.employee) == ["first_name"]
    assert current.email == "original@example.kz"
    assert current.phone == "+77000000042"
    assert current.hire_date == date(2025, 1, 20)
    assert current.email_verified_at is not None


def test_upsert_requires_employee_payload():
    payload = _upsert_payload()
    payload["employee"] = None
    with pytest.raises(ValidationError):
        StaffSyncEventRequest.model_validate(payload)


def test_legacy_receipt_hash_is_preserved_and_ordered_events_bind_sequence():
    payload = StaffSyncEventRequest.model_validate(_upsert_payload())
    previous_fields = payload.model_dump(mode="json", exclude={"source_sequence"})
    previous_bytes = json.dumps(
        previous_fields, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    assert canonical_event_sha256(payload) == hashlib.sha256(previous_bytes).hexdigest()
    assert canonical_event_sha256(payload) != canonical_event_sha256(
        StaffSyncEventRequest.model_validate({**_upsert_payload(), "source_sequence": 1})
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, "source_sequence_required"),
        (1, "source_sequence_stale"),
        (3, "source_sequence_gap"),
    ],
)
def test_sequence_conflicts_explain_expected_number(value, expected):
    with pytest.raises(HTTPException) as caught:
        require_next_sequence(value, 1)
    assert caught.value.status_code == 409
    assert caught.value.detail == {"code": expected, "expected_source_sequence": 2}


def test_ordered_event_error_preserves_machine_reason_in_http_response():
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/sequence")
    def reject_missing_predecessor():
        require_next_sequence(3, 1)

    with TestClient(app) as client:
        response = client.get("/sequence")

    assert response.status_code == 409
    assert response.json()["details"] == {
        "code": "source_sequence_gap",
        "expected_source_sequence": 2,
    }


def test_first_and_next_sequences_and_legacy_events_are_valid():
    require_next_sequence(1, None)
    require_next_sequence(2, 1)
    require_next_sequence(None, None)


def test_ordered_events_require_a_stable_timestamp():
    payload = {**_upsert_payload(), "source_sequence": 1}
    payload.pop("effective_at")
    with pytest.raises(ValidationError):
        StaffSyncEventRequest.model_validate(payload)


@pytest.mark.asyncio
async def test_gap_does_not_create_event_or_mutate_employee(monkeypatch):
    db = AsyncMock()
    db.scalar.side_effect = [None, 1]  # No receipt yet, employee watermark is 1.
    monkeypatch.setattr("app.modules.staff_sync.service.assert_tenant_access", AsyncMock())
    context = StaffSyncContext(uuid4(), uuid4(), "test", ("staff:sync",))
    request = StaffSyncEventRequest.model_validate({**_upsert_payload(), "source_sequence": 3})

    with pytest.raises(HTTPException) as caught:
        await process_event(db, context, request)

    assert caught.value.detail["code"] == "source_sequence_gap"
    assert db.execute.await_count == 2  # Event lock and employee lock.
    db.add.assert_not_called()
    db.flush.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("conflict", [False, True])
async def test_only_successful_ordered_events_advance_watermark(monkeypatch, conflict):
    db = AsyncMock()
    db.add = MagicMock()
    db.begin_nested = MagicMock()
    db.get.return_value = None
    context = StaffSyncContext(uuid4(), uuid4(), "test", ("staff:sync",))
    request = StaffSyncEventRequest.model_validate({**_upsert_payload(), "source_sequence": 2})
    identity_id, user_id = uuid4(), uuid4()
    db.scalar.side_effect = [None, 1, identity_id]
    if conflict:
        mutation = AsyncMock(side_effect=StaffSyncConflictError("employee_identity_conflict", "Blocked"))
    else:
        mutation = AsyncMock(return_value=(SimpleNamespace(id=user_id), "updated", ["first_name"]))
    monkeypatch.setattr("app.modules.staff_sync.service.assert_tenant_access", AsyncMock())
    monkeypatch.setattr("app.modules.staff_sync.service._upsert_employee", mutation)

    receipt = await process_event(db, context, request)

    assert receipt.status == ("conflict" if conflict else "updated")
    if conflict:
        assert db.scalar.await_count == 2
    else:
        update = db.scalar.await_args.args[0]
        assert "UPDATE staff_sync_identities" in str(update)
        assert set(update.compile().params.values()) == {context.tenant_id, request.source, request.external_employee_id, 2}
        assert receipt.employee_id == user_id


@pytest.mark.asyncio
async def test_replay_returns_receipt_without_rechecking_or_advancing_watermark(monkeypatch):
    context = StaffSyncContext(uuid4(), uuid4(), "test", ("staff:sync",))
    request = StaffSyncEventRequest.model_validate({**_upsert_payload(), "source_sequence": 1})
    db = AsyncMock()
    db.scalar.return_value = SimpleNamespace(
        payload_sha256=canonical_event_sha256(request), event_id=request.event_id,
        action="upsert", status="created", employee_id=uuid4(),
        external_employee_id=request.external_employee_id, outcome_json={"changed_fields": []},
    )
    monkeypatch.setattr("app.modules.staff_sync.service.assert_tenant_access", AsyncMock())

    receipt = await process_event(db, context, request)

    assert receipt.replayed and receipt.status == "created"
    db.scalar.assert_awaited_once()  # Existing receipt resolves before the sequence read.
    db.execute.assert_awaited_once()


def test_staff_sync_contract_rejects_unknown_fields():
    payload = _upsert_payload()
    payload["tenant_id"] = "00000000-0000-0000-0000-000000000000"
    with pytest.raises(ValidationError):
        StaffSyncEventRequest.model_validate(payload)


def test_staff_sync_token_hash_never_returns_plaintext():
    token = "synthetic-token-with-more-than-thirty-two-characters"
    digest = hash_staff_sync_token(token)
    assert len(digest) == 64
    assert token not in digest


@pytest.mark.asyncio
async def test_event_endpoint_rejects_mismatched_idempotency_key():
    payload = StaffSyncEventRequest.model_validate(_upsert_payload())

    with pytest.raises(HTTPException) as exc_info:
        await staff_sync_router.receive_staff_event(
            payload,
            None,  # type: ignore[arg-type]
            None,  # type: ignore[arg-type]
            "another-event",
        )

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["code"] == "idempotency_key_mismatch"


@pytest.mark.asyncio
async def test_event_endpoint_routes_matching_idempotency_key(monkeypatch):
    payload = StaffSyncEventRequest.model_validate(_upsert_payload())
    expected = object()

    async def fake_process_event(db, context, request):
        assert db == "db"
        assert context == "context"
        assert request is payload
        return expected

    monkeypatch.setattr(staff_sync_router, "process_event", fake_process_event)

    result = await staff_sync_router.receive_staff_event(
        payload,
        "db",  # type: ignore[arg-type]
        "context",  # type: ignore[arg-type]
        payload.event_id,
    )

    assert result is expected


def test_staff_sync_migration_keeps_credentials_private_and_forces_rls():
    migration = (
        Path(__file__).parents[1] / "alembic" / "versions" / "0132_staff_sync_api.py"
    ).read_text(encoding="utf-8")

    assert "FORCE ROW LEVEL SECURITY" in migration
    assert "for table in TABLES" in migration
    for table in ("staff_sync_credentials", "staff_sync_identities", "staff_sync_events"):
        assert table in migration
    assert "CREATE FUNCTION lookup_staff_sync_credential" in migration
    assert "SECURITY DEFINER" in migration
    assert "REVOKE ALL ON FUNCTION lookup_staff_sync_credential" in migration
    assert "GRANT EXECUTE ON FUNCTION lookup_staff_sync_credential" in migration
    assert "GRANT SELECT, INSERT, UPDATE ON {table} TO lms_app" in migration
    assert "pg_advisory_xact_lock" not in migration


def test_staff_sync_service_serializes_duplicate_event_processing():
    service = (
        Path(__file__).parents[1] / "app" / "modules" / "staff_sync" / "service.py"
    ).read_text(encoding="utf-8")

    assert "pg_advisory_xact_lock(hashtextextended(:lock_key, 0))" in service
    assert "staff-sync:{context.tenant_id}:{payload.source}:{payload.event_id}" in service


@pytest.mark.parametrize(
    ("constraint_name", "expected"),
    [
        ("uq_users_tenant_email_ci", "email_conflict"),
        ("uq_users_tenant_personnel", "personnel_number_conflict"),
        ("uq_staff_sync_external_identity", "external_identity_conflict"),
        ("unrelated_constraint", None),
    ],
)
def test_integrity_conflicts_are_mapped_only_for_known_identity_constraints(
    constraint_name,
    expected,
):
    driver_error = type("DriverError", (), {"constraint_name": constraint_name})()
    wrapped_error = type("WrappedError", (), {"__cause__": driver_error})()
    integrity_error = type("IntegrityLike", (), {"orig": wrapped_error})()

    assert integrity_conflict_code(integrity_error) == expected  # type: ignore[arg-type]
