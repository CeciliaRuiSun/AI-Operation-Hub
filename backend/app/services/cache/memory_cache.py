import time
from dataclasses import dataclass
from typing import Any

from app.services.cache.base import BaseCache


@dataclass
class CacheEntry:
    value: Any
    expires_at: float | None


class MemoryCache(BaseCache):
    """Process-local cache implementation for development and tests."""

    def __init__(self) -> None:
        self._store: dict[str, CacheEntry] = {}

    def get(self, key: str) -> Any | None:
        entry = self._store.get(key)
        if not entry:
            return None
        if entry.expires_at is not None and entry.expires_at <= time.time():
            self.delete(key)
            return None
        return entry.value

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        expires_at = time.time() + ttl_seconds if ttl_seconds else None
        self._store[key] = CacheEntry(value=value, expires_at=expires_at)

    def delete(self, key: str) -> None:
        self._store.pop(key, None)

