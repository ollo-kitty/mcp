from typing import Any

import httpx


class HttpGateway:
    def __init__(self, timeout: float = 10.0) -> None:
        self._client = httpx.AsyncClient(timeout=timeout)

    async def get_text(self, url: str, **kwargs: Any) -> str:
        response = await self._client.get(url, **kwargs)
        response.raise_for_status()
        return response.text

    async def get_json(self, url: str, **kwargs: Any) -> Any:
        response = await self._client.get(url, **kwargs)
        response.raise_for_status()
        return response.json()

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "HttpGateway":
        return self

    async def __aexit__(self, exc_type: object, exc: object, tb: object) -> None:
        await self.close()
