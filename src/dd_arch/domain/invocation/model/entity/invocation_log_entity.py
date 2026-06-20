from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Mapping

from dd_arch.domain.invocation.model.event.tool_failed_event import ToolFailedEvent
from dd_arch.domain.invocation.model.event.tool_invoked_event import ToolInvokedEvent
from dd_arch.domain.invocation.model.valobj.invocation_status_enum_vo import (
    InvocationStatusEnumVO,
)


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass
class InvocationLogEntity:
    tool_name: str
    arguments: dict[str, Any]
    result_summary: str | None
    status: InvocationStatusEnumVO
    error_message: str | None
    duration_ms: int | None
    source: str = "mcp"
    created_at: datetime = field(default_factory=_utc_now)
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.tool_name:
            raise ValueError("invocation log tool name is required")
        self.arguments = dict(self.arguments)
        if isinstance(self.status, str):
            self.status = InvocationStatusEnumVO(self.status)

    @classmethod
    def record(
        cls,
        tool_name: str,
        arguments: Mapping[str, Any] | None,
        status: InvocationStatusEnumVO,
        result_summary: str | None = None,
        error_message: str | None = None,
        duration_ms: int | None = None,
        source: str = "mcp",
        created_at: datetime | None = None,
        id: int | None = None,
    ) -> "InvocationLogEntity":
        return cls(
            id=id,
            tool_name=tool_name,
            arguments=dict(arguments or {}),
            result_summary=result_summary,
            status=status,
            error_message=error_message,
            duration_ms=duration_ms,
            source=source,
            created_at=created_at or _utc_now(),
        )

    @classmethod
    def from_invoked_event(cls, event: ToolInvokedEvent) -> "InvocationLogEntity":
        return cls.record(
            tool_name=event.tool_name,
            arguments=event.arguments,
            result_summary=event.result_summary,
            status=InvocationStatusEnumVO.SUCCESS,
            duration_ms=event.duration_ms,
        )

    @classmethod
    def from_failed_event(cls, event: ToolFailedEvent) -> "InvocationLogEntity":
        return cls.record(
            tool_name=event.tool_name,
            arguments=event.arguments,
            result_summary=None,
            status=InvocationStatusEnumVO.ERROR,
            error_message=event.error_message,
            duration_ms=event.duration_ms,
        )
