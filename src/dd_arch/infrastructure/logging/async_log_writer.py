import asyncio

from dd_arch.domain.invocation.adapter.repository.i_invocation_log_repository import (
    IInvocationLogRepository,
)
from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)


class AsyncLogWriter:
    def __init__(
        self,
        repository: IInvocationLogRepository,
        batch_size: int = 100,
        flush_interval: float = 0.5,
    ) -> None:
        self._repository = repository
        self._batch_size = batch_size
        self._flush_interval = flush_interval
        self._queue: asyncio.Queue[InvocationLogEntity] = asyncio.Queue()
        self._task: asyncio.Task[None] | None = None
        self._stopping = False

    async def start(self) -> None:
        if self._task is None or self._task.done():
            self._stopping = False
            self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stopping = True
        if self._task is not None:
            await self._task
            self._task = None
        await self.flush()

    async def enqueue(self, log: InvocationLogEntity) -> None:
        await self._queue.put(log)

    async def flush(self) -> None:
        batch = self._drain()
        if batch:
            await self._repository.add_many(batch)

    async def _run(self) -> None:
        batch: list[InvocationLogEntity] = []
        while not self._stopping:
            batch = []
            try:
                first = await asyncio.wait_for(
                    self._queue.get(),
                    timeout=self._flush_interval,
                )
            except TimeoutError:
                await self.flush()
                continue
            batch.append(first)
            batch.extend(self._drain(limit=self._batch_size - len(batch)))
            if batch:
                await self._repository.add_many(batch)
                batch = []

    def _drain(self, limit: int | None = None) -> list[InvocationLogEntity]:
        items: list[InvocationLogEntity] = []
        while limit is None or len(items) < limit:
            try:
                items.append(self._queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        return items
