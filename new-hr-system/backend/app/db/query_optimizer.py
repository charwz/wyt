"""
Database query optimization utilities for N+1 prevention and batch operations.
"""
import asyncio
from collections import defaultdict
from typing import Any, Callable, Dict, Generic, List, Optional, TypeVar, Union

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload, contains_eager

T = TypeVar('T')


class BatchLoader(Generic[T]):
    """
    Intelligent batch loader to prevent N+1 query problems.

    Usage:
        loader = BatchLoader(Salary, 'employee_id')
        salaries = await loader.load_many(db, employee_ids)
    """

    def __init__(
        self,
        model_class: type,
        key_column: str,
        eager_loads: Optional[List] = None
    ):
        self.model_class = model_class
        self.key_column = key_column
        self.eager_loads = eager_loads or []
        self._cache: Dict[Any, List[T]] = {}

    async def load_many(
        self,
        db: AsyncSession,
        keys: List[Any],
        use_cache: bool = True
    ) -> Dict[Any, List[T]]:
        """
        Load records for multiple keys in a single query.

        Returns:
            Dictionary mapping keys to lists of records
        """
        if not keys:
            return {}

        # Check cache for already loaded keys
        cached_results = {}
        keys_to_fetch = []

        if use_cache:
            for key in keys:
                if key in self._cache:
                    cached_results[key] = self._cache[key]
                else:
                    keys_to_fetch.append(key)
        else:
            keys_to_fetch = keys

        if not keys_to_fetch:
            return cached_results

        # Build optimized query with all keys
        key_column_attr = getattr(self.model_class, self.key_column)
        query = select(self.model_class).where(key_column_attr.in_(keys_to_fetch))

        # Add eager loads to prevent additional queries
        for load_option in self.eager_loads:
            query = query.options(load_option)

        # Execute single query
        result = await db.execute(query)
        records = result.scalars().all()

        # Group results by key
        fetched_results: Dict[Any, List[T]] = defaultdict(list)
        for record in records:
            key = getattr(record, self.key_column)
            fetched_results[key].append(record)

        # Update cache
        if use_cache:
            for key, records_list in fetched_results.items():
                self._cache[key] = records_list

        # Merge cached and fetched results
        all_results = {**cached_results, **dict(fetched_results)}

        # Ensure all requested keys are in result (may be empty lists)
        for key in keys:
            if key not in all_results:
                all_results[key] = []

        return all_results

    async def load_one(
        self,
        db: AsyncSession,
        key: Any,
        use_cache: bool = True
    ) -> Optional[List[T]]:
        """Load records for a single key."""
        results = await self.load_many(db, [key], use_cache)
        return results.get(key, [])

    def invalidate(self, key: Optional[Any] = None):
        """Invalidate cache entries."""
        if key is None:
            self._cache.clear()
        else:
            self._cache.pop(key, None)


class QueryOptimizer:
    """Query optimization utilities."""

    @staticmethod
    def add_selectinload(query, *paths: str):
        """
        Add selectinload for multiple relationship paths.

        This prevents N+1 queries by loading related data in a single additional query.
        """
        for path in paths:
            parts = path.split('.')
            load_opt = selectinload(getattr(parts[0], parts[1]) if len(parts) == 2 else parts[0])

            # Chain nested loads
            for i in range(2, len(parts)):
                load_opt = load_opt.selectinload(getattr(parts[i-1], parts[i]))

            query = query.options(load_opt)

        return query

    @staticmethod
    def add_joinedload(query, *paths: str):
        """Add joinedload for single-query loading of related data."""
        for path in paths:
            parts = path.split('.')
            load_opt = joinedload(getattr(parts[0], parts[1]) if len(parts) == 2 else parts[0])

            for i in range(2, len(parts)):
                load_opt = load_opt.joinedload(getattr(parts[i-1], parts[i]))

            query = query.options(load_opt)

        return query


# Decorator for automatic caching of function results
def cached_query(
    ttl: int = 300,
    key_prefix: str = None,
    cache_null: bool = False,
    invalidate_on: List[str] = None
):
    """
    Decorator for caching database query results.

    Args:
        ttl: Time to live in seconds
        key_prefix: Custom prefix for cache key
        cache_null: Whether to cache None results
        invalidate_on: List of events that invalidate this cache
    """
    def decorator(func: Callable) -> Callable:
        prefix = key_prefix or func.__name__

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            from app.db.cache import cache_manager, generate_cache_key

            # Generate cache key
            cache_key = generate_cache_key(prefix, *args, **kwargs)

            # Try to get from cache
            cached_value = await cache_manager.get(cache_key)
            if cached_value is not None or (cached_value is None and cache_null):
                return cached_value

            # Execute function
            result = await func(*args, **kwargs)

            # Cache result
            if result is not None or cache_null:
                await cache_manager.set(cache_key, result, ttl=ttl)

            return result

        return async_wrapper
    return decorator


# Batch processing utilities
async def batch_process(
    items: List[T],
    processor: Callable[[T], Any],
    batch_size: int = 100,
    concurrency: int = 5
) -> List[Any]:
    """
    Process items in batches with controlled concurrency.

    This is useful for bulk operations like bulk inserts or updates.
    """
    semaphore = asyncio.Semaphore(concurrency)
    results = []

    async def process_with_limit(item: T) -> Any:
        async with semaphore:
            return await processor(item)

    # Process in batches
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_results = await asyncio.gather(
            *[process_with_limit(item) for item in batch],
            return_exceptions=True
        )
        results.extend(batch_results)

    return results
