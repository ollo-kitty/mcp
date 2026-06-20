import asyncio
from datetime import datetime

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from dd_arch.domain.log.service.impl.log_query_service_impl import (
    LogQueryServiceImpl,
)
from dd_arch.types.common.response import Response
from dd_arch.types.enums.error_code_enum import ErrorCodeEnum


def build_log_router(log_query_service: LogQueryServiceImpl) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["logs"])

    @router.get("/logs", response_model=None)
    async def list_logs(
        tool_name: str | None = None,
        status: str | None = None,
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1),
    ):
        filters = {
            key: value
            for key, value in {
                "tool_name": tool_name,
                "status": status,
            }.items()
            if value
        }
        return Response.ok(
            await asyncio.to_thread(log_query_service.list_logs, filters, page, page_size)
        )

    @router.get("/logs/stats", response_model=None)
    async def stats():
        return Response.ok(await asyncio.to_thread(log_query_service.stats))

    @router.get("/logs/{id}", response_model=None)
    async def get_log(id: int):
        log = await asyncio.to_thread(log_query_service.get_log, id)
        if log is None:
            return _not_found(f"unknown log: {id}")
        return Response.ok(log)

    @router.delete("/logs", response_model=None)
    async def clear_logs(before: str):
        try:
            before_dt = datetime.fromisoformat(before)
        except ValueError:
            return _bad_request("before must be an ISO datetime")
        return Response.ok(await asyncio.to_thread(log_query_service.clear_before, before_dt))

    return router


def _not_found(info: str) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content=Response.fail(ErrorCodeEnum.INVALID_INPUT, info).model_dump(mode="json"),
    )


def _bad_request(info: str) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content=Response.fail(ErrorCodeEnum.INVALID_INPUT, info).model_dump(mode="json"),
    )
