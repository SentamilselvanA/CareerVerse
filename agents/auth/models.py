"""
agents/auth/models.py
SQLAlchemy ORM model for the users table.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class User(Base):
    """Registered application user."""

    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_users_email"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    career_goal: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
