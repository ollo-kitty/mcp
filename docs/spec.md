# DDD 六边形架构 · Web 可编辑动态工具的高并发 MCP 平台（dd-arch）— 规格说明 (SPEC)

> 本文是项目的**权威规格**。以 `xfg-ddd-skills` 技能包的 5 层六边形架构为准（最大化贴合：I 前缀接口、CaseImpl、PO/VO/Entity 命名、`dao/`+`dao/po/`+`adapter/repository/` 三段持久化分层），用 Python(ABC) 落地。
> **核心特性**：用户在 Web 端编写 Python 方法实体、配置参数/是否异步/tags 等，保存入库后即成为可被 MCP 调用的动态工具（运行时编译执行）。叠加真异步 + 领域事件 + 可观测能力。
> 执行进度见 [progress.md](progress.md)；每步详细说明见 `specs/step-*.md`。

> ⚠️ **安全前提（RCE）**：本平台允许从 Web 提交并在服务器执行任意 Python 代码，本质是远程代码执行。已确认采用**进程内 exec（最简，完全 RCE）**，**仅适用于受信任的内网/单用户环境**。编辑类接口必须置于受信任网络或加鉴权后再对外。沙箱隔离列为预留扩展点（`IToolExecutorPort` 可替换为受限/子进程实现）。

## Context

同级 `../mcp-project` 是一个非 DDD、纯同步、工具写死在代码里的 MCP 服务器，**仅作参考**。目标用 `xfg-ddd-skills` 的 DDD 架构重做并升级为：**工具不再是代码文件，而是用户在 Web 端编写的、持久化在数据库中的动态实体**——填入 Python 方法体、配置入参/异步/tags，保存后由运行时编译成可调用对象并自动挂到 MCP 服务器。管理端复用现有 Vue 前端并新增工具编辑器；用官方 `mcp` SDK 提供真 MCP 协议。

## 已确认范围

| 维度 | 选择 |
|---|---|
| 架构规范 | **xfg-ddd-skills 5 层六边形**，最大化贴合（命名/分层/依赖规则照搬） |
| 工具模型 | **Web 端编写、DB 存储的动态工具**（代码串 + UI 配置的参数 schema + is_async + tags），运行时编译执行；移除静态 `@tool` 文件工具 |
| 代码执行 | **进程内 `exec` 编译执行**（完全 RCE，仅限受信任环境）；经 `IToolExecutorPort` 抽象，沙箱为预留扩展点 |
| 参数 schema | **UI 配置为准**：用户在表单配置参数（名/类型/必填/描述）→ 生成 JSON Schema；代码只是函数体 |
| 运行模型 | **全异步**（async SQLAlchemy 2.0 + aiomysql + 异步工具，真 `await`） |
| MCP 库 | 官方 `mcp` SDK（low-level `Server`） |
| Web/触发 | FastAPI（trigger/http） + MCP 协议（trigger/mcp） |
| 缓存 | **进程内 TTL 缓存**（编译后的可调用对象 + 工具元数据；保留可换 Redis 接口） |
| 高并发 | 工具元数据/编译产物缓存 + 审计日志异步批量落库 |
| 可观测 | Prometheus 指标 + 结构化 trace |
| 领域事件 | `ToolInvokedEvent`/`ToolFailedEvent`，经 `IEventPublisherPort` 发布 |
| 前端 | 复用现有 Vue + **新增工具编辑器**（代码框 + 参数配置表单 + 异步/tags 开关），`/api` 改用 `Response<T>` 信封 |

## skill 规范要点（严格遵循）
- **5 层 + 依赖方向**：`trigger → api → case → domain ← infrastructure`（+ `types` 通用类型，+ `app` 启动）。
- **domain 零基础设施依赖**，只定义接口；**infrastructure 实现 domain 接口**；**事务边界在 case 层**。
- **domain/{域}/** 内部固定：`adapter/{port,repository}` + `model/{aggregate,entity,valobj}` + `service/`。
- **infrastructure/** 内部固定：`adapter/{repository,port}` + `dao/` + `dao/po/` + `gateway/` + `config/`；**严禁 `persistent/`**。
- **命名**：接口 `I` 前缀（`IXxxRepository`/`IXxxPort`/`IXxxService`/`IXxxCase`/`IXxxDao`）；Repository/Port 实现**无 Impl 后缀**（`XxxRepository`/`XxxPort`）；Case 实现 `XxxCaseImpl`；Service 实现 `XxxServiceImpl`；`XxxEntity`/`XxxAggregate`/`XxxVO`/`XxxEnumVO`/`XxxPO`/`XxxRequestDTO`/`XxxResponseDTO`。
- **Repository=本地数据（MySQL/缓存）**，**Port=远程/外部技术能力（HTTP/事件/指标）**。
- **DB 命名** `{domain}_{entity}` + snake_case 列。

## Python 对 skill 的必要偏离（Java→Python，明确标注）
| 项 | skill(Java) | 本项目(Python) | 原因 |
|---|---|---|---|
| 接口 | interface | `abc.ABC`+`@abstractmethod`，保留 `I` 前缀名 | 语言差异 |
| DI | Spring `@Resource` | 组合根构造注入（`app/application.py`） | 无 Spring |
| 事务 | `@Transactional` | `async with session.begin()`（写在 CaseImpl） | 异步 SQLAlchemy |
| 持久化 | MyBatis DAO+Mapper.xml | `dao/` 用 async SQLAlchemy 查询、`dao/po/` 为 ORM 模型 | 无 MyBatis；仍保留三段分层 |
| 模型 | Lombok `@Data` | `@dataclass`/pydantic | 语言差异 |
| 缓存 | Redis | 进程内 TTL（cache-aside 在 repository） | 已确认不引入 Redis |
| 远程调用 | RestTemplate/OkHttp | `httpx.AsyncClient`（gateway/） | 异步 |
| 响应包装 | `Response<T>` 信封 | **同样用 `Response<T>` 信封**（`{code,info,data}`，对齐 skill） | 不再是偏离；**代价：前端 `client.ts` 需改为统一拆 `data`、用 `info` 报错**（契约随之改变） |
| 同步/异步 | 同步 | **全异步**（ports/repos/services/cases 皆 `async`） | 高并发硬要求 |
| 工具来源 | 无此概念 | **DB 动态工具**：`domain` 定义 `ToolDefinitionAggregate`+`IToolDefinitionRepository`+`IToolExecutorPort`；`infra` 实现 executor（exec 编译+缓存+按 async/sync 分派）。无静态 `registry/`/`tools/` 目录 | 取代静态注册，更贴合 skill（无游离层），且满足 Web 编辑需求 |
| 事件 | 同步 | 领域事件经 Port 在进程内 async 总线分发，订阅者由组合根注入（infra 不 import case） | 保依赖规则 |

## 目录结构（最大化贴合 skill）

```
src/dd_arch/
├── types/                          # 通用类型层
│   ├── enums/error_code_enum.py        # ErrorCodeEnum: INVALID_INPUT/UPSTREAM_FAILURE/INTERNAL_ERROR/UNKNOWN_TOOL/TOOL_DISABLED/SERIALIZATION
│   ├── exception/tool_exception.py     # ToolError / BizException
│   └── common/{response.py,page_result.py}   # Response[T](内部) / PageResult[T]
├── api/                            # API 契约层（DTO 必须 DTO 结尾）
│   ├── dto/  tool_definition_request_dto.py / tool_definition_response_dto.py /
│   │         tool_parameter_dto.py / tool_test_request_dto.py / tool_test_result_response_dto.py /
│   │         server_status_response_dto.py / call_log_response_dto.py /
│   │         log_page_response_dto.py / log_stats_response_dto.py
│   └── error/api_error.py
├── domain/
│   ├── tooldef/                                                # ⭐ 工具定义子域（Web 动态工具）
│   │   ├── adapter/repository/ i_tool_definition_repository.py
│   │   ├── adapter/port/ i_tool_executor_port.py              # 编译+执行代码串（infra 实现）
│   │   ├── model/aggregate/tool_definition_aggregate.py       # ToolDefinitionAggregate: 校验/enable/disable/activate/update_code/update_config
│   │   ├── model/entity/tool_execute_command_entity.py        # 执行入参 {name,arguments,trace_id}
│   │   ├── model/valobj/ tool_status_enum_vo.py(DRAFT/ENABLED/DISABLED)  tool_parameter_vo.py(名/类型/必填/默认/描述)
│   │   │                 param_type_enum_vo.py(string/integer/number/boolean/array/object)  compiled_tool_vo.py(可调用+is_async)
│   │   └── service/ i_tool_definition_service.py impl/tool_definition_service_impl.py   # 参数→JSON Schema、名唯一、代码可编译校验
│   └── invocation/
│       ├── adapter/port/ i_event_publisher_port.py  i_metrics_port.py
│       ├── adapter/repository/ i_invocation_log_repository.py
│       ├── model/entity/invocation_log_entity.py
│       ├── model/valobj/invocation_status_enum_vo.py        # SUCCESS/ERROR
│       ├── model/event/ tool_invoked_event.py  tool_failed_event.py
│       └── service/ i_invocation_service.py  impl/invocation_service_impl.py
├── case/                           # 用例层（事务边界）
│   ├── tool/ i_tool_definition_case.py(CRUD/启停/测试运行)  i_tool_execute_case.py
│   │         impl/tool_definition_case_impl.py  impl/tool_execute_case_impl.py
│   ├── log/  i_log_query_case.py    impl/log_query_case_impl.py
│   └── event/ audit_log_event_handler.py  metrics_event_handler.py
├── trigger/                        # 触发层（入站适配器）
│   ├── http/ tool_definition_controller.py  log_controller.py
│   └── mcp/  mcp_server_trigger.py
├── infrastructure/
│   ├── adapter/repository/ tool_definition_repository.py  invocation_log_repository.py
│   ├── adapter/port/ tool_executor_port.py  event_publisher_port.py  metrics_port.py    # ⭐ tool_executor_port: exec 编译+缓存+分派
│   ├── dao/po/ tool_definition_po.py  invocation_log_po.py
│   ├── dao/ i_tool_definition_dao.py+tool_definition_dao.py  (+invocation 同式)
│   ├── gateway/http_gateway.py
│   ├── cache/ttl_cache.py
│   ├── logging/async_log_writer.py
│   ├── observability/tracing.py
│   └── config/ settings.py  database.py
└── app/                            # 启动层
    ├── application.py
    └── cli.py
（frontend/ 复用 Vue + 新增工具编辑器；init.sql；application.yaml；README.md；pyproject.toml）
```

## 各层职责与功能落位

- **types**：`ErrorCodeEnum`（含 `COMPILE_ERROR`/`INVALID_DEFINITION`）、`ToolError`、内部 `Response/PageResult`。
- **api/dto**：工具定义的 `ToolDefinitionRequestDTO`（name/description/code/is_async/tags/parameters[]/config）、`ToolDefinitionResponseDTO`、`ToolParameterDTO`、`ToolTestRequestDTO`；日志/状态 DTO。
- **domain/tooldef**：`ToolDefinitionAggregate`（持有 name/description/code/is_async/tags/parameters[]/config/status/timestamps；行为：`validate()` 校验名与参数、`enable/disable/activate`、`update_code/update_params/update_config`、`to_input_schema()`）、`ToolParameterVO`/`ParamTypeEnumVO`/`ToolStatusEnumVO`/`CompiledToolVO`；`IToolDefinitionRepository`、`IToolExecutorPort`（`compile(def)->CompiledToolVO`、`invalidate(name)`）、`IToolDefinitionService`（参数列表→JSON Schema、唯一性/可编译校验）。
- **domain/invocation**：`InvocationLogEntity`、`InvocationStatusEnumVO`、领域事件 `ToolInvokedEvent`/`ToolFailedEvent`、`IInvocationLogRepository`、`IEventPublisherPort`、`IMetricsPort`、`IInvocationService`。
- **case**：
  - `ToolDefinitionCaseImpl`：`create/update/delete/get/list/enable/disable/test_draft/test_existing`。create/update 时 `async with session.begin()` 持久化 + 调 `IToolExecutorPort.compile` 验证可编译（编译失败→`COMPILE_ERROR` 回滚）+ 失效缓存。`test_draft(req)` 用请求里的完整临时定义即时编译执行（不读/写工具表）；`test_existing(name, args)` 按库中定义执行并**绕过 ENABLED 校验**；两者复用执行/分派与错误解析逻辑、记一条 `source=test` 调用日志、返回 `ToolTestResultResponseDTO`。
  - `ToolExecuteCaseImpl.execute(cmd)`：①`IToolDefinitionRepository.get`（经缓存）无→`UNKNOWN_TOOL`；②非 ENABLED→发 `ToolFailedEvent(TOOL_DISABLED)`+返回信封；③`IToolExecutorPort.get_or_compile` 取可调用（带缓存）；④若声明 `ctx` 则装配 `ToolContext(config,trace_id)`；⑤按 schema 矫正参数；⑥计时分派 `await callable` / `await asyncio.to_thread(callable)`；⑦解析错误→发布 `ToolInvokedEvent`/`ToolFailedEvent`（不直接写库）；⑧返回结果串。
  - `LogQueryCaseImpl`：分页/详情/统计/`clear_before`。
  - `case/event/*`：订阅领域事件 → 审计入队 / 记指标；由组合根注入事件总线（infra 不 import case）。
- **trigger/http**：`ToolDefinitionController`（工具 CRUD/启停/测试）/`LogController`，调 case，统一 `Response<T>` 信封。
- **trigger/mcp**：`McpServerTrigger` 建 `Server("mcp-tools")`：`@list_tools`→只列 ENABLED 工具（`to_input_schema()` 转 `mcp.types.Tool`）；`@call_tool`→`await ToolExecuteCase.execute`→`[TextContent]`。
- **infrastructure**：`adapter/repository/*`（实现接口 + `dao`+`ttl_cache` cache-aside + PO↔领域转换）；`adapter/port/ToolExecutorPort`（**exec 编译**：把 `code` 串 `compile`+`exec` 到受控命名空间取出函数对象，`is_async` 标记，按 name+code 哈希缓存 `CompiledToolVO`，`invalidate` 清缓存）、`EventPublisherPort`（进程内 async 总线）、`MetricsPort`（prometheus_client）；`dao/`(async SQLAlchemy)+`dao/po/`(ORM)；`gateway/`(httpx)；`logging/AsyncLogWriter`（队列+后台批量 `add_many`，关停 flush）；`config/`(YAML settings + async engine/session)。
- **app**：组合根装配全部依赖（含 `ToolExecutorPort`）+ 注入事件订阅者 + lifespan（启动 `AsyncLogWriter` 与 MCP `session_manager.run()`，`FastAPI(lifespan=...)` 共享 MCP 生命周期）+ 挂载 `/api`、`/mcp`、`/metrics`、前端 `dist`(+SPA 回退)。**不再自动发现 `tools/` 目录**（工具来自 DB）。

## 工具代码与 await 语义（执行约定）
- **代码形态**：用户提交的 `code` 是一个函数体/函数定义串。约定入口函数名固定（如 `handler`）或取首个 `def`/`async def`；`is_async` 由 UI 开关决定并与代码一致（声明 async 则必须 `async def`）。
- **编译**：`ToolExecutorPort` 用 `compile()`+`exec()` 在受控命名空间取出可调用对象，按 `name+code` 哈希缓存；工具更新即 `invalidate`。
- **分派**：`is_async`→`await callable(**kwargs)`；同步→`await asyncio.to_thread(callable, **kwargs)`；全链路 async → 真并发。
- **可选 `ctx` 注入**：函数签名含 `ctx` 时注入 `ToolContext(config, trace_id, logger)`，让工具读取每工具运行时配置。
- **作者红线**：标记为 async 的工具内禁止阻塞调用（requests/time.sleep/同步 DB），需阻塞就写同步工具（自动走线程池）。
- ⚠️ exec 模式下代码以服务进程权限运行，无沙箱（见安全前提）。

## 接口契约
**统一信封**：所有 `/api/*` 响应用 `Response<T>` 包装 = `{code:"0000", info:"success", data:T}`；业务错误返回非 `0000` code + `info`（HTTP 状态可保留 4xx）。前端 `client.ts` 统一拆 `data`、`code!="0000"` 时以 `info` 抛错。`/metrics`（Prometheus 文本）不包信封。
**工具定义（新增/核心）**：`GET /api/tools`（列表）、`GET /api/tools/{name}`、`POST /api/tools`（创建：code+parameters+is_async+tags+config）、`PUT /api/tools/{name}`（更新：同创建请求体）、`DELETE /api/tools/{name}`、`POST /api/tools/{name}/enable|disable`。
**测试运行（Web 端调试，两条路径）**：
- `POST /api/tools/test`（body=`ToolTestRequestDTO`: 完整临时定义 code/is_async/parameters + arguments）→ **草稿试跑**：不读库、不落库工具，临时编译执行一次，`data`=`ToolTestResultResponseDTO{ok, result, error, code, duration_ms, logs}`。供「编辑中、尚未保存」即时验证。**不受 enable/disable 限制**。
- `POST /api/tools/{name}/test`（body=`ToolTestRequestDTO`: 仅 arguments）→ **已存工具试跑**：按库中定义执行一次（**绕过 ENABLED 校验**，DRAFT/DISABLED 也能测），返回同上结果结构。
- 两者都**记一条 `tool_invocation_log`**（带 `source=test` 标记便于区分），但不改变工具状态。
**其它**：`GET /api/status`、`GET /api/logs?tool_name&status&page&page_size`、`GET /api/logs/stats`、`GET /api/logs/{id}`、`DELETE /api/logs?before=ISO`。字段名（`arguments` JSON 串、`created_at` `isoformat(timespec="seconds")`）保持一致。

## 数据库（skill 命名 `{domain}_{entity}`，snake_case）
- `tool_definition`(name PK, description, code TEXT, is_async BOOL, tags_json, parameters_json(参数定义列表), config_json(运行时配置), status VARCHAR(16) idx(DRAFT/ENABLED/DISABLED), created_at, updated_at)
- `tool_invocation_log`(id PK, tool_name idx, arguments_json, result_summary, status idx, error_message, duration_ms, source VARCHAR(16) default 'mcp'(mcp/test) idx, created_at idx)
- API JSON 字段保持与前端一致（`arguments` 为 JSON 串、`created_at` 用 `isoformat(timespec="seconds")`）。

## 依赖（pyproject，Python 3.12）
```
fastapi, uvicorn, mcp>=1.27,<2, sqlalchemy>=2.0.45, aiomysql,
pydantic>=2.13, pyyaml, click, prometheus-client, httpx
# dev: pytest, pytest-asyncio, aiosqlite
```

## 非目标 / 预留扩展点
鉴权、**代码执行沙箱/资源限制**（`IToolExecutorPort` 可替换为受限 builtins 或子进程实现）、限流/熔断/超时、长任务队列、多 worker/Redis、分布式事件 broker、工具代码版本历史、失败自动禁用 —— 本期不做，架构已留接入点。
