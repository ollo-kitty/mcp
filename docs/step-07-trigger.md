# Step 07 · trigger 触发层（http 控制器 + mcp 协议）

对应 [progress.md](progress.md) 第 07 步。参见 [spec.md](spec.md)「接口契约」「trigger」。

## 目标
提供两个入站适配器：REST 管理 API（供前端）与 MCP 协议端点（供 AI 客户端）。两者只做接收/路由/响应，调用 case。

## 产出文件
### trigger/http/（FastAPI APIRouter，**所有响应用 `Response<T>` 信封包装**：`{code,info,data}`）
- `tool_definition_controller.py`（下列均为 `data` 内容；成功 code `"0000"`）：
  - `GET /api/status` → `data` = `ServerStatusResponseDTO`
  - `GET /api/tools` → `data` = `ToolDefinitionResponseDTO[]`（全部，含 DRAFT/DISABLED）
  - `GET /api/tools/{name}` → `data` = `ToolDefinitionResponseDTO`；不存在 → `fail` + 404
  - `POST /api/tools`（body=`ToolDefinitionRequestDTO`: name/description/code/is_async/tags/parameters[]）→ 创建；编译失败 → `fail(COMPILE_ERROR)`
  - `PUT /api/tools/{name}` → 更新；`DELETE /api/tools/{name}` → 删除
  - `POST /api/tools/{name}/enable` / `.../disable` → `data` = `{success:true}`；不存在 → 404
  - `POST /api/tools/test`（body=`ToolTestRequestDTO` 含 `definition`）→ **草稿试跑**（不读/写库）→ `data` = `ToolTestResultResponseDTO`
  - `POST /api/tools/{name}/test`（body=`ToolTestRequestDTO` 仅 arguments）→ **已存工具试跑**（绕过 ENABLED）→ `data` = `ToolTestResultResponseDTO`
  - `GET /api/tools/{name}/config` / `PUT /api/tools/{name}/config` → `data` = 运行时 KV 配置
- `log_controller.py`：
  - `GET /api/logs?tool_name&status&page&page_size` → `data` = `{items,total,page,page_size}`
  - `GET /api/logs/stats` → `data` = stats；`GET /api/logs/{id}` → `data` = `CallLogResponseDTO`；`DELETE /api/logs?before=ISO` → `data` = `{deleted_count}`

### trigger/mcp/
- `mcp_server_trigger.py`：`build_mcp_server(tool_def_case, execute_case)->Server("mcp-tools")`：
  - `@server.list_tools()` → `tool_def_case.list()` 取 ENABLED 工具，用 `to_input_schema()` 映射为 `mcp.types.Tool`（DRAFT/DISABLED 不出现）。
  - `@server.call_tool()` → `await execute_case.execute(ToolExecuteCommandEntity(name, args, trace_id))` → `[TextContent(type="text", text=result)]`。
  - `build_streamable_http_asgi(server)` → `StreamableHTTPSessionManager` + ASGI 包装（暴露 session_manager 供 app 挂载/lifespan）。

## 关键点
- trigger 只 import `case` 接口 + `api/dto` + `types`；不含业务逻辑。
- HTTP 控制器统一用 `Response.ok(data)` 包装；内部 `PageResult` 在边界转成 `{items,total,page,page_size}` 放入 `data`。错误用 `Response.fail(code, info)`。
- `trace_id` 在 trigger 生成并贯穿（写入 contextvar）。

## 前置依赖
Step 06（case 接口）。

## 完成判据 (DoD)
- 启动后 `curl` 各 `/api/*` 返回 `Response<T>` 信封（`{code:"0000",info,data}`）；MCP handler 可被 Inspector 调用。
