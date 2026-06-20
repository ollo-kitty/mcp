from typing import Protocol

from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.model.event.tool_failed_event import ToolFailedEvent
from dd_arch.domain.invocation.model.event.tool_invoked_event import ToolInvokedEvent
from dd_arch.domain.invocation.service.i_invocation_service import IInvocationService


class IAsyncLogWriter(Protocol):
    async def enqueue(self, log: InvocationLogEntity) -> None:
        ...


class AuditLogEventHandler:
    def __init__(
        self,
        invocation_service: IInvocationService,
        log_writer: IAsyncLogWriter,
    ) -> None:
        self._invocation_service = invocation_service
        self._log_writer = log_writer

    async def handle(self, event: object) -> None:
        if not isinstance(event, ToolInvokedEvent | ToolFailedEvent):
            return
        log = await self._invocation_service.log_from_event(event)
        await self._log_writer.enqueue(log)

    async def __call__(self, event: object) -> None:
        await self.handle(event)
