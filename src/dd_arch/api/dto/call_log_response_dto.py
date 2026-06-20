from typing import Literal

from pydantic import BaseModel, ConfigDict


class CallLogResponseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    tool_name: str
    arguments: str
    result_summary: str | None
    status: Literal["success", "error"]
    error_message: str | None
    duration_ms: int | None
    created_at: str
