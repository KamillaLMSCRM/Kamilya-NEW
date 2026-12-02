from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.dialects import postgresql

from app.modules.learning_actions import service
from app.modules.learning_actions.models import LearningAction, LearningActionEvent
from app.modules.learning_actions.schemas import LearningActionCreate


@pytest.mark.asyncio
async def test_completed_history_keeps_occurrence_scope_and_stable_cursor(monkeypatch):
    tenant_id, enrollment_id, employee_id, cursor, first_id, extra_id = (uuid4() for _ in range(6))
    now = datetime.now(UTC)
    load_row = AsyncMock(return_value=SimpleNamespace(enrollment_id=enrollment_id))
    monkeypatch.setattr(service, "_get_enrollment_row", load_row)
    records = [SimpleNamespace(id=record_id, closed_at=now, action_type="manual_review",
                               resolution="manual", resolution_note="Reviewed the missed procedure")
               for record_id in (first_id, extra_id)]
    db = SimpleNamespace(scalar=AsyncMock(return_value=SimpleNamespace(closed_at=now, id=cursor)),
                         scalars=AsyncMock(return_value=SimpleNamespace(all=lambda: records)))
    scope = frozenset({employee_id})

    result = await service.list_completed_enrollment_actions(
        db, tenant_id=tenant_id, enrollment_id=enrollment_id, responsible_user_ids=scope, cursor=cursor, limit=1
    )

    load_row.assert_awaited_once_with(db, tenant_id=tenant_id, enrollment_id=enrollment_id, history=True, responsible_user_ids=scope)
    assert [item.id for item in result.items] == [first_id]
    assert result.items[0].resolution_note == "Reviewed the missed procedure"
    assert result.next_cursor == first_id
    for call in (db.scalar.await_args, db.scalars.await_args):
        statement = call.args[0].compile(dialect=postgresql.dialect())
        assert {tenant_id, enrollment_id, "completed", "enrollment"} <= set(statement.params.values())
    sql = str(db.scalars.await_args.args[0].compile(dialect=postgresql.dialect()))
    assert "(learning_actions.closed_at, learning_actions.id) <" in sql
    assert "ORDER BY learning_actions.closed_at DESC, learning_actions.id DESC" in sql


@pytest.mark.asyncio
async def test_completed_history_denies_an_enrollment_outside_reporting_scope(monkeypatch):
    tenant_id, enrollment_id = uuid4(), uuid4()
    load_row = AsyncMock(return_value=None)
    monkeypatch.setattr(service, "_get_enrollment_row", load_row)
    db = SimpleNamespace(scalar=AsyncMock(), scalars=AsyncMock())

    with pytest.raises(service.LearningActionNotFoundError, match="Enrollment occurrence not found"):
        await service.list_completed_enrollment_actions(
            db, tenant_id=tenant_id, enrollment_id=enrollment_id, responsible_user_ids=frozenset(), cursor=None, limit=20
        )

    db.scalar.assert_not_awaited()
    db.scalars.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_persists_intent_and_baseline_without_delivery_side_effects(monkeypatch):
    tenant_id, actor_id, course_id, enrollment_id = (uuid4() for _ in range(4))
    owner_id = actor_id
    row = SimpleNamespace(
        enrollment_id=enrollment_id,
        course_id=course_id,
        computed_status="assigned",
        deadline_status="active",
        progress_percent=0,
        quiz_attempts_count=0,
        best_score=None,
        failed_required_quiz=False,
        completed_at=None,
    )
    monkeypatch.setattr(
        service,
        "_capture_enrollment_snapshot",
        AsyncMock(return_value=(course_id, {"training": {"progress_percent": 0}, "assessment": {"attempt_count": 0}})),
    )
    monkeypatch.setattr(service, "_get_enrollment_row", AsyncMock(return_value=row))
    db = SimpleNamespace(scalar=AsyncMock(side_effect=[owner_id, None]), add=MagicMock(), flush=AsyncMock())
    body = LearningActionCreate(
        target_type="enrollment",
        enrollment_id=enrollment_id,
        issue_type="not_started",
        action_type="reminder",
    )

    result = await service.create_learning_action(db, tenant_id=tenant_id, actor_id=actor_id, body=body)

    assert result.target_key == service.enrollment_target_key(enrollment_id)
    assert result.status == "open"
    assert result.baseline_snapshot["assessment"]["attempt_count"] == 0
    persisted = [call.args[0] for call in db.add.call_args_list]
    assert len(persisted) == 2
    assert isinstance(persisted[0], LearningAction)
    assert isinstance(persisted[1], LearningActionEvent)
    assert persisted[1].event_type == "created"
    assert persisted[1].payload["baseline_snapshot"] == result.baseline_snapshot


@pytest.mark.asyncio
async def test_close_captures_outcome_and_keeps_a_durable_close_event(monkeypatch):
    tenant_id, actor_id, action_id, course_id, enrollment_id = (uuid4() for _ in range(5))
    now = datetime.now(UTC)
    action = LearningAction(
        id=action_id,
        tenant_id=tenant_id,
        target_type="enrollment",
        target_key=service.enrollment_target_key(enrollment_id),
        enrollment_id=enrollment_id,
        course_id=course_id,
        issue_type="not_started",
        action_type="manual_review",
        owner_id=actor_id,
        created_by=actor_id,
        baseline_snapshot={"training": {"progress_percent": 0}},
        status="open",
        created_at=now,
        updated_at=now,
    )
    outcome = {"available": True, "training": {"progress_percent": 100}}
    monkeypatch.setattr(service, "_capture_outcome", AsyncMock(return_value=outcome))
    db = SimpleNamespace(scalar=AsyncMock(return_value=action), add=MagicMock(), flush=AsyncMock())

    result = await service.close_learning_action(
        db,
        tenant_id=tenant_id,
        actor_id=actor_id,
        action_id=action_id,
        resolution="observed",
        note=None,
    )

    assert result.status == "completed"
    assert result.resolution == "observed"
    assert result.outcome_snapshot == outcome
    event = db.add.call_args.args[0]
    assert isinstance(event, LearningActionEvent)
    assert event.event_type == "closed"
    assert event.payload["outcome_snapshot"] == outcome


@pytest.mark.asyncio
async def test_observed_close_fails_closed_when_server_cannot_capture_outcome(monkeypatch):
    tenant_id, actor_id, action_id, course_id, enrollment_id = (uuid4() for _ in range(5))
    now = datetime.now(UTC)
    action = LearningAction(
        id=action_id,
        tenant_id=tenant_id,
        target_type="enrollment",
        target_key=service.enrollment_target_key(enrollment_id),
        enrollment_id=enrollment_id,
        course_id=course_id,
        issue_type="not_started",
        action_type="manual_review",
        owner_id=actor_id,
        created_by=actor_id,
        baseline_snapshot={},
        status="open",
        created_at=now,
        updated_at=now,
    )
    monkeypatch.setattr(service, "_capture_outcome", AsyncMock(return_value={"available": False}))
    db = SimpleNamespace(scalar=AsyncMock(return_value=action), add=MagicMock(), flush=AsyncMock())

    with pytest.raises(service.LearningActionConflictError, match="available outcome snapshot"):
        await service.close_learning_action(
            db,
            tenant_id=tenant_id,
            actor_id=actor_id,
            action_id=action_id,
            resolution="observed",
            note=None,
        )

    assert action.status == "open"
    db.add.assert_not_called()
