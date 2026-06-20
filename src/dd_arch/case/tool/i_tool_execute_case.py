from abc import ABC, abstractmethod

from dd_arch.domain.tooldef.model.entity.tool_execute_command_entity import (
    ToolExecuteCommandEntity,
)


class IToolExecuteCase(ABC):
    """执行工具的case编排接口"""
    @abstractmethod
    async def execute(self, cmd: ToolExecuteCommandEntity) -> str:
        raise NotImplementedError
