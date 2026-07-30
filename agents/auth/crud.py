"""
agents/auth/crud.py
Database operations for the users table.
No business logic — only raw DB reads and writes.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agents.auth.models import User


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """Fetch a user record by email address.

    Args:
        db: The active async database session.
        email: The email address to look up.

    Returns:
        The matching :class:`User` or None if not found.
    """
    result = await db.execute(select(User).where(User.email == email))
    return result.scalars().first()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Fetch a user record by primary key.

    Args:
        db: The active async database session.
        user_id: The user's primary key.

    Returns:
        The matching :class:`User` or None if not found.
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalars().first()


async def create_user(db: AsyncSession, full_name: str, email: str, hashed_password: str) -> User:
    """Insert a new user row and return the persisted instance.

    Args:
        db: The active async database session.
        full_name: The user's display name.
        email: The user's unique email address.
        hashed_password: A bcrypt hash of the user's password.

    Returns:
        The newly created :class:`User` with its auto-assigned ``id``.
    """
    user = User(full_name=full_name, email=email, hashed_password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def update_user_profile(db: AsyncSession, user_id: int, updates: dict) -> User:
    """Update select fields on a user record.

    Args:
        db: The active async database session.
        user_id: The user's primary key.
        updates: A dict of column values to update.

    Returns:
        The updated :class:`User` instance.
    """
    user = await get_user_by_id(db, user_id)
    if not user:
        return None
    for key, value in updates.items():
        if value is not None:
            setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user
