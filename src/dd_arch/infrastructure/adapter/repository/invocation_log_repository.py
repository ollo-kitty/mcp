import json
from datetime import datetime
from typing import Any, Mapping

from dd_arch.domain.invocation.adapter.repository.i_invocation_log_repository import (
    IInvocationLogRepository,
)
from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.model.valobj.invocation_status_enum_vo import (
    InvocationStatusEnumVO,
)
from dd_arch.infrastructure.dao.i_invocation_log_dao import IInvocationLogDao
from dd_arch.infrastructure.dao.po.invocation_log_po import InvocationLogPO
from dd_arch.types.common.page_result import PageResult


class InvocationLogRepository(IInvocationLogRepository):
    def __init__(self, dao: IInvocationLogDao) -> None:
        self._dao = dao

    async def add(self, log: InvocationLogEntity) -> InvocationLogEntity:
        po = await self._dao.add(self._to_po(log))
        return self._to_entity(po)

    async def add_many(self, logs: list[InvocationLogEntity]) -> None:
        if not logs:
            return
        await self._dao.add_many([self._to_po(log) for log in logs])

    async def list(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        size: int,
    ) -> PageResult[InvocationLogEntity]:
        page = max(page, 1)
        size = max(size, 1)
        items, total = await self._dao.list(filters, offset=(page - 1) * size, limit=size)
        return PageResult(
            items=[self._to_entity(po) for po in items],
            total=total,
            page=page,
            page_size=size,
        )

    async def get(self, id: int) -> InvocationLogEntity | None:
        po = await self._dao.get(id)
        return None if po is None else self._to_entity(po)

    async def stats(self) -> dict[str, Any]:
        return await self._dao.stats()

    async def delete_before(self, dt: datetime) -> int:
        return await self._dao.delete_before(dt)

    @staticmethod
    def _to_entity(po: InvocationLogPO) -> InvocationLogEntity:
        return InvocationLogEntity.record(
            id=po.id,
            tool_name=po.tool_name,
            arguments=json.loads(po.arguments_json or "{}"),
            result_summary=po.result_summary,
            status=InvocationStatusEnumVO(po.status),
            error_message=po.error_message,
            duration_ms=po.duration_ms,
            source=po.source,
            created_at=po.created_at,
        )

    @staticmethod
    def _to_po(entity: InvocationLogEntity) -> InvocationLogPO:
        return InvocationLogPO(
            id=entity.id,
            tool_name=entity.tool_name,
            arguments_json=json.dumps(entity.arguments, ensure_ascii=False),
            result_summary=entity.result_summary,
            status=entity.status.value,
            error_message=entity.error_message,
            duration_ms=entity.duration_ms,
            source=entity.source,
            created_at=entity.created_at,
        )
