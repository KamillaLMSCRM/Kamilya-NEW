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
async def test_open_actions_return_only_the_exact_assignment(monkeypatch):
    tenant, enrollment, employee, action = (uuid4() for _ in range(4))
    scope = frozenset({employee})
    row = dict(id=action, action_type="manual_review", issue_type="overdue", owner_name="Test Owner",
               due_at=None, comment="Check the procedure")
    db = SimpleNamespace(execute=AsyncMock(return_value=SimpleNamespace(mappings=lambda: [row])))
    load = AsyncMock(return_value=SimpleNamespace(enrollment_id=enrollment))
    monkeypatch.setattr(service, "_get_enrollment_row", load)

    results = await service.list_open_enrollment_actions(
        db, tenant_id=tenant, enrollment_id=enrollment, responsible_user_ids=scope
    )

    assert [x.model_dump() for x in results] == [row]
    load.assert_awaited_once_with(db, tenant_id=tenant, enrollment_id=enrollment, history=True, responsible_user_ids=scope)
    stmt = db.execute.await_args.args[0].compile(dialect=postgresql.dialect())
    assert {tenant, enrollment, "enrollment", "open"} <= set(stmt.params.values())
    assert "learning_actions.enrollment_id =" in str(stmt) and "users.tenant_id =" in str(stmt)


@pytest.mark.asyncio
@pytest.mark.parametrize("can_see_assignment", [True, False])
async def test_close_from_card_refuses_out_of_scope_or_other_assignment(monkeypatch, can_see_assignment):
    tenant, enrollment, actor, action = (uuid4() for _ in range(4))
    load = AsyncMock(return_value=SimpleNamespace(enrollment_id=enrollment) if can_see_assignment else None)
    monkeypatch.setattr(service, "_get_enrollment_row", load)
    db = SimpleNamespace(scalar=AsyncMock(return_value=None), add=MagicMock(), flush=AsyncMock())

    with pytest.raises(service.LearningActionNotFoundError):
        await service.close_learning_action(
            db, tenant_id=tenant, actor_id=actor, action_id=action, resolution="manual", note="Confirmed",
            enrollment_id=enrollment, responsible_user_ids=frozenset({actor}),
        )

    if can_see_assignment:
        statement = db.scalar.await_args.args[0].compile(dialect=postgresql.dialect())
        assert {tenant, enrollment, action, "enrollment"} <= set(statement.params.values())
        assert "FOR UPDATE" in str(statement) and "learning_actions.enrollment_id =" in str(statement)
    else:
        db.scalar.assert_not_awaited()
    db.add.assert_not_called()
    db.flush.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("include_cancelled", [False, True])
async def test_completed_history_keeps_occurrence_scope_and_stable_cursor(monkeypatch, include_cancelled):
    tenant_id, enrollment_id, employee_id, cursor, first_id, extra_id = (uuid4() for _ in range(6))
    now = datetime.now(UTC)
    load_row = AsyncMock(return_value=SimpleNamespace(enrollment_id=enrollment_id))
    monkeypatch.setattr(service, "_get_enrollment_row", load_row)
    records = [SimpleNamespace(id=record_id, closed_at=now, action_type="manual_review",
                               resolution="cancelled" if include_cancelled else "manual",
                               resolution_note="Reviewed the missed procedure")
               for record_id in (first_id, extra_id)]
    db = SimpleNamespace(scalar=AsyncMock(return_value=SimpleNamespace(closed_at=now, id=cursor)),
                         scalars=AsyncMock(return_value=SimpleNamespace(all=lambda: records)))
    scope = frozenset({employee_id})

    result = await service.list_completed_enrollment_actions(
        db, tenant_id=tenant_id, enrollment_id=enrollment_id, responsible_user_ids=scope,
        cursor=cursor, limit=1, include_cancelled=include_cancelled,
    )

    load_row.assert_awaited_once_with(db, tenant_id=tenant_id, enrollment_id=enrollment_id, history=True, responsible_user_ids=scope)
    assert [item.id for item in result.items] == [first_id]
    assert result.items[0].resolution == ("cancelled" if include_cancelled else "manual")
    assert result.items[0].resolution_note == "Reviewed the missed procedure"
    assert result.next_cursor == first_id
    for call in (db.scalar.await_args, db.scalars.await_args):
        statement = call.args[0].compile(dialect=postgresql.dialect(), compile_kwargs={"render_postcompile": True})
        params = set(statement.params.values())
        assert {tenant_id, enrollment_id, "completed", "enrollment"} <= params
        assert ("cancelled" in params) is include_cancelled
        assert "open" not in params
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
async def test_employee_action_center_scopes_rows_and_all_counters(monkeypatch):
    tenant, employee, enrollment, course = (uuid4() for _ in range(4))
    page = AsyncMock(return_value=SimpleNamespace(items=[], total=0))
    summary = AsyncMock(return_value={"total": 0, "assigned": 0, "in_progress": 0, "completed": 0})
    question_stats = AsyncMock()
    monkeypatch.setattr(service, "get_training_log_page", page)
    monkeypatch.setattr(service, "get_training_log_summary", summary)
    monkeypatch.setattr(service, "get_course_insights", question_stats)
    db = SimpleNamespace(
        scalar=AsyncMock(side_effect=[employee, 0, 0, 0]),
        scalars=AsyncMock(return_value=SimpleNamespace(all=lambda: [])),
    )
    scope = frozenset({employee})

    await service.list_learning_actions(
        db, tenant_id=tenant, course_id=course, status="open",
        user_id=employee, enrollment_id=enrollment, responsible_user_ids=scope,
    )

    assert page.await_args.args[2].user_id == employee
    assert summary.await_args.args[2].enrollment_id == enrollment
    question_stats.assert_not_awaited()
    for call in [db.scalars.await_args, *db.scalar.await_args_list[1:]]:
        query = call.args[0].compile(dialect=postgresql.dialect(), compile_kwargs={"render_postcompile": True})
        assert {tenant, employee, course, enrollment, "enrollment"} <= set(query.params.values())
        assert "enrollments.tenant_id =" in str(query)

    db.scalar.reset_mock()
    with pytest.raises(service.LearningActionNotFoundError):
        await service.list_learning_actions(
            db, tenant_id=tenant, course_id=None, status="open",
            user_id=uuid4(), responsible_user_ids=scope,
        )
    db.scalar.assert_not_awaited()


@pytest.mark.asyncio
async def test_plan_preview_uses_exact_assignment_scope_and_server_issue(monkeypatch):
    tenant, enrollment, employee = uuid4(), uuid4(), uuid4()
    scope = frozenset({employee})
    row = SimpleNamespace(
        computed_status="in_progress", deadline_status="overdue", failed_required_quiz=True, progress_percent=40
    )
    lookup = AsyncMock(return_value=row)
    monkeypatch.setattr(service, "_get_enrollment_row", lookup)
    db = SimpleNamespace(scalars=AsyncMock(return_value=["manual_review"]))

    result = await service.get_enrollment_learning_plan(
        db, tenant_id=tenant, enrollment_id=enrollment, responsible_user_ids=scope
    )

    assert result.model_dump() == {"issue_type": "overdue", "active_action_types": ["manual_review"]}
    lookup.assert_awaited_once_with(db, tenant_id=tenant, enrollment_id=enrollment, history=True, responsible_user_ids=scope)
    stmt = db.scalars.await_args.args[0].compile(dialect=postgresql.dialect())
    assert {tenant, enrollment, "enrollment", "open", "overdue"} <= set(stmt.params.values())

    row.computed_status = "completed"
    db.scalars.reset_mock()
    result = await service.get_enrollment_learning_plan(
        db, tenant_id=tenant, enrollment_id=enrollment, responsible_user_ids=scope
    )
    assert result.model_dump() == {"issue_type": None, "active_action_types": []}
    db.scalars.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("found", [False, True])
async def test_plan_cannot_be_created_for_foreign_or_stale_assignment(monkeypatch, found):
    tenant_id, actor_id, enrollment_id, employee_id = (uuid4() for _ in range(4))
    scope = frozenset({employee_id})
    db = SimpleNamespace(scalar=AsyncMock(return_value=actor_id), add=MagicMock(), flush=AsyncMock())
    lookup = AsyncMock(return_value=SimpleNamespace(computed_status="completed") if found else None)
    monkeypatch.setattr(service, "_get_enrollment_row", lookup)
    capture = AsyncMock()
    monkeypatch.setattr(service, "_capture_enrollment_snapshot", capture)
    body = LearningActionCreate(
        target_type="enrollment", enrollment_id=enrollment_id, issue_type="overdue", action_type="reminder"
    )
    error = service.LearningActionConflictError if found else service.LearningActionNotFoundError
    with pytest.raises(error) as failure:
        await service.create_learning_action(
            db, tenant_id=tenant_id, actor_id=actor_id, body=body, responsible_user_ids=scope
        )
    if found:
        assert failure.value.code == "learning_action_issue_changed"
    lookup.assert_awaited_once_with(
        db, tenant_id=tenant_id, enrollment_id=enrollment_id, history=False, responsible_user_ids=scope
    )
    capture.assert_not_awaited()
    db.add.assert_not_called()
    db.flush.assert_not_awaited()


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

    with pytest.raises(service.LearningActionConflictError, match="available outcome snapshot") as failure:
        await service.close_learning_action(
            db,
            tenant_id=tenant_id,
            actor_id=actor_id,
            action_id=action_id,
            resolution="observed",
            note=None,
        )

    assert failure.value.code == "learning_action_outcome_unavailable"
    assert action.status == "open"
    db.add.assert_not_called()
