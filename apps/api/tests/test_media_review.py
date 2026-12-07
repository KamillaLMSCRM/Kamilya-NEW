"""Reviewer decisions map to explicit terminal states, never to a silent default."""

from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI, HTTPException

from app.modules.media import service
from app.modules.media.authorization import load_review_session, require_review_scope
from app.modules.media.router import put_quiz_policy, review_session, router
from app.modules.media.schemas import PolicyIn, ReviewIn


def test_confirmed_and_rejected_finish_the_recording() -> None:
    assert service.review_target_state("confirmed") == "completed"
    assert service.review_target_state("rejected") == "completed"


def test_technical_failure_opens_a_retake() -> None:
    assert service.review_target_state("technical_failure") == "technical_failure"


@pytest.mark.asyncio
@pytest.mark.parametrize("decision", ["technical_failure", "rejected"])
async def test_review_requires_a_reason_if_the_attempt_is_not_confirmed(monkeypatch, decision) -> None:
    from app.modules.media import router as media_router

    session = SimpleNamespace(id=uuid4(), quiz_attempt_id=uuid4())
    monkeypatch.setattr(media_router, "load_review_session", AsyncMock(return_value=session))
    db = AsyncMock()
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role="methodologist")

    with pytest.raises(HTTPException) as failure:
        await review_session(session.id, ReviewIn(decision=decision, reason="   "), db, user)

    assert failure.value.status_code == 400
    assert failure.value.detail == "proctoring_review_reason_required"
    db.flush.assert_not_awaited()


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


@pytest.mark.asyncio
async def test_review_scope_only_activates_explicit_grants() -> None:
    db = AsyncMock()
    reviewer = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role="methodologist")
    assignment = uuid4()
    db.scalar.return_value = SimpleNamespace(
        proctoring_review_grants={str(reviewer.id): {"assignment_ids": [str(assignment)]}}
    )

    grant = await require_review_scope(db, reviewer)
    assert grant.assignment_ids == [assignment]
    _, context = db.execute.await_args.args
    assert context == {"assignments": str(assignment), "enrollments": "", "view_media": "false"}

    db.execute.reset_mock()
    with pytest.raises(HTTPException) as failure:
        await require_review_scope(db, reviewer, view_media=True)
    assert failure.value.detail == "proctoring_media_access_denied"
    db.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_review_session_query_hides_out_of_scope_record() -> None:
    db = AsyncMock()
    reviewer = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role="admin")
    enrollment = uuid4()
    db.scalar.side_effect = [
        SimpleNamespace(proctoring_review_grants={str(reviewer.id): {"enrollment_ids": [str(enrollment)]}}),
        None,
    ]
    with pytest.raises(HTTPException) as failure:
        await load_review_session(db, reviewer, uuid4())
    assert failure.value.status_code == 404
    query = db.scalar.await_args.args[0]
    assert [enrollment] in query.compile().params.values()
    assert reviewer.tenant_id in query.compile().params.values()


@pytest.mark.asyncio
async def test_repeat_review_returns_saved_decision_without_second_credit(monkeypatch) -> None:
    db = AsyncMock()
    db.add = MagicMock()
    reviewer = SimpleNamespace(id=uuid4(), tenant_id=uuid4(), role="methodologist")
    session = SimpleNamespace(id=uuid4(), quiz_attempt_id=uuid4(), state="completed")
    created_at = datetime.now(UTC)
    db.scalar.return_value = SimpleNamespace(
        reviewer_id=reviewer.id, decision="confirmed", reason="Reviewed", created_at=created_at
    )
    lock = AsyncMock(return_value=session)
    credit = AsyncMock()
    monkeypatch.setattr("app.modules.media.router.load_review_session", lock)
    monkeypatch.setattr("app.modules.media.router._apply_accreditation", credit)

    result = await review_session(session.id, ReviewIn(decision="confirmed", reason="Reviewed"), db, reviewer)
    assert result.created_at == created_at
    lock.assert_awaited_once_with(db, reviewer, session.id, lock=True)
    credit.assert_not_awaited()
    db.add.assert_not_called()


@pytest.mark.asyncio
async def test_recording_is_required_before_an_attempt_is_created(monkeypatch) -> None:
    from app.modules.quizzes.router import _recording_for_submission

    db = AsyncMock()
    db.execute.return_value.scalar_one_or_none = MagicMock(return_value=None)
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4())
    policy = AsyncMock(return_value=SimpleNamespace(mode="camera"))
    monkeypatch.setattr(service, "current_recording_policy", policy)
    with pytest.raises(HTTPException) as failure:
        await _recording_for_submission(db, user=user, quiz_id=uuid4())
    assert failure.value.detail == "proctoring_recording_required"
    policy.return_value = None
    assert await _recording_for_submission(db, user=user, quiz_id=uuid4()) is None


@pytest.mark.asyncio
async def test_browser_finalized_recording_is_bound_without_second_finalization(monkeypatch) -> None:
    from app.modules.media.tasks import assemble_track_task
    from app.modules.quizzes.router import _finalize_proctoring_for_submit

    db = AsyncMock()
    session = SimpleNamespace(
        id=uuid4(), tenant_id=uuid4(), enrollment_id=uuid4(), quiz_attempt_id=None, state="finalizing"
    )
    attempt = SimpleNamespace(id=uuid4(), enrollment_id=session.enrollment_id)
    stop = AsyncMock()
    monkeypatch.setattr(service, "finalize_session", stop)
    publish = MagicMock()
    monkeypatch.setattr(assemble_track_task, "apply_async", publish)

    await _finalize_proctoring_for_submit(db, session=session, attempt=attempt)

    assert session.quiz_attempt_id == attempt.id
    db.flush.assert_awaited_once()
    stop.assert_not_awaited()
    publish.assert_not_called()


@pytest.mark.asyncio
async def test_submit_publishes_recording_after_attempt_commit(monkeypatch) -> None:
    from app.modules.audit import service as audit_service
    from app.modules.media.tasks import assemble_track_task
    from app.modules.quizzes import router as quizzes
    from app.modules.quizzes.schemas import QuizSubmission

    db = AsyncMock()
    db.add = MagicMock()
    user = SimpleNamespace(id=uuid4(), tenant_id=uuid4())
    quiz_id, enrollment = uuid4(), uuid4()
    attempt = SimpleNamespace(id=uuid4(), quiz_id=quiz_id, user_id=user.id, enrollment_id=enrollment,
                              content_release_id=None, evidence_sha256=None, score_percent=100,
                              total_points=1, earned_points=1, passed=True, started_at=datetime.now(UTC))
    recording = SimpleNamespace(id=uuid4(), tenant_id=user.tenant_id, user_id=user.id, enrollment_id=enrollment,
                                quiz_attempt_id=None, state="finalizing", policy_id=uuid4())
    db.get.return_value = SimpleNamespace(mode="dual")
    monkeypatch.setattr(quizzes, "_require_quiz_access", AsyncMock())
    monkeypatch.setattr(quizzes, "_learner_variant", AsyncMock(return_value=None))
    monkeypatch.setattr(quizzes, "_recording_for_submission", AsyncMock(return_value=recording))
    monkeypatch.setattr(quizzes, "grade_quiz", AsyncMock(return_value={"attempt": attempt, "passed": True, "message": "Passed"}))
    monkeypatch.setattr(audit_service, "log_action", AsyncMock())

    def publish(*, args, countdown, retry_policy):
        db.commit.assert_awaited_once()
        assert recording.quiz_attempt_id == attempt.id
        assert args == (str(recording.id), str(user.tenant_id), str(user.id))
        assert countdown == service.UPLOAD_WINDOW_SECONDS

    enqueue = MagicMock(side_effect=publish)
    monkeypatch.setattr(assemble_track_task, "apply_async", enqueue)
    request = SimpleNamespace(client=None, headers={})
    response = await quizzes.submit_quiz(quiz_id, QuizSubmission(answers=[]), request, db, user)

    assert response.review_pending
    enqueue.assert_called_once()
