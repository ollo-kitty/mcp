# Step 06 · case 用例层（事务边界）+ 领域事件订阅者

对应 [progress.md](progress.md) 第 06 步。参见 [spec.md](spec.md)「case」「各层职责」。

## 目标
编排核心用例：工具定义的 CRUD/启停/测试运行、工具执行、日志查询；并实现领域事件的应用级订阅者。

## 产出文件
### case/tool/
- `i_tool_definition_case.py` + `impl/tool_definition_case_impl.py`：`ToolDefinitionCaseImpl`
  - `create(req)`：构造 `ToolDefinitionAggregate`→`validate()`→`async with session.begin()` 落库 + `IToolExecutorPort.compile` 验证可编译（失败 `COMPILE_ERROR` 回滚）；状态默认 DRAFT 或按 req。
  - `update(name, req)`：`update_code/update_params`→重新校验+编译→保存→`executor.invalidate(name)`+失效缓存。
  - `delete(name)`：删库 + `invalidate`。
  - `get(name)/list()`：→ `ToolDefinitionResponseDTO`（含 `to_input_schema()` 输出、config）。
  - `enable(name)/disable(name)`：改状态持久化 + 失效缓存；未注册 → 404。
  - `test_draft(req)`（草稿试跑，**核心调试能力**）：用 `req.definition`（编辑中、尚未保存的完整定义）构造临时 `ToolDefinitionAggregate`→`validate()`→`IToolExecutorPort.compile`（编译失败→结果 `ok=false, code=COMPILE_ERROR`，不抛 500）→ 执行一次 → 返回 `ToolTestResultResponseDTO`。**不读/不写工具表**，记一条 `source='test'` 调用日志。
  - `test_existing(name, args)`（已存工具试跑）：`IToolDefinitionRepository.get(name)`（无→`UNKNOWN_TOOL`）→ `get_or_compile` → 执行一次（**绕过 ENABLED 校验**，DRAFT/DISABLED 也能测）→ 返回结果，记 `source='test'` 日志。
  - 两者共用一个内部 `_run(agg, args)`：装配 `ctx`（如声明）、`coerce_arguments`、计时分派 `await callable`/`await asyncio.to_thread`、捕获异常→`ToolTestResultResponseDTO`。测试路径**直接落审计日志**（`source='test'`），不发 `ToolInvoked/FailedEvent`（避免污染 MCP 调用指标）。
  - `get_config/set_config`：运行时 KV 配置读写（写操作事务 + 失效缓存）。
- `i_tool_execute_case.py` + `impl/tool_execute_case_impl.py`：`ToolExecuteCaseImpl.execute(cmd: ToolExecuteCommandEntity)->str`：
  1. `IToolDefinitionRepository.get(name)`（经缓存），无 → `tool_error(UNKNOWN_TOOL)`；
  2. 非 ENABLED → 发 `ToolFailedEvent(TOOL_DISABLED)` 并返回信封；
  3. `IToolExecutorPort.get_or_compile(agg)` 取 `CompiledToolVO`；
  4. `wants_ctx` → 取 `IToolConfigRepository` 装配 `ToolContext(config, trace_id)`；
  5. `IToolDefinitionService.coerce_arguments` 矫正参数；
  6. 计时分派：`is_async`→`await callable(**kw)`；同步→`await asyncio.to_thread(callable, **kw)`；异常→`tool_error`；
  7. 发布 `ToolInvokedEvent` 或 `ToolFailedEvent`（**不直接写库**）；
  8. 返回结果串。

### case/log/
- `i_log_query_case.py` + `impl/log_query_case_impl.py`：`list_logs(filters,page)`、`get_log(id)`、`stats()`、`clear_before(dt)`。

### case/event/（领域事件订阅者，应用级）
- `audit_log_event_handler.py`：监听 `ToolInvokedEvent`/`ToolFailedEvent` → 构造 `InvocationLogEntity` → `AsyncLogWriter.enqueue`（异步批量落库）。
- `metrics_event_handler.py`：监听事件 → `IMetricsPort.record_invocation(...)`。

## 关键点
- case 只依赖 `domain` 接口、`types`、`api/dto`；**禁止 import `infrastructure` 实现**（实现由组合根注入）。
- 事务边界在 case（工具 CRUD/配置写）；执行用例本身不包 DB 事务（日志走异步队列，定义/配置走缓存）。
- 订阅者由 Step 08 组合根注入事件总线（保持 infra 不 import case）。

## 前置依赖
Step 03（domain 接口）、05（executor 端口）。逻辑上需要 04 的实现，但通过接口解耦。

## 完成判据 (DoD)
- 单测（sqlite + 真实 executor）：创建工具→编译校验→enable→MCP 可见；调用 ENABLED 工具发 `ToolInvokedEvent` 并经订阅者入队；调用 DISABLED 发 `ToolFailedEvent`；坏代码 create 返回 `COMPILE_ERROR` 且未落库；async/sync 工具都能分派；`test_draft` 不创建持久工具且坏代码返回 `ok=false`；`test_existing` 对 DISABLED 工具仍能执行（绕过 ENABLED）。
