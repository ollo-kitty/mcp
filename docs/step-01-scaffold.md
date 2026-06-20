# Step 01 · 项目脚手架与基础配置

对应 [progress.md](progress.md) 第 01 步。参见 [spec.md](spec.md)「目录结构」「依赖」「数据库」。

## 目标
建立 5 层六边形的 Python 包骨架、依赖声明、数据库 schema 与环境配置，使项目可安装、可导入。

## 产出文件
- `pyproject.toml`：依赖 = `fastapi, uvicorn, mcp>=1.27,<2, sqlalchemy>=2.0.45, aiomysql, pydantic>=2.13, pyyaml, click, prometheus-client, httpx`；dev = `pytest, pytest-asyncio, aiosqlite`；entry point `dd-arch = "dd_arch.app.cli:main"`；`requires-python = ">=3.12"`。
- 包骨架（含各层空 `__init__.py`）：`src/dd_arch/{types,api,domain,case,trigger,infrastructure,registry,tools,app}/...`，按 spec 目录树建好子包目录。
- `init.sql`：创建数据库 + 三张表（skill 命名）：
  - `tool_definition(name VARCHAR(255) PK, description TEXT, code MEDIUMTEXT NOT NULL, is_async BOOL NOT NULL DEFAULT FALSE, tags_json TEXT, parameters_json TEXT, status VARCHAR(16) NOT NULL DEFAULT 'DRAFT' idx, created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)`
  - `tool_config(tool_name VARCHAR(255) PK, config_json TEXT NOT NULL, updated_at DATETIME NOT NULL)`
  - `tool_invocation_log(id INT AI PK, tool_name VARCHAR(255) idx, arguments_json TEXT, result_summary TEXT, status VARCHAR(32) idx, error_message TEXT, duration_ms INT, source VARCHAR(16) NOT NULL DEFAULT 'mcp' idx, created_at DATETIME idx)`，`ENGINE=InnoDB utf8mb4`。
  - 可选：插入 1~2 条种子工具（如 `add`）便于首启演示。
- `application.yaml`（项目根，Spring 风格配置，**替代 .env**）：
  ```yaml
  server:
    host: 127.0.0.1
    port: 8003
  mcp:
    http-path: /mcp
    frontend-dist: frontend/dist
  database:
    url: mysql+aiomysql://root:pwd@127.0.0.1:3306/mcp_admin?charset=utf8mb4
    pool-size: 20
    max-overflow: 10
  ```
  敏感值（真实账号/密码）放在 `application-local.yaml` 覆盖（已 gitignore），不进版本库。不使用环境变量配置。
- `README.md` 占位（架构图与运行步骤在 Step 09 补全）。
- `.gitignore` 补充 `.venv/`、`__pycache__/`、`frontend/node_modules/`、`frontend/dist/`、`application-local.yaml`。

## 关键点
- 包结构必须与 spec 目录树一致（命名/分层是后续所有步骤的前提）。
- 不写业务逻辑，只搭骨架。

## 前置依赖
无。

## 完成判据 (DoD)
- `pip install -e .`（或 `uv sync`）成功；`python -c "import dd_arch"` 通过。
- `init.sql` 可在 MySQL 8 执行建表成功。
