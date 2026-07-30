from datetime import datetime
from sqlalchemy import Integer, String, Text, Float, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import Base


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    career_goal: Mapped[str] = mapped_column(String(255), nullable=False)
    duration: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    modules: Mapped[list["LearningModule"]] = relationship("LearningModule", back_populates="path", cascade="all, delete-orphan", lazy="raise")


class LearningModule(Base):
    __tablename__ = "learning_modules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    learning_path_id: Mapped[int] = mapped_column(Integer, ForeignKey("learning_paths.id"), nullable=False)
    week: Mapped[int] = mapped_column(Integer, nullable=False)
    skill: Mapped[str] = mapped_column(String(100), nullable=False)
    objective: Mapped[str] = mapped_column(Text, default="")
    topics: Mapped[list] = mapped_column(JSON, default=list)
    resources: Mapped[list] = mapped_column(JSON, default=list)
    practice: Mapped[list] = mapped_column(JSON, default=list)
    mini_project: Mapped[str] = mapped_column(Text, default="")
    hours: Mapped[float] = mapped_column(Float, default=0)
    difficulty: Mapped[str] = mapped_column(String(50), default="Beginner")
    motivational_tip: Mapped[str] = mapped_column(Text, default="Keep improving your skills")
    status: Mapped[str] = mapped_column(String(50), default="pending")

    path: Mapped["LearningPath"] = relationship("LearningPath", back_populates="modules", lazy="raise")
    progress: Mapped[list["Progress"]] = relationship("Progress", back_populates="module", cascade="all, delete-orphan", lazy="raise")


class Progress(Base):
    __tablename__ = "progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    module_id: Mapped[int] = mapped_column(Integer, ForeignKey("learning_modules.id"), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    percentage: Mapped[float] = mapped_column(Float, default=0.0)

    module: Mapped["LearningModule"] = relationship("LearningModule", back_populates="progress", lazy="raise")
