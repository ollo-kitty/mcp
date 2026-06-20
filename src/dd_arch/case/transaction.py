from contextlib import asynccontextmanager
from typing import Protocol


class ITransactionProvider(Protocol):
    @asynccontextmanager
    async def begin(self):
        yield


class NoopTransactionProvider:
    @asynccontextmanager
    async def begin(self):
        yield
