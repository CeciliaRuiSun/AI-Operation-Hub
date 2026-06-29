from typing import Any

from app.services.cache.base import BaseCache


class NullCache(BaseCache):
    """No-op cache used when caching is disabled."""

    def get(self, key: str) -> Any | None:
        return None

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        return None

    def delete(self, key: str) -> None:
        return None

