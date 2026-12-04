"""Wake authorized job-status readers when PostgreSQL commits a change."""

import asyncio
import logging
from collections import defaultdict
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from hashlib import sha256
from uuid import UUID

import asyncpg  # type: ignore[import-untyped]
from sqlalchemy.engine import make_url

from app.modules.ai.schemas import AIJobResponse

logger = logging.getLogger(__name__)
CHANNEL = "kamilya_ai_job_status"
ACTIVE_STATUSES = frozenset(("pending", "running", "reconciliation_required"))
RECHECK_SECONDS = 12
COALESCE_SECONDS = 0.15
TRIGGER_CHECK = """
SELECT EXISTS (
    SELECT 1 FROM pg_catalog.pg_trigger
    WHERE tgrelid = 'public.ai_jobs'::regclass
      AND tgname = 'kamilya_ai_job_status_changed'
      AND tgenabled IN ('O', 'A')
)
"""


class JobStatusUpdates:
    """One listener per API process. PostgreSQL remains the status authority."""

    def __init__(self, database_url: str) -> None:
        self.dsn = make_url(database_url).set(drivername="postgresql").render_as_string(hide_password=False)
        self.subscribers: dict[str, set[asyncio.Event]] = defaultdict(set)
        self.in_flight: dict[tuple[bytes, str, int], asyncio.Task[AIJobResponse]] = {}
        self.ready = asyncio.Event()
        self.generation = 0
        self.listener: asyncio.Task[None] | None = None

    def start(self) -> None:
        if self.listener is None:
            self.listener = asyncio.create_task(self._listen())

    @asynccontextmanager
    async def subscribe(self, tenant_id: UUID) -> AsyncIterator[asyncio.Event]:
        tenant = str(tenant_id)
        changed = asyncio.Event()
        self.subscribers[tenant].add(changed)
        try:
            async with asyncio.timeout(2):
                await self.ready.wait()
            yield changed
        finally:
            group = self.subscribers.get(tenant)
            if group is not None:
                group.discard(changed)
                if not group:
                    del self.subscribers[tenant]

    async def close(self) -> None:
        if self.listener is not None:
            self.listener.cancel()
            await asyncio.gather(self.listener, return_exceptions=True)
            self.listener = None
            self.ready.clear()

    def notify_tenant(self, tenant: str) -> None:
        self.generation += 1
        for subscriber in self.subscribers.get(tenant, ()):
            subscriber.set()

    async def _listen(self) -> None:
        while True:
            connection = None
            disconnected = asyncio.Event()
            try:
                connection = await asyncpg.connect(
                    self.dsn, timeout=2, server_settings={"application_name": "kamilya-job-status-sse"},
                )
                if not await connection.fetchval(TRIGGER_CHECK):
                    raise RuntimeError("Job status notification trigger unavailable")
                connection.add_termination_listener(lambda _, signal=disconnected: signal.set())
                await connection.add_listener(CHANNEL, lambda _conn, _pid, _channel, payload: self.notify_tenant(payload))
                self.generation += 1
                self.ready.set()
                for tenant in self.subscribers:
                    self.notify_tenant(tenant)
                await disconnected.wait()
            except (OSError, TimeoutError, asyncpg.PostgresError, RuntimeError):
                logger.warning("ai_job_status_notification_listener_unavailable")
            finally:
                if connection is not None:
                    connection.terminate()
                if self.listener is asyncio.current_task():
                    self.ready.clear()
                    for tenant in self.subscribers:
                        self.notify_tenant(tenant)
            await asyncio.sleep(2)

    async def snapshot(
        self, token: str, job_id: str, read: Callable[[], Awaitable[AIJobResponse]], *,
        opening: bool = False,
    ) -> AIJobResponse:
        # Only identical authenticated credentials may share a simultaneous read.
        key = (sha256(token.encode()).digest(), job_id, self.generation)
        task = self.in_flight.get(key)
        if task is None:
            async def load() -> AIJobResponse:
                try:
                    async with asyncio.timeout(5):
                        if opening:
                            await asyncio.sleep(COALESCE_SECONDS)
                        return await read()
                finally:
                    self.in_flight.pop(key, None)

            task = asyncio.create_task(load())
            self.in_flight[key] = task
            # A disconnected subscriber may leave a read finishing on its own.
            task.add_done_callback(lambda done: None if done.cancelled() else done.exception())
        return await asyncio.shield(task)
