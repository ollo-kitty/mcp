from pydantic import BaseModel, ConfigDict

from dd_arch.api.dto.call_log_response_dto import CallLogResponseDTO


class LogPageResponseDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[CallLogResponseDTO]
    total: int
    page: int
    page_size: int
