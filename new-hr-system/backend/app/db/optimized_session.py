"""
Optimized database session management with connection pooling and performance optimizations.
"""
import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from sqlalchemy import create_engine, event, text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

from app.config import settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections with optimized pooling."""

    def __init__(self):
        self._sync_engine = None
        self._async_engine = None
        self._sync_session_factory = None
        self._async_session_factory = None
        self._pool_stats = {}

    def initialize(self):
        """Initialize database engines with optimized settings."""
        self._init_sync_engine()
        self._init_async_engine()
        self._setup_pool_events()

    def _init_sync_engine(self):
        """Initialize sync engine for migrations and sync operations."""
        sync_url = self._get_sync_url(settings.database_url)

        # Optimized pool settings for sync engine
        poolclass = QueuePool if not settings.debug else NullPool

        self._sync_engine = create_engine(
            sync_url,
            poolclass=poolclass,
            pool_size=5,  # Smaller pool for sync operations (mostly migrations)
            max_overflow=10,
            pool_pre_ping=True,
            pool_recycle=3600,  # Recycle connections after 1 hour
            pool_timeout=30,
            echo=settings.database_echo,
        )

        self._sync_session_factory = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self._sync_engine,
        )

    def _init_async_engine(self):
        """Initialize async engine for application operations."""
        # Optimized pool settings for high-concurrency async operations
        poolclass = QueuePool if not settings.debug else NullPool

        self._async_engine = create_async_engine(
            settings.database_url,
            poolclass=poolclass,
            pool_size=settings.database_pool_size,  # Default 10
            max_overflow=settings.database_max_overflow,  # Default 20
            pool_pre_ping=True,  # Verify connections before use
            pool_recycle=3600,  # Recycle connections after 1 hour
            pool_timeout=30,  # Wait up to 30 seconds for available connection
            echo=settings.database_echo,
        )

        self._async_session_factory = async_sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self._async_engine,
            class_=AsyncSession,
            expire_on_commit=False,  # Prevent lazy loading issues
        )

    def _setup_pool_events(self):
        """Setup event listeners for pool monitoring."""
        if self._async_engine:
            @event.listens_for(self._async_engine.sync_engine, "checkout")
            def on_checkout(dbapi_conn, connection_record, connection_proxy):
                self._pool_stats['checkouts'] = self._pool_stats.get('checkouts', 0) + 1

            @event.listens_for(self._async_engine.sync_engine, "checkin")
            def on_checkin(dbapi_conn, connection_record):
                self._pool_stats['checkins'] = self._pool_stats.get('checkins', 0) + 1

    def _get_sync_url(self, async_url: str) -> str:
        """Convert async database URL to sync equivalent."""
        replacements = {
            "+asyncpg": "",
            "+aiosqlite": "",
            "+aiomysql": "",
        }
        sync_url = async_url
        for old, new in replacements.items():
            sync_url = sync_url.replace(old, new)
        return sync_url

    @property
    def sync_engine(self):
        return self._sync_engine

    @property
    def async_engine(self):
        return self._async_engine

    @property
    def pool_stats(self) -> dict:
        """Get connection pool statistics."""
        stats = self._pool_stats.copy()
        if self._async_engine:
            pool = self._async_engine.pool
            stats.update({
                'size': pool.size() if hasattr(pool, 'size') else 0,
                'checked_in': pool.checkedin() if hasattr(pool, 'checkedin') else 0,
                'checked_out': pool.checkedout() if hasattr(pool, 'checkedout') else 0,
                'overflow': pool.overflow() if hasattr(pool, 'overflow') else 0,
            })
        return stats

    async def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            async with self._async_session_factory() as session:
                await session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    async def close(self):
        """Close all database connections."""
        if self._async_engine:
            await self._async_engine.dispose()
        if self._sync_engine:
            self._sync_engine.dispose()


# Global database manager instance
db_manager = DatabaseManager()


# Legacy session functions (for backward compatibility)
async def init_db() -> None:
    """Initialize database tables."""
    from app.models.base import Base
    db_manager.initialize()
    async with db_manager.async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables initialized")


async def close_db_connections() -> None:
    """Close all database connections."""
    await db_manager.close()
    logger.info("Database connections closed")


# Optimized session generators
async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Get optimized async database session with automatic retry."""
    if not db_manager.async_engine:
        db_manager.initialize()

    max_retries = 3
    retry_count = 0

    while retry_count < max_retries:
        async with db_manager._async_session_factory() as session:
            try:
                yield session
                await session.commit()
                return
            except Exception as e:
                await session.rollback()
                retry_count += 1
                if retry_count >= max_retries:
                    logger.error(f"Database transaction failed after {max_retries} retries: {e}")
                    raise
                logger.warning(f"Database transaction failed, retrying ({retry_count}/{max_retries}): {e}")
                await asyncio.sleep(0.1 * retry_count)  # Exponential backoff


def get_db():
    """Get sync database session (for backward compatibility)."""
    if not db_manager.sync_engine:
        db_manager.initialize()

    db = db_manager._sync_session_factory()
    try:
        yield db
    finally:
        db.close()


# Context managers for explicit session management
@asynccontextmanager
async def db_transaction():
    """Context manager for database transactions with automatic commit/rollback."""
    if not db_manager.async_engine:
        db_manager.initialize()

    async with db_manager._async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@asynccontextmanager
async def db_session():
    """Context manager for database sessions without automatic transaction."""
    if not db_manager.async_engine:
        db_manager.initialize()

    async with db_manager._async_session_factory() as session:
        yield session
