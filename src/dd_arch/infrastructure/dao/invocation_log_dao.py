from datetime import datetime
from typing import Any, Mapping

from sqlalchemy import case, delete, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dd_arch.infrastructure.dao.i_invocation_log_dao import IInvocationLogDao
from dd_arch.infrastructure.dao.po.invocation_log_po import InvocationLogPO


class InvocationLogDao(IInvocationLogDao):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, po: InvocationLogPO) -> InvocationLogPO:
        self._session.add(po)
        await self._session.flush()
        return po

    async def add_many(self, items: list[InvocationLogPO]) -> None:
        self._session.add_all(items)
        await self._session.flush()

    async def list(
        self,
        filters: Mapping[str, Any] | None,
        offset: int,
        limit: int,
    ) -> tuple[list[InvocationLogPO], int]:
        stmt = select(InvocationLogPO)
        count_stmt = select(func.count()).select_from(InvocationLogPO)
        conditions = []
        if filters:
            tool_name = filters.get("tool_name")
            status = filters.get("status")
            source = filters.get("source")
            if tool_name:
                conditions.append(InvocationLogPO.tool_name == tool_name)
            if status:
                conditions.append(InvocationLogPO.status == str(status))
            if source:
                conditions.append(InvocationLogPO.source == str(source))
        for condition in conditions:
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)
        total = await self._session.scalar(count_stmt)
        result = await self._session.execute(
            stmt.order_by(desc(InvocationLogPO.created_at), desc(InvocationLogPO.id))
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all()), int(total or 0)

    async def get(self, id: int) -> InvocationLogPO | None:
        return await self._session.get(InvocationLogPO, id)

    async def stats(self) -> dict[str, Any]:
        mcp_only = InvocationLogPO.source == "mcp"
        total_calls = await self._session.scalar(
            select(func.count()).select_from(InvocationLogPO).where(mcp_only)
        )
        error_count = await self._session.scalar(
            select(func.count())
            .select_from(InvocationLogPO)
            .where(mcp_only, InvocationLogPO.status == "error")
        )
        by_tool_result = await self._session.execute(
            select(
                InvocationLogPO.tool_name,
                func.count().label("calls"),
                func.sum(case((InvocationLogPO.status == "error", 1), else_=0)).label(
                    "errors"
                ),
            )
            .where(mcp_only)
            .group_by(InvocationLogPO.tool_name)
        )
        by_tool = {
            row.tool_name: {"calls": int(row.calls or 0), "errors": int(row.errors or 0)}
            for row in by_tool_result
        }
        return {
            "total_calls": int(total_calls or 0),
            "error_count": int(error_count or 0),
            "by_tool": by_tool,
        }

    async def delete_before(self, dt: datetime) -> int:
        result = await self._session.execute(
            delete(InvocationLogPO).where(InvocationLogPO.created_at < dt)
        )
        return int(result.rowcount or 0)
