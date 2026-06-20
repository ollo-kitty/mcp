
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Mapping

from dd_arch.domain.tool.model.valobj.ToolParameterVO import ToolParameterVO
from dd_arch.domain.tool.model.valobj.ToolStatusEnumVO import ToolStatusEnumVO



def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass
class ToolEntity:
    name: str
    description: str | None
    code: str
    is_async: bool = False
    tags: list[str] = field(default_factory=list)
    parameters: list[ToolParameterVO] = field(default_factory=list)
    config: dict[str, Any] = field(default_factory=dict)
    status: ToolStatusEnumVO = ToolStatusEnumVO.DRAFT
    created_at: datetime = field(default_factory=_utc_now)
    updated_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        self.tags = list(self.tags)
        self.parameters = list(self.parameters)
        self.config = dict(self.config)
        if isinstance(self.status, str):
            self.status = ToolStatusEnumVO(self.status)
        self.validate()

    def validate(self) -> None:
        if not self.name or not self.name.isidentifier():
            raise ValueError(f"invalid tool name: {self.name!r}")
        if not self.code or not self.code.strip():
            raise ValueError("tool code is required")
        seen: set[str] = set()
        for param in self.parameters:
            if param.name in seen:
                raise ValueError(f"duplicate parameter name: {param.name}")
            seen.add(param.name)

    def enable(self) -> None:
        self.status = ToolStatusEnumVO.ENABLED
        self.updated_at = _utc_now()

    def disable(self) -> None:
        self.status = ToolStatusEnumVO.DISABLED
        self.updated_at = _utc_now()

    def activate(self) -> None:
        if self.status is ToolStatusEnumVO.DRAFT:
            self.status = ToolStatusEnumVO.ENABLED
            self.updated_at = _utc_now()

    def is_enabled(self) -> bool:
        return self.status is ToolStatusEnumVO.ENABLED

    def update_code(self, code: str, is_async: bool) -> None:
        self.code = code
        self.is_async = is_async
        self.updated_at = _utc_now()
        self.validate()

    def update_params(self, parameters: list[ToolParameterVO]) -> None:
        self.parameters = list(parameters)
        self.updated_at = _utc_now()
        self.validate()

    def update_config(self, config: Mapping[str, Any]) -> None:
        self.config = dict(config)
        self.updated_at = _utc_now()

    def to_input_schema(self) -> dict[str, Any]:
        properties: dict[str, Any] = {}
        required: list[str] = []
        for param in self.parameters:
            prop: dict[str, Any] = {"type": param.type.json_type}
            if param.description:
                prop["description"] = param.description
            properties[param.name] = prop
            if param.required:
                required.append(param.name)
        schema: dict[str, Any] = {"type": "object", "properties": properties}
        if required:
            schema["required"] = required
        return schema
