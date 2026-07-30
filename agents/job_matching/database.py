"""
agents/job_matching/database.py
Re-exports the shared engine, session factory, and Base from core.database.
"""

from core.database import AsyncSessionLocal, Base, engine  # noqa: F401

__all__ = ["engine", "AsyncSessionLocal", "Base"]


async def get_db():
    """Yield an async session — delegates to core.dependencies.get_db."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
