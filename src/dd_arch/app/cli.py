import anyio
import click
import uvicorn
from mcp.server.stdio import stdio_server

from dd_arch.app.application import build_container, create_app
from dd_arch.infrastructure.config import load_settings


@click.command()
@click.option(
    "--transport",
    type=click.Choice(["stdio", "streamable-http"]),
    default="streamable-http",
    show_default=True,
)
@click.option("--host", default=None, help="HTTP bind host.")
@click.option("--port", default=None, type=int, help="HTTP bind port.")
@click.option("--http-path", default=None, help="MCP HTTP path.")
def main(
    transport: str,
    host: str | None,
    port: int | None,
    http_path: str | None,
) -> None:
    settings = load_settings()
    if host is not None:
        settings.server.host = host
    if port is not None:
        settings.server.port = port
    if http_path is not None:
        settings.mcp.http_path = http_path

    if transport == "streamable-http":
        uvicorn.run(
            create_app(settings),
            host=settings.server.host,
            port=settings.server.port,
        )
        return

    anyio.run(_run_stdio, settings)


async def _run_stdio(settings) -> None:
    container = build_container(settings)
    await container.log_writer.start()
    try:
        async with stdio_server() as (read_stream, write_stream):
            await container.mcp_server.run(
                read_stream,
                write_stream,
                container.mcp_server.create_initialization_options(),
            )
    finally:
        await container.log_writer.stop()
        await container.engine.dispose()
