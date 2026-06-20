# Step 09 · 前端（工具编辑器）+ 文档/测试

对应 [progress.md](progress.md) 第 09 步。参见 [spec.md](spec.md)「接口契约」「验证」。

## 目标
复用现有 Vue 前端骨架，**新增工具编辑器**（写 Python 方法体 + 配置参数/异步/tags），适配 `Response<T>` 信封，完善文档与自动化测试。

## 产出文件 / 工作
### 前端（复用 `../mcp-project/frontend` 骨架）
- 复制 `mcp-project/frontend/` 源码到 `dd-arch/frontend/`（排除 `node_modules/`、`.vite/`、`dist/`）。
- `vite.config.ts` 代理目标确认为 `http://127.0.0.1:8003`。
- **改 `frontend/src/api/client.ts`（后端改用 `Response<T>` 信封）**：`request` 解析后 `body.code === "0000"` 则 `return body.data`，否则 `throw new Error(body.info)`；`!res.ok` 时也读 `body.info`。
- **改 `frontend/src/api/tools.ts`**：新增 `createTool(dto)`/`updateTool(name,dto)`/`deleteTool(name)`/`testDraft(dto,args)`(POST `/api/tools/test`)/`testExisting(name,args)`(POST `/api/tools/{name}/test`)；`getTools/getTool` 返回类型改为工具定义 DTO，运行时 `config` 随创建/更新请求提交。
- **新增 `ToolEditorView.vue`（核心新功能）**：
  - 表单字段：name、description、**代码编辑框**（Python 方法体，提示约定入口 `def handler(...)`/`async def handler(...)`）、**is_async 开关**、**tags 输入**、**参数列表编辑器**（动态增删行：参数名/类型下拉/必填/默认/描述）。
  - 操作：保存（POST/PUT，编译失败显示后端 `info`）、**测试运行面板**（核心）：填入测试参数 → 一键试跑 → 显示 `ok/result/error/code/duration_ms`。
    - 未保存（编辑中）→ 调 `testDraft(当前表单定义, args)`（草稿试跑，无需先保存）。
    - 已保存工具 → 调 `testExisting(name, args)`（即使 DRAFT/DISABLED 也能测）。
    - 提供参数输入区：按当前 `parameters` 列表动态渲染输入框，组装成 `arguments`。
  - 运行时配置表单（KV）。
- `router/index.ts` 增加 `/tools/new`、`/tools/:name/edit` 路由；列表页加「新建工具」「编辑」「删除」入口。
- `types/index.ts` 增工具定义/参数类型。
- 后端 `StaticFiles` 托管 `frontend/dist`；开发态 `npm run dev`（5173 代理 8003）。

### 文档
- `README.md`：架构图（5 层六边形）、**RCE 安全声明**、运行步骤（MySQL/application.yaml/启动/前端构建）、Web 创建工具演示、真异步并发演示说明、与 `spec.md`/`progress.md` 的关系。

### 测试（`tests/`，pytest-asyncio + aiosqlite）
- `domain` 不依赖 infra/框架 的断言（扫描 import）。
- 工具定义 CRUD：创建→编译校验→enable→MCP list 可见；坏代码→`COMPILE_ERROR` 不落库。
- 测试运行：`test_draft` 用临时定义执行返回结果且不创建工具；坏代码草稿试跑返回 `ok=false, code=COMPILE_ERROR`；`test_existing` 对 DISABLED 工具仍能执行；测试调用记 `source='test'` 且不计入 `stats()`。
- 执行用例：DISABLED 拦截 + `ToolFailedEvent`；成功 + `ToolInvokedEvent` → 批量落库。
- executor：sync/async 工具编译与分派；`coerce_arguments` 转型与必填。
- 真异步证明：DB 里建一个 `async def handler` + `await asyncio.sleep(1)` 工具，并发 50 次总耗时≈1s（断言 < 5s）。

## 关键点
- 复用现有 Vue 骨架与样式，**新增**工具编辑器是本期重点；`client.ts` 集中适配信封。
- 完成本步后在 `progress.md` 标记全部 ✅。

## 前置依赖
Step 07（/api 契约）、Step 08（可启动）。

## 完成判据 (DoD)
- 能在 Web 端新建工具（写代码+配参数+异步开关+tags）、**保存前用草稿试跑调试、保存后再测**、启停、删除；MCP 客户端可调用已启用工具。
- `npm run build` 产物经后端 8003 可访问；`pytest` 全绿；真异步并发证明通过。
