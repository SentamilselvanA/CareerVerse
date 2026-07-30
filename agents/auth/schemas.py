"""
agents/auth/schemas.py
Pydantic v2 request/response models for authentication endpoints.
"""

import re

from pydantic import BaseModel, EmailStr, field_validator


class RegisterRequest(BaseModel):
    """Payload for POST /auth/register."""

    full_name: str
    email: EmailStr
    password: str

    @field_validator("full_name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        """Reject blank full_name values."""
        if not v.strip():
            raise ValueError("full_name cannot be empty")
        return v.strip()

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        """Enforce minimum password requirements.

        Password must be at least 8 characters and contain at least one digit.
        """
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        return v


class LoginRequest(BaseModel):
    """Payload for POST /auth/login."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Returned after successful login or token refresh."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Payload for POST /auth/refresh."""

    refresh_token: str


class UserResponse(BaseModel):
    """Public user representation."""

    id: int
    full_name: str
    email: str
    is_active: bool
    skills: list[str] = []
    career_goal: str | None = None

    model_config = {"from_attributes": True}


class UpdateProfileRequest(BaseModel):
    """Payload for PUT /auth/profile."""

    full_name: str | None = None
    skills: list[str] | None = None
    career_goal: str | None = None
