import anyio
import uvicorn

from dd_arch.app.config.fastapi import create_fastapi_app
from dd_arch.app.config.mcp import run_mcp_stdio
from dd_arch.app.config.settings import get_config, load_config
from dd_arch.app.container import build_context


def main() -> None:
    config = load_config()
    context = build_context(config)
    if get_config(config, "mcp", "transport", "streamable-http") == "stdio":
        anyio.run(run_mcp_stdio, context)
        return
    uvicorn.run(
        create_fastapi_app(context),
        host=get_config(config, "server", "host", "127.0.0.1"),
        port=get_config(config, "server", "port", 8003),
    )


if __name__ == "__main__":
    main()
