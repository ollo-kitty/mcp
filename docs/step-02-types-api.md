# Step 02 · types 通用类型层 + api/dto 契约层

对应 [progress.md](progress.md) 第 02 步。参见 [spec.md](spec.md)「接口契约」「Python 偏离表」。

## 目标
定义全局枚举/异常/通用包装，以及与前端契约一一对应的 API DTO。

## 产出文件
### types/
- `types/enums/error_code_enum.py`：`ErrorCodeEnum`（`INVALID_INPUT`/`UPSTREAM_FAILURE`/`INTERNAL_ERROR`/`UNKNOWN_TOOL`/`TOOL_DISABLED`/`SERIALIZATION`/`COMPILE_ERROR`/`INVALID_DEFINITION`），每个含 code + 是否可重试默认。
- `types/exception/tool_exception.py`：`ToolError`（携带 `ErrorCodeEnum`、message、retryable）、`BizException`。
- `types/common/response.py`：`Response[T]` = `{code, info, data}`，**用于所有 admin HTTP 响应的统一信封**；提供 `ok(data)`（code `"0000"`）/ `fail(code, info)` 工厂。
- `types/common/page_result.py`：`PageResult[T]`（items/total/page/page_size）。

### api/dto/（pydantic 模型）
- `tool_parameter_dto.py`：`ToolParameterDTO{name, type, required:bool, default=None, description=""}`（type ∈ string/integer/number/boolean/array/object）。
- `tool_definition_request_dto.py`：`ToolDefinitionRequestDTO{name, description, code:str, is_async:bool, tags:list[str], parameters:list[ToolParameterDTO]}`（创建/更新入参）。
- `tool_definition_response_dto.py`：`ToolDefinitionResponseDTO{name, description, code, is_async, tags, parameters[], status, input_schema:dict, config:dict, created_at, updated_at}`。
- `tool_test_request_dto.py`：`ToolTestRequestDTO{arguments:dict, definition?:ToolDefinitionRequestDTO}`——`definition` 存在=草稿试跑（用临时定义），不存在=按 `{name}` 已存工具试跑。
- `tool_test_result_response_dto.py`：`ToolTestResultResponseDTO{ok:bool, result:str|None, error:str|None, code:str|None, duration_ms:int}`（Web 端测试结果展示）。
- `server_status_response_dto.py`：`{tool_count, enabled_count, disabled_count}`。
- `call_log_response_dto.py`：`{id, tool_name, arguments:str(JSON串), result_summary, status, error_message, duration_ms, created_at}`。
- `log_page_response_dto.py`：`{items:[CallLog], total, page, page_size}`。
- `log_stats_response_dto.py`：`{total_calls, error_count, error_rate, by_tool:{name:{calls,errors}}}`。
- `tool_config_request_dto.py` / `tool_config_response_dto.py`：`{tool_name, config:dict}`。
- `api/error/api_error.py`：错误码常量 + 错误信封构造（错误时 `Response.fail(code, info)`，前端 `client.ts` 读取 `info`）。

## 关键点
- DTO 必须 `DTO` 结尾（skill 命名）；admin 接口统一用 `Response<T>` 信封包装，`data` 内放 DTO/列表/分页对象（如 `/api/tools` → `data` 为 `ToolDefinitionResponseDTO[]`）。
- `arguments` 字段在 CallLog 中是 **JSON 字符串**，不是对象。
- 前端 `types/index.ts` 需相应新增工具定义/参数类型（Step 09 同步）。

## 前置依赖
Step 01。

## 完成判据 (DoD)
- DTO 字段满足接口契约；工具定义 DTO 含 code/is_async/tags/parameters/status/input_schema。
