"""
alembic/env.py
Alembic migration environment — configured for async SQLAlchemy.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

# Import shared Base first, then every model module so all table
# definitions are registered in Base.metadata before autogenerate runs.
from core.database import Base
from core.config import settings

import agents.auth.models          # noqa: F401  — registers users
import agents.learning_path.models # noqa: F401  — registers learning_paths, learning_modules, progress
import agents.job_matching.models  # noqa: F401  — registers jobs, user_matches, saved_jobs

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Emit SQL to stdout without a live DB connection."""
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def _run_async_migrations() -> None:
    """Run migrations against a live async engine.

    The configure() call and run_migrations() call MUST use the same
    connection object.  The previous implementation opened a second
    engine.begin() block for run_migrations(), which gave Alembic a
    different connection than the one it configured — so DDL was never
    executed.  This version passes the single connection through both
    steps via a nested run_sync callback.
    """
    engine = create_async_engine(settings.database_url, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(_run_sync_migrations)

    await engine.dispose()


def _run_sync_migrations(sync_conn) -> None:
    """Configure Alembic context and run migrations on *sync_conn*.

    Called inside ``run_sync`` so Alembic receives a plain synchronous
    DBAPI connection, which is what it expects.
    """
    context.configure(
        connection=sync_conn,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Entry point for online migration mode."""
    asyncio.run(_run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
