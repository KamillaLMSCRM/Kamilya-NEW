"""Narrow contracts for the two confirmation-first methodologist templates."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from app.modules.learning_cycles.router import (
    apply_repeat_before_expiry_template,
    preview_repeat_before_expiry_template,
)
from app.modules.learning_cycles.schemas import RepeatBeforeExpiryTemplateRequest
from app.modules.positions.assignment_service import RuleChangePreview
from app.modules.training_rules.router import (
    PositionAssignmentTemplateRequest,
    apply_position_assignment_template,
    preview_position_assignment_template,
)


def _methodologist(tenant_id=None):
    return SimpleNamespace(id=uuid4(), tenant_id=tenant_id or uuid4(), role="methodologist")


@pytest.mark.asyncio
async def test_position_template_preview_is_read_only_and_reports_duplicate():
    tenant_id = uuid4()
    body = PositionAssignmentTemplateRequest(
        position_id=uuid4(), course_id=uuid4(), reason="Required role onboarding coverage."
    )
    db = AsyncMock()
    db.scalar = AsyncMock(side_effect=[MagicMock(), MagicMock(), MagicMock()])
    db.add = MagicMock()
    with patch(
        "app.modules.training_rules.router.preview_rule_change",
        AsyncMock(return_value=RuleChangePreview(affected_employees=3, enrollments_to_add=2)),
    ):
        response = await preview_position_assignment_template(body, db, _methodologist(tenant_id))

    assert response.applied is False
    assert response.duplicate is True
    assert response.affected_employees == 3
    db.add.assert_not_called()


@pytest.mark.asyncio
async def test_position_template_apply_uses_canonical_recompute_once():
    tenant_id = uuid4()
    body = PositionAssignmentTemplateRequest(
        position_id=uuid4(), course_id=uuid4(), reason="Required role onboarding coverage."
    )
    db = AsyncMock()
    db.scalar = AsyncMock(side_effect=[MagicMock(), MagicMock(), None])
    db.add = MagicMock()
    db.flush = AsyncMock()
    with (
        patch(
            "app.modules.training_rules.router.preview_rule_change",
            AsyncMock(return_value=RuleChangePreview(affected_employees=3, enrollments_to_add=2)),
        ),
        patch("app.modules.training_rules.router.recompute_position_holders", AsyncMock()) as recompute,
    ):
        response = await apply_position_assignment_template(body, db, _methodologist(tenant_id))

    assert response.applied is True
    assert response.duplicate is False
    assert db.add.call_count == 2  # PositionCourse plus immutable audit event.
    recompute.assert_awaited_once_with(db, body.position_id, tenant_id)


@pytest.mark.asyncio
async def test_repeat_template_preview_preserves_past_expiry_and_never_writes():
    tenant_id = uuid4()
    body = RepeatBeforeExpiryTemplateRequest(
        course_id=uuid4(), user_id=uuid4(), validity_days=30, lead_days=7,
        reason="Keep the required knowledge current before expiry.",
    )
    completed = datetime.now(UTC) - timedelta(days=45)
    expires = completed + timedelta(days=30)
    scheduled = expires - timedelta(days=7)
    db = AsyncMock()
    db.add = MagicMock()
    with patch(
        "app.modules.learning_cycles.router._repeat_before_expiry_preview",
        AsyncMock(return_value=(completed, expires, scheduled, None)),
    ):
        response = await preview_repeat_before_expiry_template(body, db, _methodologist(tenant_id))

    assert response.applied is False
    assert response.immediate_action is True
    assert response.due_at == expires
    assert response.scheduled_for == scheduled
    db.add.assert_not_called()


@pytest.mark.asyncio
async def test_repeat_template_apply_is_idempotent_and_does_not_activate_a_duplicate():
    tenant_id = uuid4()
    body = RepeatBeforeExpiryTemplateRequest(
        course_id=uuid4(), user_id=uuid4(), validity_days=365, lead_days=30,
        reason="Keep the required knowledge current before expiry.",
    )
    completed = datetime.now(UTC)
    expires = completed + timedelta(days=365)
    scheduled = expires - timedelta(days=30)
    existing = SimpleNamespace(id=uuid4(), status="inactive")
    db = AsyncMock()
    db.add = MagicMock()
    with patch(
        "app.modules.learning_cycles.router._repeat_before_expiry_preview",
        AsyncMock(return_value=(completed, expires, scheduled, existing)),
    ):
        response = await apply_repeat_before_expiry_template(body, db, _methodologist(tenant_id))

    assert response.applied is False
    assert response.duplicate is True
    assert existing.status == "inactive"
    db.add.assert_not_called()
