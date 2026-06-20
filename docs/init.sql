-- dd-arch · MCP 管理平台数据库 schema
-- skill 命名 {domain}_{entity}，snake_case 列，ENGINE=InnoDB / utf8mb4
-- 工具为「Web 端编写、DB 存储的动态工具」：code 串 + UI 配置参数 + is_async + tags。

CREATE DATABASE IF NOT EXISTS mcp_admin
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE mcp_admin;

-- 动态工具定义（运行时 exec 编译执行），含每工具运行时 KV 配置（经 ctx 注入工具）
CREATE TABLE IF NOT EXISTS tool_definition (
    name            VARCHAR(255) NOT NULL,
    description     TEXT,
    code            TEXT         NOT NULL,
    is_async        BOOLEAN      NOT NULL DEFAULT FALSE,
    tags_json       TEXT         NOT NULL,
    parameters_json TEXT         NOT NULL,
    config_json     TEXT         NOT NULL,
    status          VARCHAR(16)  NOT NULL,
    created_at      DATETIME     NOT NULL,
    updated_at      DATETIME     NOT NULL,
    PRIMARY KEY (name),
    KEY idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 工具调用审计日志（source: mcp/test）
CREATE TABLE IF NOT EXISTS tool_invocation_log (
    id             INT          NOT NULL AUTO_INCREMENT,
    tool_name      VARCHAR(255) NOT NULL,
    arguments_json TEXT,
    result_summary TEXT,
    status         VARCHAR(32)  NOT NULL,
    error_message  TEXT,
    duration_ms    INT,
    source         VARCHAR(16)  NOT NULL DEFAULT 'mcp',
    created_at     DATETIME     NOT NULL,
    PRIMARY KEY (id),
    KEY idx_tool_name (tool_name),
    KEY idx_status (status),
    KEY idx_source (source),
    KEY idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
