# Step 05 · ToolExecutorPort 代码执行器（infrastructure）+ JSON Schema 生成

对应 [progress.md](progress.md) 第 05 步。参见 [spec.md](spec.md)「工具代码与 await 语义」「各层职责」。

> 注：原「registry + 静态 tools 目录」已废弃。工具来自 DB；本步实现把 DB 中的代码串编译为可调用对象的执行器。

## 目标
实现 `domain` 的 `IToolExecutorPort`：把 `ToolDefinitionAggregate.code` 编译成可调用对象、缓存、按 async/sync 分派；并落实参数→JSON Schema 与参数矫正。

## 产出文件
### infrastructure/adapter/port/tool_executor_port.py
- `ToolExecutorPort(IToolExecutorPort)`：
  - `compile(agg)->CompiledToolVO`：`compile(agg.code, "<tool:name>", "exec")` 后 `exec` 到一个受控命名空间字典；取出入口函数（约定名 `handler`，或首个 `def`/`async def`）；`is_async = inspect.iscoroutinefunction(fn)` 并与 `agg.is_async` 一致性校验（不符 → `ToolError(COMPILE_ERROR)`）；`wants_ctx = "ctx" in signature`。编译/语法错误包成 `ToolError(COMPILE_ERROR, e)`。
  - `get_or_compile(agg)`：按 `name + sha256(code)` 查 `TtlCache`，命中直接返回，否则 `compile` 并缓存。
  - `invalidate(name)`：清该工具所有缓存键（create/update/delete 时调用）。
- ⚠️ `exec` 在服务进程内、无沙箱（见 spec 安全前提）。命名空间预置最小 `__builtins__`，但**不构成安全边界**，仅防误用。沙箱为预留扩展点。

### 参数处理（放 domain service，infra 调用）
- `IToolDefinitionService` 实现：
  - `build_input_schema(parameters)->dict`：参数列表 → JSON Schema（`type/properties/required`，`ParamTypeEnumVO` 映射 JSON type）。
  - `coerce_arguments(parameters, raw_args)->dict`：按参数类型把字符串转 int/number/bool/array/object，缺省填 `default`，缺必填 → `ToolError(INVALID_INPUT)`。

## 关键点
- executor 是 infra 对 domain 端口的实现，只依赖 `domain` 接口/VO 与 `types`，不依赖 case/trigger。
- 缓存键含 code 哈希，保证「改代码即生效」且并发安全（读多写少）。
- 入口函数约定写进 README/前端编辑器提示（如「请定义 `def handler(...)` 或 `async def handler(...)`」）。

## 前置依赖
Step 03（`IToolExecutorPort`/`CompiledToolVO`/`ToolDefinitionAggregate`）、Step 04 的 `TtlCache`。

## 完成判据 (DoD)
- 给定一段 `def handler(a:int,b:int): return a+b` 的工具定义，`get_or_compile` 返回可调用、`is_async=False`；async 版返回 `is_async=True`。
- 语法错误代码 → `COMPILE_ERROR`；`is_async` 与代码不符 → `COMPILE_ERROR`。
- `build_input_schema` / `coerce_arguments` 行为正确（含字符串转型与必填校验）。
