from abc import ABC, abstractmethod
from typing import Any, Mapping

from dd_arch.domain.tool.model.entity import ToolEntity


class IToolDispatch(ABC):
    """Tool dispatch service interface."""

    @abstractmethod
    def create(self, tool: ToolEntity) -> ToolEntity:
        """Create a tool entity."""

    @abstractmethod
    def update(self, name: str, tool: ToolEntity) -> ToolEntity:
        """Update an existing tool entity."""

    @abstractmethod
    def delete(self, name: str) -> dict[str, bool]:
        """Delete a tool by name."""

    @abstractmethod
    def enable(self, name: str) -> dict[str, bool]:
        """Enable a tool by name."""

    @abstractmethod
    def disable(self, name: str) -> dict[str, bool]:
        """Disable a tool by name."""

    @abstractmethod
    def status(self) -> dict[str, int]:
        """Return tool count status."""

    @abstractmethod
    def test(
        self,
        tool: ToolEntity,
        arguments: Mapping[str, Any] | None = None,
    ) -> str:
        """Test a tool entity without persisting it."""

    @abstractmethod
    def test_existing(
        self,
        name: str,
        arguments: Mapping[str, Any] | None = None,
    ) -> str:
        """Test an existing tool by name."""

    @abstractmethod
    def execute(
        self,
        name: str,
        arguments: Mapping[str, Any] | None = None,
    ) -> str:
        """通过tool name 和 arguments 执行命令."""
