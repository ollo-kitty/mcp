from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from dd_arch.case.event import AuditLogEventHandler
from dd_arch.case.log import LogQueryCaseImpl
from dd_arch.case.tool import ToolDefinitionCaseImpl, ToolExecuteCaseImpl
from dd_arch.case.transaction import ITransactionProvider
from dd_arch.domain.invocation.model.entity.invocation_log_entity import (
    InvocationLogEntity,
)
from dd_arch.domain.invocation.service.impl.invocation_service_impl import (
    InvocationServiceImpl,
)
from dd_arch.domain.tooldef.model.aggregate.tool_definition_aggregate import (
    ToolDefinitionAggregate,
)
from dd_arch.domain.tooldef.service.impl.tool_definition_service_impl import (
    ToolDefinitionServiceImpl,
)
from dd_arch.infrastructure.adapter.port import (
    EventPublisherPort,
    ToolExecutorPort,
)
from dd_arch.infrastructure.adapter.repository import (
    InvocationLogRepository,
    ToolDefinitionRepository,
)
from dd_arch.infrastructure.cache import TtlCache
from dd_arch.infrastructure.config import (
    Settings,
    create_all,
    create_engine,
    create_session_factory,
    load_settings,
)
from dd_arch.infrastructure.dao import (
    InvocationLogDao,
    ToolDefinitionDao,
)
from dd_arch.infrastructure.logging import AsyncLogWriter
from dd_arch.trigger.http import build_log_router, build_tool_router
from dd_arch.trigger.mcp import build_mcp_server, build_streamable_http_asgi
from dd_arch.types.common.page_result import PageResult


class SessionContext:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: ContextVar[AsyncSession | None] = ContextVar(
            "dd_arch_session",
            default=None,
        )

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        current = self._session.get()
        if current is not None:
            yield current
            return
        async with self._session_factory() as session:
            token = self._session.set(session)
            try:
                yield session
            finally:
                self._session.reset(token)


class SessionTransactionProvider(ITransactionProvider):
    def __init__(self, context: SessionContext) -> None:
        self._context = context

    @asynccontextmanager
    async def begin(self) -> AsyncIterator[None]:
        async with self._context.session() as session:
            async with session.begin():
                yield


class SessionToolDefinitionRepository:
    """Session-scoped wrapper so the repository participates in the case transaction."""

    def __init__(
        self,
        context: SessionContext,
        cache: TtlCache[ToolDefinitionAggregate],
    ) -> None:
        self._context = context
        self._cache = cache

    def _repo(self, session: AsyncSession) -> ToolDefinitionRepository:
        return ToolDefinitionRepository(ToolDefinitionDao(session), self._cache)

    async def get(self, name: str) -> ToolDefinitionAggregate | None:
        async with self._context.session() as session:
            return await self._repo(session).get(name)

    async def list_all(self) -> list[ToolDefinitionAggregate]:
        async with self._context.session() as session:
            return await self._repo(session).list_all()

    async def list_enabled(self) -> list[ToolDefinitionAggregate]:
        async with self._context.session() as session:
            return await self._repo(session).list_enabled()

    async def save(self, aggregate: ToolDefinitionAggregate) -> None:
        async with self._context.session() as session:
            await self._repo(session).save(aggregate)
            if not session.in_transaction():
                await session.commit()

    async def delete(self, name: str) -> None:
        async with self._context.session() as session:
            await self._repo(session).delete(name)
            if not session.in_transaction():
                await session.commit()

    async def exists(self, name: str) -> bool:
        async with self._context.session() as session:
            return await self._repo(session).exists(name)


class SessionInvocationLogRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def add(self, log: InvocationLogEntity) -> InvocationLogEntity:
        async with self._session_factory() as session:
            async with session.begin():
                return await InvocationLogRepository(InvocationLogDao(session)).add(log)

    async def add_many(self, logs: list[InvocationLogEntity]) -> None:
        async with self._session_factory() as session:
            async with session.begin():
                await InvocationLogRepository(InvocationLogDao(session)).add_many(logs)

    async def list(
        self,
        filters: Mapping[str, Any] | None,
        page: int,
        size: int,
    ) -> PageResult[InvocationLogEntity]:
        async with self._session_factory() as session:
            return await InvocationLogRepository(InvocationLogDao(session)).list(
                filters,
                page,
                size,
            )

    async def get(self, id: int) -> InvocationLogEntity | None:
        async with self._session_factory() as session:
            return await InvocationLogRepository(InvocationLogDao(session)).get(id)

    async def stats(self) -> dict[str, Any]:
        async with self._session_factory() as session:
            return await InvocationLogRepository(InvocationLogDao(session)).stats()

    async def delete_before(self, dt) -> int:
        async with self._session_factory() as session:
            async with session.begin():
                return await InvocationLogRepository(
                    InvocationLogDao(session)
                ).delete_before(dt)


@dataclass
class ApplicationContainer:
    settings: Settings
    engine: Any
    session_factory: async_sessionmaker[AsyncSession]
    log_writer: AsyncLogWriter
    mcp_server: Any
    tool_execute_case: ToolExecuteCaseImpl
    tool_definition_case: ToolDefinitionCaseImpl
    log_query_case: LogQueryCaseImpl


def build_container(settings: Settings) -> ApplicationContainer:
    engine = create_engine(
        settings.database.url,
        pool_size=settings.database.pool_size,
        max_overflow=settings.database.max_overflow,
    )
    session_factory = create_session_factory(engine)
    session_context = SessionContext(session_factory)

    definition_repository = SessionToolDefinitionRepository(
        session_context,
        TtlCache[ToolDefinitionAggregate](),
    )
    invocation_log_repository = SessionInvocationLogRepository(session_factory)

    tool_executor = ToolExecutorPort()
    definition_service = ToolDefinitionServiceImpl()
    invocation_service = InvocationServiceImpl()
    event_publisher = EventPublisherPort()
    log_writer = AsyncLogWriter(invocation_log_repository)

    event_publisher.subscribe(AuditLogEventHandler(invocation_service, log_writer))

    tool_execute_case = ToolExecuteCaseImpl(
        definition_repository,
        tool_executor,
        definition_service,
        event_publisher,
    )
    tool_definition_case = ToolDefinitionCaseImpl(
        definition_repository,
        tool_executor,
        definition_service,
        log_writer,
        SessionTransactionProvider(session_context),
    )
    log_query_case = LogQueryCaseImpl(invocation_log_repository, invocation_service)
    mcp_server = build_mcp_server(tool_definition_case, tool_execute_case)
    return ApplicationContainer(
        settings=settings,
        engine=engine,
        session_factory=session_factory,
        log_writer=log_writer,
        mcp_server=mcp_server,
        tool_execute_case=tool_execute_case,
        tool_definition_case=tool_definition_case,
        log_query_case=log_query_case,
    )


def create_app(
    settings: Settings | None = None,
    *,
    create_db: bool = True,
) -> FastAPI:
    settings = settings or load_settings()
    container = build_container(settings)
    mcp_server = container.mcp_server
    mcp_asgi = build_streamable_http_asgi(mcp_server)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if create_db:
            await create_all(container.engine)
        await container.log_writer.start()
        async with mcp_asgi.session_manager.run():
            try:
                yield
            finally:
                await container.log_writer.stop()
                await container.engine.dispose()

    app = FastAPI(lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = container.engine
    app.state.session_factory = container.session_factory
    app.state.mcp_server = mcp_server
    app.state.mcp_asgi = mcp_asgi

    app.include_router(build_tool_router(container.tool_definition_case))
    app.include_router(build_log_router(container.log_query_case))
    app.mount(settings.mcp.http_path, mcp_asgi)
    _mount_frontend(app, Path(settings.mcp.frontend_dist))
    return app


def _mount_frontend(app: FastAPI, frontend_dist: Path) -> None:
    if not frontend_dist.exists():
        return
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa_fallback(path: str):
        index = frontend_dist / "index.html"
        if index.exists():
            return FileResponse(index)
        return FileResponse(frontend_dist / path)


def app_factory() -> FastAPI:
    return create_app()
