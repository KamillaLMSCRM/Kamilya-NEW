"""Wake authorized job-status readers when PostgreSQL commits a change."""

import asyncio
import logging
from collections import defaultdict
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AsyncExitStack, asynccontextmanager
from hashlib import sha256
from typing import Any, Generic, TypeVar
from uuid import UUID

import asyncpg  # type: ignore[import-untyped]
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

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


Snapshot = TypeVar("Snapshot")


class PostgresStatusUpdates(Generic[Snapshot]):
    """Coalesce authorized snapshot reads after committed PostgreSQL changes."""

    def __init__(self, database_url: str, *, channel: str, trigger_check: str, connection_name: str) -> None:
        self.channel = channel
        self.trigger_check = trigger_check
        self.connection_name = connection_name
        # Use the same dialect as normal API requests. Its DSN options (for
        # example ssl) are translated into asyncpg arguments by SQLAlchemy.
        self.engine = create_async_engine(database_url, poolclass=NullPool)
        self.subscribers: dict[str, set[asyncio.Event]] = defaultdict(set)
        self.in_flight: dict[tuple[bytes, str, int], asyncio.Task[Snapshot]] = {}
        self.ready = asyncio.Event()
        self.generation = 0
        self.listener: asyncio.Task[None] | None = None

    def start(self, *additional: "PostgresStatusUpdates[Any]") -> None:
        if self.listener is None:
            self.listener = asyncio.create_task(self._listen((self, *additional)))

    @asynccontextmanager
    async def subscribe(self, scope: str | UUID) -> AsyncIterator[asyncio.Event]:
        tenant = str(scope)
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
        await self.engine.dispose()

    def notify_tenant(self, tenant: str) -> None:
        self.generation += 1
        for subscriber in self.subscribers.get(tenant, ()):
            subscriber.set()

    def _set_connection_ready(self, ready: bool) -> None:
        if ready:
            self.ready.set()
        else:
            self.ready.clear()
        self.generation += 1
        for subscribers in self.subscribers.values():
            for changed in subscribers:
                changed.set()

    def _receive(self, _conn: object, _pid: int, _channel: str, scope: str) -> None:
        self.notify_tenant(scope)

    async def _listen(self, channels: tuple["PostgresStatusUpdates[Any]", ...]) -> None:
        while True:
            disconnected = asyncio.Event()
            try:
                async with AsyncExitStack() as stack:
                    async with asyncio.timeout(3):
                        lease = await stack.enter_async_context(self.engine.connect())
                        driver = (await lease.get_raw_connection()).driver_connection
                        if driver is None:
                            raise RuntimeError("PostgreSQL notification connection unavailable")
                        await driver.execute("SELECT set_config('application_name', $1, false)", self.connection_name)
                        driver.add_termination_listener(lambda _, signal=disconnected: signal.set())
                        for updates in channels:
                            if not await driver.fetchval(updates.trigger_check):
                                logger.warning("status_notification_trigger_unavailable channel=%s", updates.channel)
                                continue
                            await driver.add_listener(updates.channel, updates._receive)
                            updates._set_connection_ready(True)
                    if not any(updates.ready.is_set() for updates in channels):
                        raise RuntimeError("Status notification triggers unavailable")
                    await disconnected.wait()
            except (OSError, TimeoutError, SQLAlchemyError, asyncpg.PostgresError, asyncpg.InterfaceError, RuntimeError):
                logger.warning("status_notification_listener_unavailable channel=%s", self.channel)
            finally:
                if self.listener is asyncio.current_task():
                    for updates in channels:
                        updates._set_connection_ready(False)
            await asyncio.sleep(2)

    async def snapshot(
        self, token: str, resource_id: str, read: Callable[[], Awaitable[Snapshot]], *,
        opening: bool = False,
    ) -> Snapshot:
        # Only identical authenticated credentials may share a simultaneous read.
        key = (sha256(token.encode()).digest(), resource_id, self.generation)
        task = self.in_flight.get(key)
        if task is None:
            async def load() -> Snapshot:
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



class JobStatusUpdates(PostgresStatusUpdates[AIJobResponse]):
    """One generation listener per API process; existing tenant-wide queue wakeups."""

    def __init__(self, database_url: str) -> None:
        super().__init__(database_url, channel=CHANNEL, trigger_check=TRIGGER_CHECK,
                         connection_name="kamilya-job-status-sse")
