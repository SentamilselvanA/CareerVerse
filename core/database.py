"""
core/database.py
Shared async SQLAlchemy engine and session factory.
Both agents import `AsyncSessionLocal` and `Base` from here so all ORM
models live in the same metadata and share one connection pool.
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
    AsyncEngine,
)
from sqlalchemy.orm import DeclarativeBase

from core.config import settings


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""


def _create_engine() -> AsyncEngine:
    """Build the async engine from settings.

    Returns:
        A configured :class:`AsyncEngine` instance.
    """
    return create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_pre_ping=True,       # detect stale connections
        pool_size=10,
        max_overflow=20,
    )


engine: AsyncEngine = _create_engine()

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
)


async def create_all_tables() -> None:
    """Create all tables defined in Base.metadata.

    Intended for use in tests and initial setup scripts only.
    Production should use Alembic migrations.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_all_tables() -> None:
    """Drop all tables — test teardown only."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
