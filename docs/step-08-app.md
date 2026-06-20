# Step 08 · app 启动层（组合根 + FastAPI + CLI）

对应 [progress.md](progress.md) 第 08 步。参见 [spec.md](spec.md)「app」「各层职责」。

## 目标
组合根装配所有依赖（DI），创建 FastAPI 应用，挂载 MCP/REST/metrics/前端，管理生命周期与 CLI。

## 产出文件
- `app/application.py`：
  - **组合根 DI**：建 async engine/session 工厂 → dao → repository（注入 TtlCache）→ `ToolExecutorPort`(注入 TtlCache) / MetricsPort / EventPublisherPort → domain service → case（注入接口实现）。
  - **注入事件订阅者**：把 `AuditLogEventHandler`/`MetricsEventHandler` 注册进 `EventPublisherPort`（组合根知晓全部，infra 仍不 import case）。
  - **不做工具自动发现**：工具全部来自 DB（`tool_definition` 表），由 Web 端创建。可选启动时做一次"全部 ENABLED 工具预编译"以预热缓存。
  - **create_app()**：`FastAPI(lifespan=...)`；`lifespan` 内：（可选 `create_all`）→ 启动 `AsyncLogWriter` →（可选预热编译）→ `async with session_manager.run(): yield` → 关停 flush 日志。
  - **挂载顺序**：`include_router`(/api 控制器) → `mount("/mcp", mcp_asgi)` → `mount("/metrics")` → `StaticFiles(frontend_dist, html=True)` + SPA 回退。
- `app/cli.py`：`click` CLI `main`：`--transport[stdio|streamable-http]`、`--host`、`--port`(默认 8003)、`--http-path`(默认 /mcp)；streamable-http 用 uvicorn 跑 `create_app()`；stdio 直接 `server.run`。
- `src/dd_arch/__main__.py`：`from .app.cli import main`。

## 关键点
- **MCP 挂载坑**：`FastAPI(lifespan=mcp 共享生命周期)`，否则 session manager task group 未初始化报错。
- 组合根是唯一「知道所有层」的地方；其它层只依赖接口。

## 前置依赖
Step 03–07 全部。

## 完成判据 (DoD)
- `python -m dd_arch --transport streamable-http --port 8003` 启动成功；`/api/*`、`/mcp`、`/metrics` 均可访问；端到端打通。
