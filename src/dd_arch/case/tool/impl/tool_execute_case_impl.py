import time
from typing import Any

from dd_arch.case.tool.i_tool_execute_case import IToolExecuteCase
from dd_arch.case.tool.tool_dispatch import dispatch, stringify_result
from dd_arch.domain.invocation.adapter.port.i_event_publisher_port import (
    IEventPublisherPort,
)
from dd_arch.domain.invocation.model.event.tool_failed_event import ToolFailedEvent
from dd_arch.domain.invocation.model.event.tool_invoked_event import ToolInvokedEvent
from dd_arch.domain.tooldef.adapter.port.i_tool_executor_port import IToolExecutorPort
from dd_arch.domain.tooldef.adapter.repository.i_tool_definition_repository import (
    IToolDefinitionRepository,
)
from dd_arch.domain.tooldef.model.entity.tool_execute_command_entity import (
    ToolExecuteCommandEntity,
)
from dd_arch.domain.tooldef.model.valobj.tool_context_vo import ToolContext
from dd_arch.domain.tooldef.service.i_tool_definition_service import (
    IToolDefinitionService,
)
from dd_arch.types.common.response import Response
from dd_arch.types.enums.error_code_enum import ErrorCodeEnum
from dd_arch.types.exception.tool_exception import ToolError


class ToolExecuteCaseImpl(IToolExecuteCase):
    """工具执行的编排"""
    def __init__(
        self,
        tool_definition_repository: IToolDefinitionRepository,
        tool_executor: IToolExecutorPort,
        tool_definition_service: IToolDefinitionService,
        event_publisher: IEventPublisherPort,
    ) -> None:
        """init初始化注入"""
        # tooldef：仓储服务
        self._tool_definition_repository = tool_definition_repository
        # 工具编译：编译成可执行代码
        self._tool_executor = tool_executor
        # tooldef：领域服务
        self._tool_definition_service = tool_definition_service
        # event事件
        self._event_publisher = event_publisher

    async def execute(self, cmd: ToolExecuteCommandEntity) -> str:
        aggregate = await self._tool_definition_repository.get(cmd.name)
        if aggregate is None:
            return await self._fail(
                cmd, ErrorCodeEnum.UNKNOWN_TOOL, f"unknown tool: {cmd.name}", 0
            )
        if not aggregate.is_enabled():
            return await self._fail(
                cmd, ErrorCodeEnum.TOOL_DISABLED, f"tool disabled: {cmd.name}", 0
            )

        started = time.perf_counter()
        try:
            compiled = await self._tool_executor.get_or_compile(aggregate)
            kwargs = self._tool_definition_service.coerce_arguments(
                aggregate.parameters, cmd.arguments
            )
            if compiled.wants_ctx:
                kwargs["ctx"] = ToolContext(
                    config=dict(aggregate.config),
                    trace_id=cmd.trace_id,
                )
            result = await dispatch(compiled, kwargs)
        except ToolError as exc:
            return await self._fail(
                cmd, exc.error_code, exc.message, self._duration_ms(started)
            )
        except Exception as exc:  # noqa: BLE001 - tool code may raise anything
            return await self._fail(
                cmd, ErrorCodeEnum.INTERNAL_ERROR, str(exc), self._duration_ms(started)
            )

        duration_ms = self._duration_ms(started)
        result_text = stringify_result(result)
        await self._event_publisher.publish(
            ToolInvokedEvent.of(
                tool_name=cmd.name,
                arguments=cmd.arguments,
                result_summary=result_text[:512],
                duration_ms=duration_ms,
                trace_id=cmd.trace_id,
            )
        )
        return result_text

    async def _fail(
        self,
        cmd: ToolExecuteCommandEntity,
        code: ErrorCodeEnum | str,
        message: str,
        duration_ms: int,
    ) -> str:
        await self._event_publisher.publish(
            ToolFailedEvent.of(
                tool_name=cmd.name,
                arguments=cmd.arguments,
                error_message=message,
                code=code,
                duration_ms=duration_ms,
                trace_id=cmd.trace_id,
            )
        )
        return Response.fail(code, message).model_dump_json()

    @staticmethod
    def _duration_ms(started: float) -> int:
        return int((time.perf_counter() - started) * 1000)
