from enum import Enum


class ErrorCodeEnum(Enum):
    INVALID_INPUT = ("INVALID_INPUT", False)
    UPSTREAM_FAILURE = ("UPSTREAM_FAILURE", True)
    INTERNAL_ERROR = ("INTERNAL_ERROR", False)
    UNKNOWN_TOOL = ("UNKNOWN_TOOL", False)
    TOOL_DISABLED = ("TOOL_DISABLED", False)
    SERIALIZATION = ("SERIALIZATION", False)
    COMPILE_ERROR = ("COMPILE_ERROR", False)
    INVALID_DEFINITION = ("INVALID_DEFINITION", False)

    def __init__(self, code: str, retryable: bool) -> None:
        self._code = code
        self._retryable = retryable

    @property
    def code(self) -> str:
        return self._code

    @property
    def retryable(self) -> bool:
        return self._retryable

    def __str__(self) -> str:
        return self.code
