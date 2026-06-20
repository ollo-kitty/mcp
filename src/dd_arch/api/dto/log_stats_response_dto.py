from pydantic import BaseModel, ConfigDict


class ToolLogStatsResponseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    calls: int
    errors: int


class LogStatsResponseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_calls: int
    error_count: int
    error_rate: float
    by_tool: dict[str, ToolLogStatsResponseDTO]
