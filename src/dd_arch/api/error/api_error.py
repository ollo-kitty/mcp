from dd_arch.types.common.response import Response
from dd_arch.types.enums.error_code_enum import ErrorCodeEnum

INVALID_INPUT = ErrorCodeEnum.INVALID_INPUT.code
UPSTREAM_FAILURE = ErrorCodeEnum.UPSTREAM_FAILURE.code
INTERNAL_ERROR = ErrorCodeEnum.INTERNAL_ERROR.code
UNKNOWN_TOOL = ErrorCodeEnum.UNKNOWN_TOOL.code
TOOL_DISABLED = ErrorCodeEnum.TOOL_DISABLED.code
SERIALIZATION = ErrorCodeEnum.SERIALIZATION.code
COMPILE_ERROR = ErrorCodeEnum.COMPILE_ERROR.code
INVALID_DEFINITION = ErrorCodeEnum.INVALID_DEFINITION.code


def error_response(code: ErrorCodeEnum | str, info: str) -> Response[None]:
    return Response.fail(code, info)
