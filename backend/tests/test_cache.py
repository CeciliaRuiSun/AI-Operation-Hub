import time

from app.services.cache import MemoryCache, NullCache


def test_memory_cache_round_trip_and_delete() -> None:
    cache = MemoryCache()

    cache.set("key", {"value": 1})
    assert cache.get("key") == {"value": 1}
    cache.delete("key")
    assert cache.get("key") is None


def test_memory_cache_honors_ttl() -> None:
    cache = MemoryCache()

    cache.set("key", "value", ttl_seconds=0)
    assert cache.get("key") == "value"
    cache.set("short", "value", ttl_seconds=1)
    time.sleep(1.01)
    assert cache.get("short") is None


def test_null_cache_is_noop() -> None:
    cache = NullCache()

    cache.set("key", "value")
    assert cache.get("key") is None

