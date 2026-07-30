"""
core/dependencies.py
FastAPI dependency providers.
Routers use `Depends(get_db)` and `Depends(get_current_user)` — never
instantiate sessions or decode tokens themselves.
"""

from typing import AsyncGenerator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import AsyncSessionLocal
from core.security import decode_access_token

_bearer = HTTPBearer(auto_error=True)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session and guarantee cleanup.

    Yields:
        An :class:`AsyncSession` bound to the shared engine.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> int:
    """Decode the Bearer JWT and return the authenticated user's ID.

    Args:
        credentials: Injected by FastAPI from the Authorization header.

    Returns:
        The integer user ID stored in the token's ``sub`` claim.

    Raises:
        HTTPException: 401 if the token is missing, expired, or invalid.
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id: int | None = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject claim",
        )
    return int(user_id)
