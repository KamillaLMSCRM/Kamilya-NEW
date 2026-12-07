"""Celery app configuration"""

import logging
import os
import ssl
from contextvars import Token
from time import perf_counter
from typing import Any

from celery import Celery
from celery.signals import task_postrun, task_prerun, worker_init, worker_process_init
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.core.operation_log import operation_event, stable_label, task_trace, uuid_label

settings = get_settings()


def _redis_ssl_options() -> dict[str, object] | None:
    """Build Celery TLS options from the Redis URL and explicit policy.

    Production should keep certificate verification enabled.  The opt-out is
    reserved for a transitional self-signed certificate on a private VPS;
    it still encrypts the connection but must be replaced with a public CA
    certificate before treating the endpoint as a permanent public service.
    """
    if not str(settings.REDIS_URL).startswith("rediss://"):
        return None
    verify = os.getenv("REDIS_TLS_VERIFY", "true").strip().lower() not in {
        "0",
        "false",
        "no",
        "off",
    }
    return {"ssl_cert_reqs": ssl.CERT_REQUIRED if verify else ssl.CERT_NONE}


def _broker_transport_options() -> dict[str, object]:
    options: dict[str, object] = {"visibility_timeout": 3600}
    if (settings.DEPLOYMENT_ENVIRONMENT in {
            "vm-development-worker", "render-development-worker", "render-development",
        } and str(settings.REDIS_URL).startswith("rediss://")):
        # An idle TLS socket can stall pidbox replies in Redis health-check PING.
        # These bound broker I/O, not model execution or task acknowledgement.
        options.update(socket_timeout=10, socket_connect_timeout=10, socket_keepalive=True)
    return options


_redis_ssl_options = _redis_ssl_options()

celery_app = Celery(
    "kamilya_lms",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.modules.ai.tasks",
        "app.modules.positions.tasks",
        "app.modules.users.tasks",
        "app.modules.enrollments.notification_tasks",
        "app.modules.learning_reminders.tasks",
        "app.modules.learning_reminders.telegram_delivery",
        "app.modules.course_approval.notification_tasks",
        "app.modules.learning_cycles.tasks",
        "app.modules.media.tasks",
        "app.modules.candidate_assessments.retention_tasks",
        "app.modules.staff_import_sessions.retention_tasks",
        "app.modules.source_actuality.tasks",
        "app.modules.tenants.tasks",
        "app.modules.youtube_transcript.tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_default_queue="maintenance",
    task_create_missing_queues=True,
    task_routes={
        "ai.generate_course": {"queue": "ai"},
        "ai.regenerate_module": {"queue": "ai"},
        "ai.regenerate_lesson": {"queue": "ai"},
        "ai.ingest_document": {"queue": "documents"},
        "documents.reindex": {"queue": "documents"},
        "documents.cleanup": {"queue": "maintenance"},
        "documents.hash_backfill": {"queue": "maintenance"},
        "source_actuality.analyze_review": {"queue": "documents"},
        "youtube.import_transcript": {"queue": "documents"},
        "youtube.analyze_transcript": {"queue": "documents"},
        "positions.apply_course_rules": {"queue": "maintenance"},
        "users.deliver_invitation": {"queue": "notifications"},
        "enrollments.deliver_assignment_notification": {"queue": "notifications"},
        "enrollments.recover_assignment_notifications": {"queue": "notifications"},
        "learning_reminders.deliver": {"queue": "notifications"},
        "learning_reminders.recover": {"queue": "notifications"},
        "learning_reminders.recover_telegram": {"queue": "notifications"},
        "course_approval.deliver_workflow_delivery": {"queue": "notifications"},
        "course_approval.recover_workflow_deliveries": {"queue": "notifications"},
        "course_approval.recover_workflow_deadlines": {"queue": "notifications"},
        "media.assemble_track": {"queue": "media"},
        "media.purge_due_retention": {"queue": "maintenance"},
        "learning_cycles.materialize": {"queue": "maintenance"},
        "learning_cycles.recover_due": {"queue": "maintenance"},
        "candidate_assessments.enforce_retention": {"queue": "maintenance"},
        "staff_import.cleanup_expired_sources": {"queue": "maintenance"},
        "crm.deliver_lead_outbox": {"queue": "notifications"},
        "crm.recover_lead_outbox": {"queue": "notifications"},
    },
    beat_schedule={
        "recover-due-learning-cycles": {
            "task": "learning_cycles.recover_due",
            "schedule": 60.0,
        },
        "recover-due-assignment-notifications": {
            "task": "enrollments.recover_assignment_notifications",
            "schedule": 60.0,
        },
        "recover-due-telegram-learning-events": {
            "task": "learning_reminders.recover_telegram",
            "schedule": 60.0,
        },
        "recover-course-approval-deliveries": {
            "task": "course_approval.recover_workflow_deliveries",
            "schedule": 60.0,
        },
        "recover-course-approval-deadlines": {
            "task": "course_approval.recover_workflow_deadlines",
            "schedule": 60.0,
        },
        "purge-due-proctoring-media": {
            "task": "media.purge_due_retention",
            "schedule": 3600.0,
        },
    },
    beat_max_loop_interval=30.0,
    task_annotations={
        "ai.generate_course": {
            "soft_time_limit": 1200,
            "time_limit": 1500,
        },
        "documents.reindex": {
            "soft_time_limit": 900,
            "time_limit": 1200,
        },
        "source_actuality.analyze_review": {
            "soft_time_limit": 900,
            "time_limit": 1200,
        },
        "youtube.import_transcript": {
            "soft_time_limit": 90,
            "time_limit": 120,
        },
        "youtube.analyze_transcript": {
            "soft_time_limit": 90,
            "time_limit": 120,
        },
    },
    task_soft_time_limit=300,
    task_time_limit=600,
    broker_connection_retry_on_startup=True,
    broker_transport_options=_broker_transport_options(),
    result_expires=86400,
    # Upstash uses rediss:// — Celery 5.6+ requires explicit ssl options
    # for the redis broker/backend when REDIS_URL starts with rediss://.
    # Pass ssl.CERT_REQUIRED as the int value (don't pass the string
    # "CERT_REQUIRED" — redis-py 5.x rejects it with
    # "Invalid SSL Certificate Requirements Flag: CERT_REQUIRED").
    broker_use_ssl=_redis_ssl_options,
    redis_backend_use_ssl=_redis_ssl_options,
)


@task_prerun.connect  # type: ignore[untyped-decorator]
def _log_task_start(task_id: str, task: Any, **_kwargs: object) -> None:
    trace_id = uuid_label(task_id)
    if trace_id is None:
        return
    task.request.operation_trace_token = task_trace.set((trace_id, perf_counter()))
    operation_event("worker.task.started", task=stable_label(task.name), retries=task.request.retries)


@task_postrun.connect  # type: ignore[untyped-decorator]
def _log_task_end(task: Any, state: str, **_kwargs: object) -> None:
    token: Token[tuple[str, float] | None] | None = getattr(task.request, "operation_trace_token", None)
    trace = task_trace.get()
    if token is None or trace is None:
        return
    try:
        operation_event(
            "worker.task.finished",
            level=logging.INFO if state == "SUCCESS" else logging.WARNING,
            task=stable_label(task.name),
            outcome=stable_label(state.lower()),
            duration_ms=round((perf_counter() - trace[1]) * 1000),
        )
    finally:
        task_trace.reset(token)


@worker_init.connect  # type: ignore[untyped-decorator]
def _configure_worker_database(**_kwargs: object) -> AsyncEngine:
    """Bind worker sessions to a loop-safe engine without replacing the factory.

    Celery's synchronous task wrappers create short-lived event loops.  A pooled
    asyncpg connection can therefore outlive the loop that owns it and poison a
    later task.  Workers do not need connection reuse across those loops, while
    the API still benefits from its configured pool.
    """
    from app.core import db as _db

    current_engine = _db.engine
    if isinstance(current_engine.sync_engine.pool, NullPool):
        _db.async_session_factory.configure(bind=current_engine)
        return current_engine

    worker_engine = create_async_engine(
        current_engine.url,
        echo=_db.settings.DEBUG,
        pool_pre_ping=True,
        poolclass=NullPool,
    )
    # Drop the worker process's reference to the API-style pool without trying
    # to close connections through an event loop that may no longer exist.
    current_engine.sync_engine.dispose(close=False)
    _db.async_session_factory.configure(bind=worker_engine)
    _db.engine = worker_engine
    return worker_engine


@worker_process_init.connect
def _reset_db_engine_after_fork(**kwargs) -> None:
    """Discard the module-level async SQLAlchemy engine after fork().

    The async engine in app.core.db is created at import time on the
    parent process's event loop. After Celery prefork spawns children,
    the inherited pool references a loop that the child does NOT own —
    any await on a connection from that pool raises
    "got Future attached to a different loop" the moment the task
    schedules an async operation on the child's loop.

    Disposing the inherited pool is sufficient: SQLAlchemy recreates
    connections lazily on the child's event loop, while keeping the
    declarative model registry shared by all imported model modules.

    Same treatment for Redis, which Celery itself manages — but
    app-level redis clients (e.g. rate_limit) might cache a connection.
    """
    try:
        from app.core import db as _db

        # Abandon the inherited pool without closing async connections through
        # a parent-process event loop. NullPool workers normally have no idle
        # connections, and a fresh pool is created lazily in the child.
        if getattr(_db, "engine", None) is not None:
            _db.engine.sync_engine.dispose(close=False)

        # Keep the existing db module and model registry intact. Reloading
        # app.core.db creates a second declarative Base, which splits model
        # metadata across modules imported before and after the reload. That
        # makes cross-model foreign keys fail during mapper configuration.
    except Exception:
        # If the dispose fails (no DB used, no engine built, etc.),
        # do not crash worker init — the first task may still work
        # if the engine wasn't actually used.
        import logging

        logging.getLogger(__name__).warning("worker_process_init: engine reset failed; continuing", exc_info=True)
