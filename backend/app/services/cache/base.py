from abc import ABC, abstractmethod
from typing import Any


class BaseCache(ABC):
    """Minimal cache interface for future Redis or semantic-cache backends."""

    @abstractmethod
    def get(self, key: str) -> Any | None:
        """Return cached value for key, or None on miss."""

    @abstractmethod
    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        """Store a value in the cache."""

    @abstractmethod
    def delete(self, key: str) -> None:
        """Remove a value from the cache if it exists."""

