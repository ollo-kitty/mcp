from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Mapping

from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.types.common.page_result import PageResult


class IInvocationLogRepository(ABC):
    @abstractmethod
    async def add(self, log: InvocationLogEntity) -> InvocationLogEntity:
        raise NotImplementedError

    @abstractmethod
    async def add_many(self, logs: list[InvocationLogEntity]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        size: int,
    ) -> PageResult[InvocationLogEntity]:
        raise NotImplementedError

    @abstractmethod
    async def get(self, id: int) -> InvocationLogEntity | None:
        raise NotImplementedError

    @abstractmethod
    async def stats(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def delete_before(self, dt: datetime) -> int:
        raise NotImplementedError
