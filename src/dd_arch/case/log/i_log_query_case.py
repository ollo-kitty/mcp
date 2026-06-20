from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Mapping

from dd_arch.api.dto.call_log_response_dto import CallLogResponseDTO
from dd_arch.api.dto.log_page_response_dto import LogPageResponseDTO
from dd_arch.api.dto.log_stats_response_dto import LogStatsResponseDTO


class ILogQueryCase(ABC):
    @abstractmethod
    async def list_logs(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        page_size: int,
    ) -> LogPageResponseDTO:
        raise NotImplementedError

    @abstractmethod
    async def get_log(self, id: int) -> CallLogResponseDTO | None:
        raise NotImplementedError

    @abstractmethod
    async def stats(self) -> LogStatsResponseDTO:
        raise NotImplementedError

    @abstractmethod
    async def clear_before(self, dt: datetime) -> dict[str, int]:
        raise NotImplementedError
