from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping


@dataclass(frozen=True)
class ToolInvokedEvent:
    tool_name: str
    arguments: Mapping[str, Any]
    result_summary: str | None
    duration_ms: int | None
    trace_id: str | None = None

    def __post_init__(self) -> None:
        if not self.tool_name:
            raise ValueError("tool event name is required")
        object.__setattr__(self, "arguments", MappingProxyType(dict(self.arguments)))

    def arguments_dict(self) -> dict[str, Any]:
        return dict(self.arguments)

    @classmethod
    def of(
        cls,
        tool_name: str,
        arguments: Mapping[str, Any] | None = None,
        result_summary: str | None = None,
        duration_ms: int | None = None,
        trace_id: str | None = None,
    ) -> "ToolInvokedEvent":
        return cls(
            tool_name=tool_name,
            arguments=dict(arguments or {}),
            result_summary=result_summary,
            duration_ms=duration_ms,
            trace_id=trace_id,
        )
