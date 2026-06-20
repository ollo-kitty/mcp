import json
from datetime import datetime
from typing import Any, Mapping

from dd_arch.api.dto.call_log_response_dto import CallLogResponseDTO
from dd_arch.api.dto.log_page_response_dto import LogPageResponseDTO
from dd_arch.api.dto.log_stats_response_dto import (
    LogStatsResponseDTO,
    ToolLogStatsResponseDTO,
)
from dd_arch.case.log.i_log_query_case import ILogQueryCase
from dd_arch.domain.invocation.adapter.repository.i_invocation_log_repository import (
    IInvocationLogRepository,
)
from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.service.i_invocation_service import IInvocationService


class LogQueryCaseImpl(ILogQueryCase):
    def __init__(
        self,
        invocation_log_repository: IInvocationLogRepository,
        invocation_service: IInvocationService,
    ) -> None:
        self._invocation_log_repository = invocation_log_repository
        self._invocation_service = invocation_service

    async def list_logs(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        page_size: int,
    ) -> LogPageResponseDTO:
        result = await self._invocation_log_repository.list(filters, page, page_size)
        return LogPageResponseDTO(
            items=[self._to_dto(item) for item in result.items],
            total=result.total,
            page=result.page,
            page_size=result.page_size,
        )

    async def get_log(self, id: int) -> CallLogResponseDTO | None:
        log = await self._invocation_log_repository.get(id)
        return None if log is None else self._to_dto(log)

    async def stats(self) -> LogStatsResponseDTO:
        normalized = await self._invocation_service.normalize_stats(
            await self._invocation_log_repository.stats()
        )
        return LogStatsResponseDTO(
            total_calls=normalized["total_calls"],
            error_count=normalized["error_count"],
            error_rate=normalized["error_rate"],
            by_tool={
                name: ToolLogStatsResponseDTO(
                    calls=int(values.get("calls", 0)),
                    errors=int(values.get("errors", 0)),
                )
                for name, values in normalized["by_tool"].items()
            },
        )

    async def clear_before(self, dt: datetime) -> dict[str, int]:
        return {"deleted_count": await self._invocation_log_repository.delete_before(dt)}

    @staticmethod
    def _to_dto(log: InvocationLogEntity) -> CallLogResponseDTO:
        return CallLogResponseDTO(
            id=log.id or 0,
            tool_name=log.tool_name,
            arguments=json.dumps(log.arguments, ensure_ascii=False),
            result_summary=log.result_summary,
            status=log.status.value,
            error_message=log.error_message,
            duration_ms=log.duration_ms,
            created_at=log.created_at.isoformat(timespec="seconds"),
        )
