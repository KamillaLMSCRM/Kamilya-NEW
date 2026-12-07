"""Reviewer decisions map to explicit terminal states, never to a silent default."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI, HTTPException

from app.modules.media import service
from app.modules.media.router import put_quiz_policy, router
from app.modules.media.schemas import PolicyIn


def test_confirmed_and_rejected_finish_the_recording() -> None:
    assert service.review_target_state("confirmed") == "completed"
    assert service.review_target_state("rejected") == "completed"


def test_technical_failure_opens_a_retake() -> None:
    assert service.review_target_state("technical_failure") == "technical_failure"


def test_unknown_decision_is_rejected_early() -> None:
    with pytest.raises(service.MediaError) as error:
        service.review_target_state("approved")

    assert error.value.code == "proctoring_review_decision_unknown"
    assert error.value.status_code == 400


def test_review_queue_is_registered_next_to_the_policy_routes() -> None:
    app = FastAPI()
    app.include_router(router)
    paths = app.openapi()["paths"]
    assert "get" in paths["/media/review/queue"]
    assert {"get", "put"} <= paths["/media/quizzes/{quiz_id}/policy"].keys()


@pytest.mark.asyncio
async def test_policy_append_sets_the_author_and_keeps_the_previous_version() -> None:
    db = AsyncMock()
    db.add = MagicMock()
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role="methodologist")
    quiz_id = uuid4()
    db.scalar.return_value = quiz_id
    latest = SimpleNamespace(version=3, mode="camera")
    db.execute.return_value.scalar_one_or_none = MagicMock(return_value=latest)

    result = await put_quiz_policy(
        quiz_id, PolicyIn(mode="dual", retention_days=1, notification_version="v1"), db, user
    )

    saved = db.add.call_args.args[0]
    assert saved.created_by == user.id
    assert saved.tenant_id == user.tenant_id
    assert saved.quiz_id == quiz_id
    assert saved.version == result.version == 4
    assert saved.required_camera_roles == ["front", "side"]
    assert latest.version == 3 and latest.mode == "camera"


@pytest.mark.asyncio
@pytest.mark.parametrize(("role", "status"), [("student", 403), ("methodologist", 404)])
async def test_policy_cannot_be_saved_without_an_owned_quiz(role, status) -> None:
    db = AsyncMock()
    db.add = MagicMock()
    db.scalar.return_value = None
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role=role)

    with pytest.raises(HTTPException) as failure:
        await put_quiz_policy(
            uuid4(), PolicyIn(mode="camera", retention_days=1, notification_version="v1"), db, user
        )
    assert failure.value.status_code == status
    db.add.assert_not_called()
