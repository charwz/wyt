"""
Multi-level caching system with Redis and in-memory support.
"""
import asyncio
import hashlib
import json
import pickle
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass
from enum import Enum
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import aioredis
from app.config import settings

# In-memory cache storage
_memory_cache: Dict[str, 'CacheEntry'] = {}
_cache_lock = asyncio.Lock()


class CacheLevel(Enum):
    """Cache level enumeration."""
    MEMORY = "memory"      # L1: In-memory cache
    REDIS = "redis"        # L2: Redis cache
    PERSISTENT = "db"      # L3: Database (no caching)


@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    value: Any
    expires_at: float
    created_at: float
    access_count: int = 0
    last_accessed: float = 0

    def is_expired(self) -> bool:
        """Check if entry is expired."""
        return time.time() > self.expires_at

    def touch(self):
        """Update access metadata."""
        self.access_count += 1
        self.last_accessed = time.time()


class CacheManager:
    """Multi-level cache manager with intelligent caching strategies."""

    def __init__(self):
        self._redis: Optional[aioredis.Redis] = None
        self._redis_available = False
        self._stats = {
            'memory_hits': 0,
            'memory_misses': 0,
            'redis_hits': 0,
            'redis_misses': 0,
            'db_queries': 0,
        }

    async def initialize(self):
        """Initialize cache manager with Redis connection."""
        if settings.redis_url:
            try:
                self._redis = await aioredis.from_url(
                    settings.redis_url,
                    encoding='utf-8',
                    decode_responses=False,
                    max_connections=50,
                    socket_keepalive=True,
                    socket_keepalive_options={},
                )
                # Test connection
                await self._redis.ping()
                self._redis_available = True
                print(f"✅ Redis cache connected: {settings.redis_url}")
            except Exception as e:
                print(f"⚠️ Redis unavailable, using memory cache only: {e}")
                self._redis_available = False

    async def close(self):
        """Close cache connections."""
        if self._redis:
            await self._redis.close()

    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate cache key from arguments."""
        key_parts = [prefix]

        # Add positional args
        for arg in args:
            key_parts.append(str(arg))

        # Add keyword args (sorted for consistency)
        for k in sorted(kwargs.keys()):
            key_parts.append(f"{k}={kwargs[k]}")

        key = ":".join(key_parts)

        # Hash if too long
        if len(key) > 200:
            key_hash = hashlib.md5(key.encode()).hexdigest()
            key = f"{prefix}:hash:{key_hash}"

        return key

    async def get(
        self,
        key: str,
        default: Any = None,
        level: CacheLevel = CacheLevel.REDIS
    ) -> Any:
        """Get value from cache with multi-level lookup."""
        # Try memory cache first (L1)
        if key in _memory_cache:
            entry = _memory_cache[key]
            if not entry.is_expired():
                entry.touch()
                self._stats['memory_hits'] += 1
                return entry.value
            else:
                # Expired, remove it
                del _memory_cache[key]

        self._stats['memory_misses'] += 1

        # Try Redis (L2)
        if level in (CacheLevel.REDIS, CacheLevel.PERSISTENT) and self._redis_available:
            try:
                data = await self._redis.get(key)
                if data:
                    value = pickle.loads(data)
                    self._stats['redis_hits'] += 1

                    # Backfill to memory cache
                    await self.set(key, value, ttl=60, level=CacheLevel.MEMORY)

                    return value
            except Exception as e:
                logger.warning(f"Redis get error for key {key}: {e}")

            self._stats['redis_misses'] += 1

        return default

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = 3600,
        level: CacheLevel = CacheLevel.REDIS
    ) -> bool:
        """Set value in cache."""
        try:
            expires_at = time.time() + ttl

            # Always set in memory for fast access
            if level in (CacheLevel.MEMORY, CacheLevel.REDIS):
                entry = CacheEntry(
                    value=value,
                    expires_at=expires_at,
                    created_at=time.time()
                )
                _memory_cache[key] = entry

            # Set in Redis if requested
            if level in (CacheLevel.REDIS, CacheLevel.PERSISTENT) and self._redis_available:
                try:
                    data = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
                    await self._redis.setex(key, ttl, data)
                except Exception as e:
                    logger.warning(f"Redis set error for key {key}: {e}")

            return True
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from all cache levels."""
        # Delete from memory
        if key in _memory_cache:
            del _memory_cache[key]

        # Delete from Redis
        if self._redis_available:
            try:
                await self._redis.delete(key)
            except Exception as e:
                logger.warning(f"Redis delete error for key {key}: {e}")

        return True

    async def clear(self, pattern: str = None) -> bool:
        """Clear cache entries matching pattern."""
        # Clear memory cache
        global _memory_cache
        if pattern:
            keys_to_delete = [k for k in _memory_cache.keys() if pattern in k]
            for key in keys_to_delete:
                del _memory_cache[key]
        else:
            _memory_cache.clear()

        # Clear Redis
        if self._redis_available:
            try:
                if pattern:
                    keys = await self._redis.keys(f"*{pattern}*")
                    if keys:
                        await self._redis.delete(*keys)
                else:
                    await self._redis.flushdb()
            except Exception as e:
                logger.warning(f"Redis clear error: {e}")

        return True

    def get_stats(self) -> dict:
        """Get cache statistics."""
        return {
            **self._stats,
            'memory_entries': len(_memory_cache),
            'memory_size_bytes': sum(len(str(v.value)) for v in _memory_cache.values()),
        }


# Global cache manager instance
cache_manager = CacheManager()


# Convenience functions for direct use
async def cache_get(key: str, default: Any = None) -> Any:
    """Get value from cache."""
    return await cache_manager.get(key, default)


async def cache_set(key: str, value: Any, ttl: int = 3600) -> bool:
    """Set value in cache."""
    return await cache_manager.set(key, value, ttl)


async def cache_delete(key: str) -> bool:
    """Delete value from cache."""
    return await cache_manager.delete(key)


# Decorator for caching function results
def cached(ttl: int = 3600, key_prefix: str = None, level: CacheLevel = CacheLevel.REDIS):
    """Decorator to cache function results."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Generate cache key
            prefix = key_prefix or func.__name__
            cache_key = cache_manager._generate_key(prefix, *args, **kwargs)

            # Try to get from cache
            cached_value = await cache_manager.get(cache_key, level=level)
            if cached_value is not None:
                return cached_value

            # Execute function
            result = await func(*args, **kwargs)

            # Store in cache
            await cache_manager.set(cache_key, result, ttl=ttl, level=level)

            return result

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # For sync functions, we can't cache async, so just execute
            return func(*args, **kwargs)

        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator


# Cache invalidation helpers
async def invalidate_salary_cache(employee_id: int = None, year_month: str = None):
    """Invalidate salary-related cache entries."""
    patterns = []

    if employee_id:
        patterns.append(f"salary:employee:{employee_id}")

    if year_month:
        patterns.append(f"salary:month:{year_month}")

    # Also invalidate summary caches
    patterns.append("salary:summary")
    patterns.append("salary:stats")

    for pattern in patterns:
        await cache_manager.clear(pattern=pattern)


# Background cache warming
async def warm_cache():
    """Warm up cache with frequently accessed data."""
    logger.info("Starting cache warming...")

    # This would typically load frequently accessed data
    # For now, just log that the function was called
    logger.info("Cache warming completed")
