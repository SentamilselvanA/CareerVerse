"""
agents/learning_path/database.py
Re-exports the shared engine, session factory, and Base from core.database.
Kept as a thin shim so existing imports inside this agent continue to work.
"""

from core.database import AsyncSessionLocal, Base, engine  # noqa: F401

__all__ = ["engine", "AsyncSessionLocal", "Base"]


async def get_db():
    """Yield an async session — delegates to core.dependencies.get_db.

    Prefer importing ``get_db`` from ``core.dependencies`` in routers.
    This function exists for backward compatibility.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
