from abc import ABC, abstractmethod
from typing import Any, Mapping

from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.model.event.tool_failed_event import ToolFailedEvent
from dd_arch.domain.invocation.model.event.tool_invoked_event import ToolInvokedEvent


class IInvocationService(ABC):
    @abstractmethod
    async def log_from_event(
        self,
        event: ToolInvokedEvent | ToolFailedEvent,
    ) -> InvocationLogEntity:
        raise NotImplementedError

    @abstractmethod
    async def summarize_result(self, result: Any, limit: int = 512) -> str:
        raise NotImplementedError

    @abstractmethod
    async def error_rate(self, total_calls: int, error_count: int) -> float:
        raise NotImplementedError

    @abstractmethod
    async def normalize_stats(self, stats: Mapping[str, Any]) -> dict[str, Any]:
        raise NotImplementedError
