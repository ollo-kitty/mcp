from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field


class ServerSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    host: str = "127.0.0.1"
    port: int = 8003


class McpSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    http_path: str = Field(default="/mcp", alias="http-path")
    frontend_dist: str = Field(default="frontend/dist", alias="frontend-dist")


class DatabaseSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    url: str
    pool_size: int = Field(default=20, alias="pool-size")
    max_overflow: int = Field(default=10, alias="max-overflow")


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    server: ServerSettings
    mcp: McpSettings
    database: DatabaseSettings


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def load_settings(root: Path | str | None = None) -> Settings:
    project_root = Path(root) if root is not None else Path.cwd()
    data = _load_yaml(project_root / "application.yaml")
    local_data = _load_yaml(project_root / "application-local.yaml")
    return Settings.model_validate(_deep_merge(data, local_data))
