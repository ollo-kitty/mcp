# Step 04 · infrastructure 基础设施层（实现 domain 接口）

对应 [progress.md](progress.md) 第 04 步。参见 [spec.md](spec.md)「各层职责」「Python 偏离表」。

## 目标
实现 domain 定义的仓储/端口接口，提供异步持久化、进程内缓存、事件总线、指标、异步批量日志写、HTTP 网关、配置与数据库会话。

## 产出文件
### config/
- `config/settings.py`：用 PyYAML 读取项目根 `application.yaml`（若存在 `application-local.yaml` 则深度合并覆盖），解析为 `Settings` 模型：`database.url/pool-size/max-overflow`、`server.host/port`、`mcp.http-path/frontend-dist`。不使用环境变量。
- `config/database.py`：`create_async_engine(url, pool_size, max_overflow, pool_pre_ping)`、`async_sessionmaker(AsyncSession, expire_on_commit=False)`、`Base`、`get_session()` 异步上下文、可选 `create_all()`。

### dao/po/（SQLAlchemy ORM，= PO，对应三表）
- `tool_definition_po.py`(`tool_definition`：含 code/is_async/tags_json/parameters_json/status)、`tool_config_po.py`(`tool_config`)、`invocation_log_po.py`(`tool_invocation_log`)。

### dao/（async SQLAlchemy 查询，接口 + 实现）
- `i_tool_definition_dao.py`+`tool_definition_dao.py`、`i_tool_config_dao.py`+`tool_config_dao.py`、`i_invocation_log_dao.py`+`invocation_log_dao.py`：CRUD/分页/统计/批量插入/`delete_before`，返回 PO。

### adapter/repository/（实现 domain 仓储接口 + cache-aside）
- `tool_definition_repository.py`：`ToolDefinitionRepository(IToolDefinitionRepository)`，内部 `TtlCache` + dao；`get/list_all/list_enabled/save/delete/exists`；读走缓存、写后失效；PO↔`ToolDefinitionAggregate` 转换（tags/parameters/status 的 JSON↔对象）。
- `tool_config_repository.py`：同式（缓存 + dao）。
- `invocation_log_repository.py`：`add/add_many/list/get/stats/delete_before`；`arguments_json=json.dumps`、`created_at` 输出 `isoformat(timespec="seconds")`、`source`('mcp'/'test')；PO↔`InvocationLogEntity`。`stats()` 默认只统计 `source='mcp'`（测试调用不污染指标）。

### adapter/port/（实现 domain 端口）
- `tool_executor_port.py`：见 [step-05-executor.md](step-05-executor.md)（exec 编译+缓存+分派）。本步可先建桩，Step 05 完成实现。
- `event_publisher_port.py`：`EventPublisherPort(IEventPublisherPort)`——**进程内 async 事件总线**：持有「注入的订阅者 callables」列表（组合根注入，infra 不 import case），`publish` 顺序 `await` 各订阅者并捕获异常隔离。
- `metrics_port.py`：`MetricsPort(IMetricsPort)`——`prometheus_client` 指标：`mcp_tool_calls_total{tool,status}`、`mcp_tool_duration_seconds`(直方图)、`mcp_tools_inflight`(gauge)。

### 其它
- `cache/ttl_cache.py`：进程内 `{key:(value, expire_ts)}` + `get/set/invalidate`（Redis 可替换的最小接口）。
- `logging/async_log_writer.py`：`asyncio.Queue` + 后台 worker，累积到 N 条或 T 毫秒批量 `add_many`；`start()/stop()`（stop 时 flush）。
- `gateway/http_gateway.py`：`httpx.AsyncClient` 封装（供需要远程调用的工具/演示）。
- `observability/tracing.py`：stdlib JSON 日志 formatter + `contextvar` `trace_id`。

## 关键点
- infra 只 import `domain` 接口与 `types`，**禁止 import `case`/`trigger`**。
- 事务由 case 层控制；repository 方法接收/使用注入的 `AsyncSession`（或 session 工厂）。

## 前置依赖
Step 03（接口）。可与 Step 05 并行。

## 完成判据 (DoD)
- 用 `aiosqlite` 内存库冒烟：三个 repository 能 CRUD；事件总线能发布并触发注入的订阅者；`AsyncLogWriter` 能批量落库。
