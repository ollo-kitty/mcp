from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

from dd_arch.types.enums.error_code_enum import ErrorCodeEnum

T = TypeVar("T")


class Response(BaseModel, Generic[T]):
    model_config = ConfigDict(extra="forbid")

    code: str
    info: str
    data: T | None = None

    @classmethod
    def ok(cls, data: T | None = None) -> "Response[T]":
        return cls(code="0000", info="success", data=data)

    @classmethod
    def fail(cls, code: ErrorCodeEnum | str, info: str) -> "Response[None]":
        code_value = code.code if isinstance(code, ErrorCodeEnum) else code
        return cls(code=code_value, info=info, data=None)
