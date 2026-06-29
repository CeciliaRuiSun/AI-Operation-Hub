from app.core.config import settings
from app.services.cache.base import BaseCache
from app.services.cache.memory_cache import MemoryCache
from app.services.cache.null_cache import NullCache


class CacheManager:
    """Factory and ownership boundary for application cache implementation."""

    def __init__(self, cache: BaseCache | None = None) -> None:
        self.cache = cache or (MemoryCache() if settings.cache_enabled else NullCache())

    def get_cache(self) -> BaseCache:
        """Return the configured cache implementation."""

        return self.cache

