"""
agents/auth/service.py
Authentication business logic: register, login, token refresh.
All DB access is delegated to crud.py; all crypto to core/security.py.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from agents.auth import crud
from agents.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UpdateProfileRequest, UserResponse
from core.exceptions import AuthenticationError, ConflictError, NotFoundError
from core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    hash_password,
    verify_password,
)


async def register_user(request: RegisterRequest, db: AsyncSession) -> TokenResponse:
    """Create a new user account and return tokens.

    Args:
        request: Validated registration payload.
        db: The active async database session.

    Returns:
        A :class:`TokenResponse` with fresh access and refresh tokens.

    Raises:
        ConflictError: If the email address is already registered.
    """
    existing = await crud.get_user_by_email(db, request.email)
    if existing:
        raise ConflictError(f"Email '{request.email}' is already registered")

    hashed = hash_password(request.password)
    user = await crud.create_user(db, request.full_name, request.email, hashed)
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


async def login_user(request: LoginRequest, db: AsyncSession) -> TokenResponse:
    """Authenticate a user and return tokens.

    Args:
        request: Validated login payload.
        db: The active async database session.

    Returns:
        A :class:`TokenResponse` with fresh access and refresh tokens.

    Raises:
        AuthenticationError: If the email is not found or the password is wrong.
    """
    user = await crud.get_user_by_email(db, request.email)
    if not user or not verify_password(request.password, user.hashed_password):
        raise AuthenticationError("Invalid email or password")
    if not user.is_active:
        raise AuthenticationError("Account is disabled")
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


async def refresh_tokens(refresh_token: str, db: AsyncSession) -> TokenResponse:
    """Issue new token pair from a valid refresh token.

    Args:
        refresh_token: The raw JWT refresh token string.
        db: The active async database session.

    Returns:
        A :class:`TokenResponse` with a new access and refresh token pair.

    Raises:
        AuthenticationError: If the refresh token is invalid or the user no longer exists.
    """
    payload = decode_access_token(refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise AuthenticationError("Invalid or expired refresh token")

    user_id = int(payload["sub"])
    user = await crud.get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise AuthenticationError("User not found or inactive")

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


async def update_profile(user_id: int, request: UpdateProfileRequest, db: AsyncSession) -> UserResponse:
    """Update a user's profile fields.

    Args:
        user_id: The authenticated user's id.
        request: The fields to update.
        db: The active async database session.

    Returns:
        The updated :class:`UserResponse`.

    Raises:
        NotFoundError: If the user does not exist.
    """
    updates = {}
    if request.full_name is not None:
        updates["full_name"] = request.full_name
    if request.skills is not None:
        updates["skills"] = request.skills
    if request.career_goal is not None:
        updates["career_goal"] = request.career_goal

    user = await crud.update_user_profile(db, user_id, updates)
    if not user:
        raise NotFoundError("User not found")
    return UserResponse.model_validate(user)
