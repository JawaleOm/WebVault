"""Redis client wrapper with automatic in-memory mock fallback."""

import asyncio
import json
from collections import defaultdict
from typing import Any, Optional

import redis as sync_redis
import redis.asyncio as aioredis
from loguru import logger

from app.config import settings

# ─── Shared In-Memory Redis Mock State ───
_in_memory_store = {}
_in_memory_subscribers = defaultdict(list)


class InMemoryPubSub:
    """Mock Redis PubSub for WebSocket connections."""

    def __init__(self, in_memory_redis):
        self.redis = in_memory_redis
        self.channels = set()
        self.queue = asyncio.Queue()

    async def subscribe(self, channel: str):
        self.channels.add(channel)
        _in_memory_subscribers[channel].append(self)

    async def unsubscribe(self, channel: str):
        self.channels.discard(channel)
        if self in _in_memory_subscribers[channel]:
            _in_memory_subscribers[channel].remove(self)

    async def get_message(
        self, ignore_parse_data: bool = True, timeout: float = 1.0
    ) -> Optional[dict]:
        try:
            val = await asyncio.wait_for(self.queue.get(), timeout=timeout)
            return {"type": "message", "data": val}
        except asyncio.TimeoutError:
            return None

    async def close(self):
        for chan in list(self.channels):
            await self.unsubscribe(chan)


class InMemoryRedis:
    """Mock Redis client for async operations."""

    def __init__(self):
        pass

    async def connect(self):
        pass

    async def disconnect(self):
        pass

    async def get(self, key: str) -> Optional[str]:
        return _in_memory_store.get(key)

    async def set(self, key: str, value: str, ex: Optional[int] = None):
        _in_memory_store[key] = value

    async def get_json(self, key: str) -> Optional[Any]:
        data = await self.get(key)
        return json.loads(data) if data else None

    async def set_json(self, key: str, value: Any, ttl: int = 3600):
        await self.set(key, json.dumps(value, default=str), ex=ttl)

    async def delete(self, key: str):
        _in_memory_store.pop(key, None)

    async def exists(self, key: str) -> bool:
        return key in _in_memory_store

    async def sadd(self, key: str, *values):
        if key not in _in_memory_store:
            _in_memory_store[key] = set()
        elif not isinstance(_in_memory_store[key], set):
            _in_memory_store[key] = {str(_in_memory_store[key])}
        for val in values:
            _in_memory_store[key].add(str(val))

    async def sismember(self, key: str, value: str) -> bool:
        s = _in_memory_store.get(key)
        if isinstance(s, set):
            return str(value) in s
        return False

    async def scard(self, key: str) -> int:
        s = _in_memory_store.get(key)
        if isinstance(s, set):
            return len(s)
        return 0

    async def publish(self, channel: str, message: str):
        for pubsub in list(_in_memory_subscribers[channel]):
            try:
                loop = asyncio.get_running_loop()
                loop.call_soon_threadsafe(pubsub.queue.put_nowait, message)
            except RuntimeError:
                pass

    async def incr(self, key: str) -> int:
        val = _in_memory_store.get(key, 0)
        try:
            val = int(val) + 1
        except Exception:
            val = 1
        _in_memory_store[key] = str(val)
        return val

    async def expire(self, key: str, seconds: int):
        pass

    def pubsub(self):
        return InMemoryPubSub(self)


class SyncInMemoryRedis:
    """Mock Redis client for sync operations (Celery workers)."""

    def __init__(self):
        pass

    def get_json(self, key: str) -> Optional[Any]:
        data = _in_memory_store.get(key)
        return json.loads(data) if data else None

    def set_json(self, key: str, value: Any, ttl: int = 3600):
        _in_memory_store[key] = json.dumps(value, default=str)

    def sadd(self, key: str, *values):
        if key not in _in_memory_store:
            _in_memory_store[key] = set()
        elif not isinstance(_in_memory_store[key], set):
            _in_memory_store[key] = {str(_in_memory_store[key])}
        for val in values:
            _in_memory_store[key].add(str(val))

    def sismember(self, key: str, value: str) -> bool:
        s = _in_memory_store.get(key)
        if isinstance(s, set):
            return str(value) in s
        return False

    def scard(self, key: str) -> int:
        s = _in_memory_store.get(key)
        if isinstance(s, set):
            return len(s)
        return 0

    def publish(self, channel: str, message: str):
        for pubsub in list(_in_memory_subscribers[channel]):
            try:
                loop = asyncio.get_running_loop()
                loop.call_soon_threadsafe(pubsub.queue.put_nowait, message)
            except RuntimeError:
                pass

    def delete(self, key: str):
        _in_memory_store.pop(key, None)


class RedisClient:
    """Async Redis client with dynamic in-memory fallback."""

    def __init__(self):
        self._client: Optional[Any] = None
        self._use_mock = False
        self._mock_instance = InMemoryRedis()

    async def connect(self):
        if self._client is None and not self._use_mock:
            try:
                self._client = aioredis.from_url(
                    settings.redis_url,
                    encoding="utf-8",
                    decode_responses=True,
                    socket_timeout=1.0,
                )
                # Quick test connection
                await self._client.ping()
            except Exception as e:
                logger.warning(
                    f"Redis unavailable at {settings.redis_url}: {e}. "
                    "Falling back to in-memory mock Redis."
                )
                self._use_mock = True
                self._client = None

    async def disconnect(self):
        if self._client and not self._use_mock:
            await self._client.close()

    @property
    def client(self) -> Any:
        if self._use_mock:
            return self._mock_instance
        return self._client

    async def get(self, key: str) -> Optional[str]:
        if self._use_mock:
            return await self._mock_instance.get(key)
        await self.connect()
        return await self._client.get(key)

    async def set(self, key: str, value: str, ttl: int = 3600):
        if self._use_mock:
            return await self._mock_instance.set(key, value, ex=ttl)
        await self.connect()
        await self._client.set(key, value, ex=ttl)

    async def get_json(self, key: str) -> Optional[Any]:
        if self._use_mock:
            return await self._mock_instance.get_json(key)
        data = await self.get(key)
        return json.loads(data) if data else None

    async def set_json(self, key: str, value: Any, ttl: int = 3600):
        if self._use_mock:
            return await self._mock_instance.set_json(key, value, ttl)
        await self.set(key, json.dumps(value, default=str), ttl)

    async def delete(self, key: str):
        if self._use_mock:
            return await self._mock_instance.delete(key)
        await self.connect()
        await self._client.delete(key)

    async def exists(self, key: str) -> bool:
        if self._use_mock:
            return await self._mock_instance.exists(key)
        await self.connect()
        return bool(await self._client.exists(key))

    async def sadd(self, key: str, *values):
        if self._use_mock:
            return await self._mock_instance.sadd(key, *values)
        await self.connect()
        await self._client.sadd(key, *values)

    async def sismember(self, key: str, value: str) -> bool:
        if self._use_mock:
            return await self._mock_instance.sismember(key, value)
        await self.connect()
        return bool(await self._client.sismember(key, value))

    async def scard(self, key: str) -> int:
        if self._use_mock:
            return await self._mock_instance.scard(key)
        await self.connect()
        return await self._client.scard(key)

    async def publish(self, channel: str, message: str):
        if self._use_mock:
            return await self._mock_instance.publish(channel, message)
        await self.connect()
        await self._client.publish(channel, message)

    async def incr(self, key: str) -> int:
        if self._use_mock:
            return await self._mock_instance.incr(key)
        await self.connect()
        return await self._client.incr(key)

    async def expire(self, key: str, seconds: int):
        if self._use_mock:
            return await self._mock_instance.expire(key, seconds)
        await self.connect()
        await self._client.expire(key, seconds)


class SyncRedisClient:
    """Synchronous Redis client with dynamic in-memory fallback (Celery workers)."""

    def __init__(self):
        self._client = None
        self._use_mock = False
        self._mock_instance = SyncInMemoryRedis()
        try:
            self._client = sync_redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_timeout=1.0,
            )
            # Quick test connection
            self._client.ping()
        except Exception as e:
            logger.warning(
                f"Redis Sync Client unavailable at {settings.redis_url}: {e}. "
                "Falling back to in-memory mock SyncRedis."
            )
            self._use_mock = True
            self._client = None

    @property
    def client(self) -> Any:
        if self._use_mock:
            return self._mock_instance
        return self._client

    def get_json(self, key: str) -> Optional[Any]:
        if self._use_mock:
            return self._mock_instance.get_json(key)
        data = self._client.get(key)
        return json.loads(data) if data else None

    def set_json(self, key: str, value: Any, ttl: int = 3600):
        if self._use_mock:
            return self._mock_instance.set_json(key, value, ttl)
        self._client.set(key, json.dumps(value, default=str), ex=ttl)

    def sadd(self, key: str, *values):
        if self._use_mock:
            return self._mock_instance.sadd(key, *values)
        self._client.sadd(key, *values)

    def sismember(self, key: str, value: str) -> bool:
        if self._use_mock:
            return self._mock_instance.sismember(key, value)
        return bool(self._client.sismember(key, value))

    def scard(self, key: str) -> int:
        if self._use_mock:
            return self._mock_instance.scard(key)
        return self._client.scard(key)

    def publish(self, channel: str, message: str):
        if self._use_mock:
            return self._mock_instance.publish(channel, message)
        self._client.publish(channel, message)

    def delete(self, key: str):
        if self._use_mock:
            return self._mock_instance.delete(key)
        self._client.delete(key)


redis_client = RedisClient()
sync_redis_client = SyncRedisClient()
