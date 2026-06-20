from dd_arch.types.enums.error_code_enum import ErrorCodeEnum


class ToolError(Exception):
    def __init__(
        self,
        error_code: ErrorCodeEnum,
        message: str | None = None,
        retryable: bool | None = None,
    ) -> None:
        self.error_code = error_code
        self.message = message or error_code.code
        self.retryable = error_code.retryable if retryable is None else retryable
        super().__init__(self.message)


class BizException(Exception):
    def __init__(self, error_code: ErrorCodeEnum, message: str | None = None) -> None:
        self.error_code = error_code
        self.message = message or error_code.code
        super().__init__(self.message)
