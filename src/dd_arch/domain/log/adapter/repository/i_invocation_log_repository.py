from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Mapping

from dd_arch.domain.log.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.types.common.page_result import PageResult


class IInvocationLogRepository(ABC):
    @abstractmethod
    def add(self, log: InvocationLogEntity) -> InvocationLogEntity:
        raise NotImplementedError

    @abstractmethod
    def add_many(self, logs: list[InvocationLogEntity]) -> None:
        raise NotImplementedError

    @abstractmethod
    def list(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        size: int,
    ) -> PageResult[InvocationLogEntity]:
        raise NotImplementedError

    @abstractmethod
    def get(self, id: int) -> InvocationLogEntity | None:
        raise NotImplementedError

    @abstractmethod
    def stats(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def delete_before(self, dt: datetime) -> int:
        raise NotImplementedError
