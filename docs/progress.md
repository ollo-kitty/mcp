# 执行进度总览 (PROGRESS)

> 本文是 [spec.md](spec.md) 的**执行总览与进度跟踪**。每一步对应 `specs/` 下一个独立说明文件。
> 状态图例：⬜ 未开始 ｜ 🟡 进行中 ｜ ✅ 已完成 ｜ ⛔ 阻塞

## 当前进度

**当前步骤：** 需求重塑已落地完成 —— 工具由「静态 `@tool` 文件」改为「Web 端编写、DB 存储的动态工具（运行时 exec 编译执行）」。受影响的 03–09 全部按新设计重做完毕。
**下一步：** 无（本期范围全部完成）。如需扩展见 spec「非目标 / 预留扩展点」（沙箱、鉴权、限流等）。
**说明：** 旧 `registry/`+`tools/` 静态注册与 `domain/tool`(tool_state) 已删除；新增 `domain/tooldef` 子域 + infra `ToolExecutorPort`。types/api 增量加了 `COMPILE_ERROR`/`INVALID_DEFINITION` 与工具定义/参数/测试 DTO。

## 步骤清单

| # | 步骤 | 说明文件 | 产出（层） | 状态 |
|---|------|---------|-----------|------|
| 01 | 项目脚手架与基础配置 | [specs/step-01-scaffold.md](step-01-scaffold.md) | pyproject / 包骨架 / init.sql / application.yaml | ✅ |
| 02 | types + api/dto 层 | [specs/step-02-types-api.md](step-02-types-api.md) | `types/`、`api/`（工具定义 DTO） | ✅ |
| 03 | domain 领域层 | [specs/step-03-domain.md](step-03-domain.md) | `domain/tooldef`、`domain/invocation` | ✅ |
| 04 | infrastructure 基础设施层 | [specs/step-04-infrastructure.md](step-04-infrastructure.md) | `infrastructure/*`（含 executor） | ✅ |
| 05 | ToolExecutorPort 代码执行器 | [specs/step-05-executor.md](step-05-executor.md) | `adapter/port/tool_executor_port`、schema 生成 | ✅ |
| 06 | case 用例层 + 事件订阅者 | [specs/step-06-case.md](step-06-case.md) | `case/*`（工具 CRUD + 执行） | ✅ |
| 07 | trigger 触发层（http + mcp） | [specs/step-07-trigger.md](step-07-trigger.md) | `trigger/*` | ✅ |
| 08 | app 启动层（组合根 + FastAPI + CLI） | [specs/step-08-app.md](step-08-app.md) | `app/*` | ✅ |
| 09 | 前端工具编辑器 + 文档/测试 | [specs/step-09-frontend-docs.md](step-09-frontend-docs.md) | `frontend/`、README、tests | ✅ |

## 依赖关系
- 构建顺序「由内而外」：01 → 02 → 03 →（04、05 可并行）→ 06 → 07 → 08 → 09。
- 03 domain 不依赖任何其它层；04/05/06/07 依赖 03 的接口；08 依赖全部；09 依赖 07/08 的 `/api`。

## 验收总纲（端到端）
1. `python -m dd_arch --transport streamable-http --port 8003` 启动并建表。
2. Web 创建工具：表单填代码+参数+异步+tags → **草稿试跑调试**（`POST /api/tools/test`）→ 保存（编译校验）→ enable。
3. 真异步证明：DB 里建 `async def handler` + `await asyncio.sleep(1)` 工具，并发 50 次总耗时≈1s。
4. MCP 协议：Inspector `tools/list`（只见 ENABLED）/ `tools/call` 正常。
5. 管理+缓存+事件：disable 后缓存失效、回 `TOOL_DISABLED`、日志异步落库、stats 正确；坏代码 create→`COMPILE_ERROR` 不落库。
6. 每工具配置：注册/更新工具时随 `config` 保存，工具内经 `ctx` 可读。
7. 可观测：`/metrics` 有指标、日志含 `trace_id`。
8. `pytest-asyncio` + `aiosqlite` 单测通过（含 domain 不依赖 infra 的校验）。

## 变更记录
- 2026/06/19 — Step 01–09 旧设计实现完成（基于 `registry/`+`tools/` 静态工具）。
- **2026/06/19 — 需求重塑**：工具改为「Web 端编写、DB 存储的动态工具」，运行时进程内 `exec` 编译执行（确认采用最简 RCE 模型，仅限受信任环境）；UI 配置参数为准生成 JSON Schema；移除静态 `registry/`+`tools/`，引入 domain `tooldef` 子域（`ToolDefinitionAggregate`/`IToolExecutorPort`）+ infra `ToolExecutorPort`。已更新 `spec.md` 与全部 `specs/step-*.md`（step-05 重命名为 `step-05-executor.md`）。受影响步骤(03–09)状态置 🟡 待重做，types/api(01/02) 增量调整。
  - 待办重做顺序：03 domain `tooldef` → 04 repository/dao 改 `tool_definition` → 05 新 `ToolExecutorPort` + schema 生成 → 06 工具 CRUD/执行 case → 07 CRUD 端点 → 08 去掉 tools 自动发现+预编译预热 → 09 工具编辑器前端。
- **2026/06/19 — 重塑实现完成**：03–09 全部按新设计落地，全部步骤标记 ✅。
  - types/api：加 `COMPILE_ERROR`/`INVALID_DEFINITION`；新增 `tool_parameter_dto`/`tool_definition_request_dto`/`tool_definition_response_dto`/`tool_test_request_dto`/`tool_test_result_response_dto`，删除 `tool_info_response_dto`。
  - domain：删除 `domain/tool`(tool_state)，新增 `domain/tooldef`（`ToolDefinitionAggregate`/参数与状态/编译产物 VO/`ToolContext`、仓储与执行器端口接口、`IToolDefinitionService`+impl 的 schema 生成与参数矫正）；`InvocationLogEntity` 加 `source` 字段。
  - infra：PO/DAO/repository 由 `tool_state` 改 `tool_definition`（含 cache-aside）；`tool_invocation_log` 加 `source` 列、`stats()` 仅统计 `source='mcp'`；新增 `ToolExecutorPort`（exec 编译 + sha256 缓存 + 按名失效 + async/sync 分派）。
  - case：新增 `ToolDefinitionCaseImpl`（CRUD/启停/草稿与已存试跑）与重写 `ToolExecuteCaseImpl`（定义仓储→编译→分派→事件）；删除旧 `ToolManageCaseImpl`；共享 `tool_dispatch`。
  - trigger：`tool_definition_controller`（CRUD/启停/测试）替换旧 `tool_controller`；MCP `list_tools` 只列 ENABLED。
  - app：组合根改注入新仓储/执行器/cases，移除 `discover_tools` 与 `registry/`+`tools/` 目录。
  - frontend：新增 `ToolEditorView`（代码框+参数表单+异步/tags+测试运行面板），`tools.ts` 增 CRUD/试跑，`types`/router/store/views 适配工具定义模型与 DRAFT/ENABLED/DISABLED 状态。
  - 测试：删除旧 `test_step09_cases.py`，新增 `tests/conftest.py`/`test_executor.py`/`test_tool_lifecycle.py`；`pyproject.toml` 加 pytest-asyncio auto 模式。`pytest` 17 项全绿、`npm run build` 通过、ASGI 端到端冒烟通过。
