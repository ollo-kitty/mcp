from pydantic import BaseModel, ConfigDict


class ServerStatusResponseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool_count: int
    enabled_count: int
    disabled_count: int
