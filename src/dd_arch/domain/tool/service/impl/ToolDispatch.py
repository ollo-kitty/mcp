import json
from typing import Any, Mapping, Sequence

from dd_arch.domain.tool.model.valobj import ParamTypeEnumVO, ToolParameterVO
from dd_arch.domain.tool.service.impl.AbstractToolDispatch import AbstractToolDispatch
from dd_arch.types.enums.error_code_enum import ErrorCodeEnum
from dd_arch.types.exception.tool_exception import ToolError


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ("true", "1", "yes", "on"):
            return True
        if lowered in ("false", "0", "no", "off", ""):
            return False
    raise ValueError(f"cannot coerce {value!r} to boolean")


def _coerce_json(value: Any, expected: type) -> Any:
    parsed = json.loads(value) if isinstance(value, str) else value
    if not isinstance(parsed, expected):
        raise ValueError(f"expected {expected.__name__}, got {type(parsed).__name__}")
    return parsed


class ToolDispatch(AbstractToolDispatch):
    def _coerce_arguments(
        self,
        parameters: Sequence[ToolParameterVO],
        raw_args: Mapping[str, Any],
    ) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for param in parameters:
            if param.name not in raw_args or raw_args[param.name] is None:
                if param.required and param.default is None:
                    raise ToolError(
                        ErrorCodeEnum.INVALID_INPUT,
                        f"missing required argument: {param.name}",
                    )
                result[param.name] = param.default
                continue
            try:
                result[param.name] = self._coerce_value(param.type, raw_args[param.name])
            except (ValueError, json.JSONDecodeError) as exc:
                raise ToolError(
                    ErrorCodeEnum.INVALID_INPUT,
                    f"invalid value for {param.name}: {exc}",
                ) from exc
        return result

    @staticmethod
    def _coerce_value(param_type: ParamTypeEnumVO, value: Any) -> Any:
        if param_type is ParamTypeEnumVO.STRING:
            return value if isinstance(value, str) else str(value)
        if param_type is ParamTypeEnumVO.INTEGER:
            return int(value)
        if param_type is ParamTypeEnumVO.NUMBER:
            return float(value)
        if param_type is ParamTypeEnumVO.BOOLEAN:
            return _coerce_bool(value)
        if param_type is ParamTypeEnumVO.ARRAY:
            return _coerce_json(value, list)
        if param_type is ParamTypeEnumVO.OBJECT:
            return _coerce_json(value, dict)
        return value
