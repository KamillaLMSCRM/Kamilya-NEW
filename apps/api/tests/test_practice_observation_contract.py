from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.modules.practice_observations.router import _observer_account
from app.modules.practice_observations.schemas import ChecklistItem, ObservationCreate
from app.modules.practice_observations.service import checklist_suggestions


def test_checklist_requires_unique_stable_keys() -> None:
    with pytest.raises(ValidationError, match="checklist_keys_must_be_unique"):
        ObservationCreate(
            observer_id="00000000-0000-0000-0000-000000000001",
            title="Практика",
            checklist=[ChecklistItem(key="safe", label="Безопасно"), ChecklistItem(key="safe", label="Повтор")],
        )


def test_submission_service_is_tenant_scoped_locked_and_terminal() -> None:
    source = Path("app/modules/practice_observations/service.py").read_text(encoding="utf-8")
    assert "PracticeObservation.tenant_id == tenant_id" in source
    assert "PracticeObservation.observer_id == observer_id" in source
    assert ".with_for_update()" in source
    assert "practice_observation_already_submitted" in source
    assert "practice_observation_results_must_match_checklist" in source


def test_router_separates_methodologist_creation_and_observer_submission() -> None:
    source = Path("app/modules/practice_observations/router.py").read_text(encoding="utf-8")
    assert 'require_role("methodologist", "superadmin")' in source
    assert 'require_role("student")' in source
    assert '@router.get("/mine"' in source
    assert '@router.post("/{observation_id}/submit"' in source


def test_suggestions_keep_only_explicit_numbered_snapshot_steps_verbatim() -> None:
    snapshot = {"modules": [{"lessons": [{"content": "1. Наденьте каску\nSummary text", "content_blocks": [{"content": "2) Проверьте ремень"}]}]}]}
    assert checklist_suggestions(snapshot) == [
        {"key": "step-1", "label": "Наденьте каску"},
        {"key": "step-2", "label": "Проверьте ремень"},
    ]


def test_suggestions_never_fall_back_to_unstructured_text_or_translate() -> None:
    assert checklist_suggestions({"modules": [{"lessons": [{"content": "Наденьте каску", "content_blocks": []}]}]}) == []


@pytest.mark.asyncio
async def test_observer_requires_employee_account():
    account = SimpleNamespace(id=uuid4())
    assert await _observer_account(account) is account
    with pytest.raises(HTTPException) as error:
        await _observer_account(SimpleNamespace(id=uuid4(), assignment_access_enrollment_id=uuid4()))
    assert error.value.status_code == 403
