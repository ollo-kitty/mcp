from typing import Any, Mapping

from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.model.event.tool_failed_event import ToolFailedEvent
from dd_arch.domain.invocation.model.event.tool_invoked_event import ToolInvokedEvent
from dd_arch.domain.invocation.service.i_invocation_service import IInvocationService


class InvocationServiceImpl(IInvocationService):
    async def log_from_event(
        self,
        event: ToolInvokedEvent | ToolFailedEvent,
    ) -> InvocationLogEntity:
        if isinstance(event, ToolInvokedEvent):
            return InvocationLogEntity.from_invoked_event(event)
        if isinstance(event, ToolFailedEvent):
            return InvocationLogEntity.from_failed_event(event)
        raise TypeError(f"unsupported invocation event: {type(event).__name__}")

    async def summarize_result(self, result: Any, limit: int = 512) -> str:
        summary = result if isinstance(result, str) else repr(result)
        if len(summary) <= limit:
            return summary
        return summary[:limit]

    async def error_rate(self, total_calls: int, error_count: int) -> float:
        if total_calls <= 0:
            return 0.0
        return error_count / total_calls

    async def normalize_stats(self, stats: Mapping[str, Any]) -> dict[str, Any]:
        total_calls = int(stats.get("total_calls", 0))
        error_count = int(stats.get("error_count", 0))
        by_tool = stats.get("by_tool", {})
        return {
            "total_calls": total_calls,
            "error_count": error_count,
            "error_rate": await self.error_rate(total_calls, error_count),
            "by_tool": dict(by_tool),
        }
