from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
from uuid import uuid4

import pytest

from app.modules.ai import job_service


def _job(course_id=None):
    return SimpleNamespace(id="job-1", course_id=course_id, status="pending", params={})


def _router_job(course_id):
    now = datetime.now(UTC)
    return SimpleNamespace(
        id="job-1",
        course_id=course_id,
        status="pending",
        progress=0,
        stage="queued",
        message="Job queued",
        errors=None,
        created_at=now,
        updated_at=now,
        started_at=None,
    )


def test_celery_dispatcher_maps_task_and_preserves_job_id():
    task = SimpleNamespace(apply_async=Mock())
    with patch("app.modules.ai.tasks.regenerate_module_task", task):
        job_service.CeleryAIJobDispatcher().dispatch(
            "regenerate_module",
            task_id="job-1",
            kwargs={"module_id": "module-1"},
        )

    task.apply_async.assert_called_once_with(
        task_id="job-1",
        kwargs={"module_id": "module-1"},
        retry=False,
    )


def test_celery_dispatcher_preserves_unknown_enqueue_outcome():
    task = SimpleNamespace(apply_async=Mock(side_effect=RuntimeError("broker down")))
    with (
        patch("app.modules.ai.tasks.generate_course_task", task),
        pytest.raises(job_service.AIJobDispatchOutcomeUnknownError) as error,
    ):
        job_service.CeleryAIJobDispatcher().dispatch(
            "generate_course",
            task_id="job-1",
            kwargs={},
        )

    assert str(error.value) == "ai_job_dispatch_outcome_unknown"
    assert "broker down" not in str(error.value)
    task.apply_async.assert_called_once_with(task_id="job-1", kwargs={}, retry=False)


@pytest.mark.asyncio
async def test_submission_commits_then_dispatches_maintenance_without_generation_charges():
    db = AsyncMock()
    dispatcher = job_service.InMemoryAIJobDispatcher()
    tenant_id, user_id, course_id = uuid4(), uuid4(), uuid4()

    with (
        patch.object(job_service, "create_admitted_ai_job", AsyncMock(return_value=_job(course_id))) as admit,
        patch.object(job_service, "build_ai_job_queue_metadata", AsyncMock(return_value={"queue_position": 1})),
    ):
        job, metadata = await job_service.submit_ai_job(
            db,
            tenant_id=tenant_id,
            user_id=user_id,
            course_id=course_id,
            params={"action": "regenerate_module"},
            task_name="regenerate_module",
            task_kwargs=lambda admitted: {"job_id": admitted.id, "module_id": "module-1"},
            active_limit=2,
            worker_concurrency=2,
            historical_estimate_seconds=510,
            dispatcher=dispatcher,
        )

    assert job.id == "job-1"
    assert metadata == {"queue_position": 1}
    admit.assert_awaited_once()
    db.commit.assert_awaited_once()
    assert dispatcher.submissions == [
        ("regenerate_module", "job-1", {"job_id": "job-1", "module_id": "module-1"})
    ]


@pytest.mark.asyncio
async def test_generation_enqueue_failure_marks_job_failed_and_compensates_charges():
    db = AsyncMock()
    tenant_id = uuid4()

    class FailingDispatcher:
        def dispatch(self, *args, **kwargs):
            raise job_service.AIJobSubmissionUnavailableError("AI job could not be queued")

    with (
        patch.object(job_service, "create_admitted_ai_job", AsyncMock(return_value=_job())),
        patch.object(job_service, "build_ai_job_queue_metadata", AsyncMock(return_value={})),
        patch.object(job_service, "update_ai_job", AsyncMock()) as update_job,
        patch("app.core.trial_limits.reserve_ai_course_generation", AsyncMock()) as reserve,
        patch("app.core.trial_limits.release_ai_course_generation", AsyncMock()) as release,
        patch("app.modules.ai.budget.check_and_charge_llm_budget", AsyncMock()) as charge,
        patch("app.modules.ai.budget.refund_llm_budget", AsyncMock()) as refund,
        pytest.raises(job_service.AIJobSubmissionUnavailableError),
    ):
        await job_service.submit_ai_job(
            db,
            tenant_id=tenant_id,
            user_id=uuid4(),
            course_id=None,
            params={},
            task_name="generate_course",
            task_kwargs=lambda job: {"job_id": job.id},
            active_limit=2,
            worker_concurrency=2,
            historical_estimate_seconds=510,
            generation=True,
            reserve_course_generation=True,
            dispatcher=FailingDispatcher(),
        )

    reserve.assert_awaited_once_with(db, tenant_id)
    charged_month = charge.await_args.kwargs["month_key"]
    charge.assert_awaited_once_with(db, str(tenant_id), operation="generate_course", month_key=charged_month)
    update_job.assert_awaited_once()
    release.assert_awaited_once_with(db, tenant_id)
    refund.assert_awaited_once_with(db, str(tenant_id), "generate_course", month_key=charged_month)
    assert db.commit.await_count == 2


@pytest.mark.asyncio
async def test_submission_rejects_before_generation_reservation_or_budget_charge():
    db = AsyncMock()
    tenant_id = uuid4()
    admission_error = job_service.AIJobAdmissionLimitReachedError(
        tenant_id=tenant_id,
        active_count=2,
        active_limit=2,
    )

    with (
        patch.object(
            job_service,
            "create_admitted_ai_job",
            AsyncMock(side_effect=admission_error),
        ),
        patch("app.core.trial_limits.reserve_ai_course_generation", AsyncMock()) as reserve,
        patch("app.modules.ai.budget.check_and_charge_llm_budget", AsyncMock()) as charge,
        pytest.raises(job_service.AIJobAdmissionLimitReachedError),
    ):
        await job_service.submit_ai_job(
            db,
            tenant_id=tenant_id,
            user_id=uuid4(),
            course_id=None,
            params={},
            task_name="generate_course",
            task_kwargs=lambda job: {"job_id": job.id},
            active_limit=2,
            worker_concurrency=2,
            historical_estimate_seconds=510,
            generation=True,
            reserve_course_generation=True,
        )

    reserve.assert_not_awaited()
    charge.assert_not_awaited()
    db.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_module_endpoint_maps_request_to_submission_interface():
    from app.modules.ai import router
    from app.modules.ai.schemas import AIRegenerateModuleRequest

    tenant_id, user_id, module_id, course_id = uuid4(), uuid4(), uuid4(), uuid4()
    user = SimpleNamespace(id=user_id, tenant_id=tenant_id)
    module = SimpleNamespace(id=module_id, tenant_id=tenant_id, course_id=course_id)
    db = AsyncMock()
    db.get.return_value = module
    db.execute.return_value = Mock(scalar_one_or_none=Mock(
        return_value=SimpleNamespace(status="draft", current_release_id=None),
    ))
    captured = {}

    async def submit(db_arg, **kwargs):
        captured.update(kwargs)
        return _router_job(course_id), {"queue_position": 1}

    with (
        patch.object(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=1)),
        patch.object(router, "submit_ai_job", side_effect=submit),
    ):
        await router.regenerate_module(
            module_id,
            AIRegenerateModuleRequest(guidance="Shorter", language="ru"),
            db=db,
            user=user,
        )

    assert captured["task_name"] == "regenerate_module"
    assert captured["params"] == {
        "action": "regenerate_module",
        "module_id": str(module_id),
        "guidance": "Shorter",
        "language": "ru",
    }
    assert captured["task_kwargs"](_router_job(course_id)) == {
        "job_id": "job-1",
        "module_id": str(module_id),
        "guidance": "Shorter",
        "language": "ru",
        "tenant_id": str(tenant_id),
        "user_id": str(user_id),
    }


@pytest.mark.asyncio
async def test_lesson_endpoint_maps_request_to_submission_interface():
    from app.modules.ai import router
    from app.modules.ai.schemas import AIRegenerateLessonRequest

    tenant_id, user_id = uuid4(), uuid4()
    lesson_id, module_id, course_id = uuid4(), uuid4(), uuid4()
    user = SimpleNamespace(id=user_id, tenant_id=tenant_id)
    lesson = SimpleNamespace(id=lesson_id, tenant_id=tenant_id, module_id=module_id)
    module = SimpleNamespace(id=module_id, tenant_id=tenant_id, course_id=course_id)
    db = AsyncMock()
    db.get.side_effect = [lesson, module]
    db.execute.return_value = Mock(scalar_one_or_none=Mock(
        return_value=SimpleNamespace(status="draft", current_release_id=None),
    ))
    captured = {}

    async def submit(db_arg, **kwargs):
        captured.update(kwargs)
        return _router_job(course_id), {"queue_position": 1}

    with (
        patch.object(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=1)),
        patch.object(router, "submit_ai_job", side_effect=submit),
    ):
        await router.regenerate_lesson(
            lesson_id,
            AIRegenerateLessonRequest(guidance="Add examples", regenerate_quiz=False),
            db=db,
            user=user,
        )

    assert captured["task_name"] == "regenerate_lesson"
    assert captured["params"] == {
        "action": "regenerate_lesson",
        "lesson_id": str(lesson_id),
        "guidance": "Add examples",
        "regenerate_quiz": False,
    }
    assert captured["task_kwargs"](_router_job(course_id)) == {
        "job_id": "job-1",
        "lesson_id": str(lesson_id),
        "guidance": "Add examples",
        "regenerate_quiz": False,
        "tenant_id": str(tenant_id),
        "user_id": str(user_id),
    }


@pytest.mark.asyncio
async def test_regeneration_completion_rolls_back_when_job_was_cancelled():
    from app.modules.ai.router import _finish_regeneration_job

    session = AsyncMock()
    session.execute.return_value = SimpleNamespace(rowcount=0)

    completed = await _finish_regeneration_job(
        session,
        "job-1",
        uuid4(),
        status="completed",
        progress=100,
    )

    assert completed is False
    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()


@pytest.mark.parametrize("kind", ["lesson", "module"])
@pytest.mark.parametrize("status", ["published", "draft", "archived"])
@pytest.mark.asyncio
async def test_regeneration_rejects_previously_published_course_before_enqueue(kind, status):
    from fastapi import HTTPException

    from app.modules.ai import router
    from app.modules.ai.schemas import AIRegenerateLessonRequest, AIRegenerateModuleRequest

    tenant_id, module_id, lesson_id, course_id = uuid4(), uuid4(), uuid4(), uuid4()
    user = SimpleNamespace(id=uuid4(), tenant_id=tenant_id)
    module = SimpleNamespace(id=module_id, course_id=course_id, tenant_id=tenant_id)
    lesson = SimpleNamespace(id=lesson_id, module_id=module_id, tenant_id=tenant_id)
    course = SimpleNamespace(id=course_id, tenant_id=tenant_id, status=status, current_release_id=uuid4())
    db = AsyncMock()
    db.get.side_effect = [lesson, module] if kind == "lesson" else [module]
    db.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=course))
    with (
        patch.object(router, "resolve_tenant_ai_active_limit", AsyncMock(return_value=1)),
        patch.object(router, "submit_ai_job", AsyncMock(return_value=(_router_job(course_id), {}))) as submit,
        pytest.raises(HTTPException) as error,
    ):
        if kind == "lesson":
            await router.regenerate_lesson(lesson_id, AIRegenerateLessonRequest(), db=db, user=user)
        else:
            await router.regenerate_module(module_id, AIRegenerateModuleRequest(), db=db, user=user)

    assert error.value.status_code == 409
    assert error.value.detail == {"code": "regeneration_requires_draft"}
    submit.assert_not_awaited()


@pytest.mark.parametrize("kind", ["lesson", "module"])
@pytest.mark.asyncio
async def test_queued_regeneration_stops_if_course_has_since_been_published(kind):
    from contextlib import asynccontextmanager

    from app.core import db
    from app.modules.ai import router

    tenant_id, module_id, lesson_id, course_id = uuid4(), uuid4(), uuid4(), uuid4()
    module = SimpleNamespace(id=module_id, course_id=course_id, tenant_id=tenant_id)
    lesson = SimpleNamespace(id=lesson_id, module_id=module_id, tenant_id=tenant_id)
    course = SimpleNamespace(id=course_id, tenant_id=tenant_id, status="published", current_release_id=uuid4())
    session = AsyncMock()
    session.get.side_effect = [lesson, module] if kind == "lesson" else [module]
    session.execute.return_value = Mock(scalar_one_or_none=Mock(return_value=course))

    @asynccontextmanager
    async def factory():
        yield session

    with (
        patch.object(db, "async_session_factory", factory),
        patch.object(router.auth, "_set_tenant_security_context", AsyncMock()),
        patch.object(router, "_set_regeneration_job_state", AsyncMock(return_value=True)) as state,
        patch.object(router.ResilientLLMClient, "from_settings_async", AsyncMock()) as model,
    ):
        if kind == "lesson":
            outcome = await router._regenerate_lesson_job("job-1", lesson_id, "", True, tenant_id, uuid4())
        else:
            outcome = await router._regenerate_module_job("job-1", module_id, "", "ru", tenant_id, uuid4())

    assert outcome == {"job_id": "job-1", "status": "failed"}
    assert state.await_args.kwargs["status"] == "failed"
    assert "FOR UPDATE" in str(session.execute.await_args.args[0])
    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()
    session.delete.assert_not_awaited()
    model.assert_not_awaited()


@pytest.mark.asyncio
async def test_regeneration_progress_binds_the_tenant_in_its_own_transaction(monkeypatch):
    from contextlib import asynccontextmanager

    from app.core import db
    from app.modules.ai.router import _set_regeneration_job_state

    session = AsyncMock()
    session.execute.return_value = SimpleNamespace(rowcount=1)

    @asynccontextmanager
    async def factory():
        yield session

    monkeypatch.setattr(db, "async_session_factory", factory)
    tenant_id = uuid4()
    assert await _set_regeneration_job_state("job-1", tenant_id, status="running", progress=20)
    bind, change = session.execute.await_args_list
    assert "set_current_tenant" in str(bind.args[0])
    assert bind.args[1] == {"tid": str(tenant_id)}
    assert str(change.args[0].compile().params["tenant_id_1"]) == str(tenant_id)
    session.commit.assert_awaited_once()
