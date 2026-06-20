from dataclasses import dataclass
from time import monotonic
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class _CacheEntry(Generic[T]):
    value: T
    expire_at: float

#实现了一个基于内存的简单的TTL缓存
class TtlCache(Generic[T]):
    def __init__(self, ttl_seconds: float = 60.0) -> None:
        self._ttl_seconds = ttl_seconds
        # 缓存结构：name : _CacheEntry
        self._items: dict[str, _CacheEntry[T]] = {}

    def get(self, key: str) -> T | None:
        entry = self._items.get(key)
        if entry is None:
            return None
        if entry.expire_at < monotonic():
            self.invalidate(key)
            return None
        return entry.value

    def set(self, key: str, value: T) -> None:
        self._items[key] = _CacheEntry(value=value, expire_at=monotonic() + self._ttl_seconds)

    def invalidate(self, key: str) -> None:
        self._items.pop(key, None)

    def clear(self) -> None:
        self._items.clear()
