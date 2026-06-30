"""Cache manager with namespaced keys."""

from typing import Any, Optional

from app.cache.redis_client import redis_client


class CacheManager:
    """Manages cached data with WebVault key namespace."""

    PREFIX = "webvault"

    @staticmethod
    def _key(*parts: str) -> str:
        return f"{CacheManager.PREFIX}:{':'.join(parts)}"

    # ─── Crawl Progress ───
    async def set_crawl_progress(self, crawl_id: str, data: dict):
        key = self._key("crawl", "progress", crawl_id)
        await redis_client.set_json(key, data, ttl=86400)

    async def get_crawl_progress(self, crawl_id: str) -> Optional[dict]:
        key = self._key("crawl", "progress", crawl_id)
        return await redis_client.get_json(key)

    # ─── URL Queue (deduplication) ───
    async def add_to_queue(self, crawl_id: str, url: str) -> bool:
        key = self._key("crawl", "queue", crawl_id)
        visited_key = self._key("crawl", "visited", crawl_id)
        if await redis_client.sismember(visited_key, url):
            return False
        await redis_client.sadd(key, url)
        return True

    async def mark_visited(self, crawl_id: str, url: str):
        key = self._key("crawl", "visited", crawl_id)
        await redis_client.sadd(key, url)

    async def get_queue_size(self, crawl_id: str) -> int:
        key = self._key("crawl", "queue", crawl_id)
        return await redis_client.scard(key)

    # ─── Analytics Cache ───
    async def set_analytics(self, crawl_id: str, data: dict):
        key = self._key("analytics", crawl_id)
        await redis_client.set_json(key, data, ttl=3600)

    async def get_analytics(self, crawl_id: str) -> Optional[dict]:
        key = self._key("analytics", crawl_id)
        return await redis_client.get_json(key)

    # ─── Search Cache ───
    async def set_search_cache(self, query_hash: str, data: dict):
        key = self._key("search", "cache", query_hash)
        await redis_client.set_json(key, data, ttl=300)

    async def get_search_cache(self, query_hash: str) -> Optional[dict]:
        key = self._key("search", "cache", query_hash)
        return await redis_client.get_json(key)

    # ─── Cleanup ───
    async def clear_crawl_keys(self, crawl_id: str):
        for suffix in ["queue", "visited", "progress"]:
            key = self._key("crawl", suffix, crawl_id)
            await redis_client.delete(key)


cache_manager = CacheManager()
