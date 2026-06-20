from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Mapping

from dd_arch.infrastructure.dao.po.invocation_log_po import InvocationLogPO


class IInvocationLogDao(ABC):
    @abstractmethod
    async def add(self, po: InvocationLogPO) -> InvocationLogPO:
        raise NotImplementedError

    @abstractmethod
    async def add_many(self, items: list[InvocationLogPO]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def list(
        self,
        filters: Mapping[str, Any] | None,
        offset: int,
        limit: int,
    ) -> tuple[list[InvocationLogPO], int]:
        raise NotImplementedError

    @abstractmethod
    async def get(self, id: int) -> InvocationLogPO | None:
        raise NotImplementedError

    @abstractmethod
    async def stats(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def delete_before(self, dt: datetime) -> int:
        raise NotImplementedError
