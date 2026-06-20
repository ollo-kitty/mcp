# Step 03 · domain 领域层（核心，零基础设施依赖）

对应 [progress.md](progress.md) 第 03 步。参见 [spec.md](spec.md)「目录结构」「各层职责」。

## 目标
建立 `tooldef`（工具定义，Web 动态工具核心）、`invocation` 两个子域的领域模型、领域事件与**接口**（仓储/端口/服务），全部纯 Python（ABC + dataclass），**不 import 任何框架/infra**。

## 产出文件
### domain/tooldef/
- `model/valobj/param_type_enum_vo.py`：`ParamTypeEnumVO`（STRING/INTEGER/NUMBER/BOOLEAN/ARRAY/OBJECT），含到 JSON Schema type 的映射。
- `model/valobj/tool_parameter_vo.py`：`ToolParameterVO{name, type:ParamTypeEnumVO, required:bool, default, description}`（不可变）。
- `model/valobj/tool_status_enum_vo.py`：`ToolStatusEnumVO`（DRAFT/ENABLED/DISABLED）。
- `model/valobj/compiled_tool_vo.py`：`CompiledToolVO{name, callable, is_async, wants_ctx}`（执行器编译产物，不可变）。
- `model/aggregate/tool_definition_aggregate.py`：`ToolDefinitionAggregate{name, description, code, is_async, tags:list, parameters:list[ToolParameterVO], status, created_at, updated_at}`，行为：
  - `validate()`：名非空且符合标识符规则、参数名唯一/合法、`is_async` 与代码声明一致（由 service 配合）。
  - `enable()/disable()/activate()`（DRAFT→ENABLED）、`update_code(code,is_async)`、`update_params(list)`（均刷新 `updated_at`，并要求重新校验）。
  - `to_input_schema()->dict`：由 `parameters` 生成 JSON Schema（properties+required）。
- `model/aggregate/tool_config_aggregate.py`：`ToolConfigAggregate{tool_name, values:dict, updated_at}`，`replace(dict)/set(k,v)`（运行时 KV 配置，经 ctx 注入工具）。
- `model/entity/tool_execute_command_entity.py`：`ToolExecuteCommandEntity{name, arguments:dict, trace_id}`。
- `adapter/repository/i_tool_definition_repository.py`：`IToolDefinitionRepository(ABC)`：`async get(name)`、`async list_all()`、`async list_enabled()`、`async save(agg)`、`async delete(name)`、`async exists(name)`。
- `adapter/repository/i_tool_config_repository.py`：`IToolConfigRepository(ABC)`：`async get(tool_name)`、`async save(agg)`。
- `adapter/port/i_tool_executor_port.py`：`IToolExecutorPort(ABC)`：`async get_or_compile(agg)->CompiledToolVO`、`compile(agg)->CompiledToolVO`（校验可编译，供 create/update）、`invalidate(name)`。
- `service/i_tool_definition_service.py` + `impl/tool_definition_service_impl.py`：`IToolDefinitionService`——参数列表→JSON Schema 的领域规则、名唯一性校验编排、参数矫正规则（按类型把字符串转 int/number/bool）。

### domain/invocation/
- `model/entity/invocation_log_entity.py`：`InvocationLogEntity{id?, tool_name, arguments(dict), result_summary, status, error_message, duration_ms, source('mcp'|'test'), created_at}`，工厂 `record(...)`。
- `model/valobj/invocation_status_enum_vo.py`：`InvocationStatusEnumVO`（SUCCESS/ERROR）。
- `model/event/tool_invoked_event.py`：`ToolInvokedEvent{tool_name, arguments, result_summary, duration_ms, trace_id}`。
- `model/event/tool_failed_event.py`：`ToolFailedEvent{tool_name, arguments, error_message, code, duration_ms, trace_id}`。
- `adapter/repository/i_invocation_log_repository.py`：`IInvocationLogRepository(ABC)`：`async add(log)`、`async add_many(logs)`、`async list(filters,page,size)->PageResult`、`async get(id)`、`async stats()`、`async delete_before(dt)->int`。
- `adapter/port/i_event_publisher_port.py`：`IEventPublisherPort(ABC)`：`async publish(event)`。
- `adapter/port/i_metrics_port.py`：`IMetricsPort(ABC)`：`record_invocation(tool, status, duration_ms)`、`inc_inflight()/dec_inflight()`。
- `service/i_invocation_service.py` + impl：`IInvocationService`（统计聚合等领域逻辑）。

## 关键点
- **依赖红线**：domain 只能 import `types/` 与本层；禁止 import sqlalchemy/fastapi/mcp/infrastructure，**也禁止真正 exec/编译代码**（编译执行是 `IToolExecutorPort` 的 infra 职责，domain 只定义接口）。
- Repository（本地数据）与 Port（外部能力：执行器/事件/指标）严格区分。
- 值对象不可变（`frozen dataclass`）。

## 前置依赖
Step 01、02。

## 完成判据 (DoD)
- 静态检查：`domain/` 下无 infra/框架 import（Step 09 加 pytest 断言）。
- `ToolDefinitionAggregate.to_input_schema()` 能由参数列表正确生成 JSON Schema；接口签名齐全，可被 04/06 实现与调用。
