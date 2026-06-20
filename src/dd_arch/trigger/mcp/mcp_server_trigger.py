from typing import Any
from uuid import uuid4

from mcp.server import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.types import TextContent, Tool
from starlette.types import Receive, Scope, Send

from dd_arch.case.tool.i_tool_definition_case import IToolDefinitionCase
from dd_arch.case.tool.i_tool_execute_case import IToolExecuteCase
from dd_arch.domain.tooldef.model.entity.tool_execute_command_entity import (
    ToolExecuteCommandEntity,
)


def build_mcp_server(
    definition_case: IToolDefinitionCase,
    execute_case: IToolExecuteCase,
) -> Server:
    server = Server("mcp-tools")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        definitions = await definition_case.list()
        return [
            Tool(
                name=definition.name,
                description=definition.description,
                inputSchema=definition.input_schema,
            )
            for definition in definitions
            if definition.status == "enabled"
        ]

    @server.call_tool()
    async def call_tool(
        name: str,
        arguments: dict[str, Any] | None,
    ) -> list[TextContent]:
        result = await execute_case.execute(
            ToolExecuteCommandEntity.of(
                name=name,
                arguments=arguments or {},
                trace_id=uuid4().hex,
            )
        )
        return [TextContent(type="text", text=result)]

    return server


class StreamableHttpAsgiApp:
    def __init__(
        self,
        server: Server,
        *,
        json_response: bool = False,
        stateless: bool = False,
    ) -> None:
        self.session_manager = StreamableHTTPSessionManager(
            server,
            json_response=json_response,
            stateless=stateless,
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        await self.session_manager.handle_request(scope, receive, send)


def build_streamable_http_asgi(
    server: Server,
    *,
    json_response: bool = False,
    stateless: bool = False,
) -> StreamableHttpAsgiApp:
    return StreamableHttpAsgiApp(
        server,
        json_response=json_response,
        stateless=stateless,
    )
