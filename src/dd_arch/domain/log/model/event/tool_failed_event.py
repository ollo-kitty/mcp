from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping

from dd_arch.types.enums.error_code_enum import ErrorCodeEnum


@dataclass(frozen=True)
class ToolFailedEvent:
    tool_name: str
    arguments: Mapping[str, Any]
    error_message: str
    code: ErrorCodeEnum | str
    duration_ms: int | None
    trace_id: str | None = None

    def __post_init__(self) -> None:
        if not self.tool_name:
            raise ValueError("tool event name is required")
        object.__setattr__(self, "arguments", MappingProxyType(dict(self.arguments)))
        if isinstance(self.code, ErrorCodeEnum):
            object.__setattr__(self, "code", self.code.code)

    def arguments_dict(self) -> dict[str, Any]:
        return dict(self.arguments)

    @classmethod
    def of(
        cls,
        tool_name: str,
        arguments: Mapping[str, Any] | None,
        error_message: str,
        code: ErrorCodeEnum | str,
        duration_ms: int | None = None,
        trace_id: str | None = None,
    ) -> "ToolFailedEvent":
        return cls(
            tool_name=tool_name,
            arguments=dict(arguments or {}),
            error_message=error_message,
            code=code,
            duration_ms=duration_ms,
            trace_id=trace_id,
        )
