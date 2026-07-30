from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from agents.learning_path.database import get_db
from agents.learning_path.schemas import (
    LearningPathRequest,
    LearningPathResponse,
    ModuleSchema,
    ProgressUpdateRequest,
    ProgressResponse,
)
from agents.learning_path import service, crud
from core.exceptions import LLMError

router = APIRouter()


@router.post("/generate", response_model=LearningPathResponse, status_code=status.HTTP_201_CREATED)
async def generate(request: LearningPathRequest, db: AsyncSession = Depends(get_db)):
    """Generate a personalized learning roadmap for the user."""
    try:
        return await service.generate_learning_path(request, db)
    except LLMError:
        raise  # handled by CareerVerseError exception handler → 503
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{user_id}", response_model=LearningPathResponse)
async def get_path(user_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieve the latest learning path for a user."""
    path = await crud.get_learning_path_by_user(db, user_id)
    if not path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found")
    # Reconstruct response from DB record
    return LearningPathResponse(
        career_goal=path.career_goal,
        estimated_duration=path.duration,
        roadmap=[
            ModuleSchema(
                week=m.week,
                skill=m.skill,
                objective=m.objective or "",
                topics=m.topics or [],
                resources=m.resources or [],
                practice=m.practice or [],
                mini_project=m.mini_project or "",
                estimated_hours=int(m.hours) if m.hours else 10,
                difficulty=m.difficulty or "Beginner",
                motivational_tip=m.motivational_tip or "Keep improving your skills",
            )
            for m in path.modules
        ],
    )


@router.put("/progress", response_model=ProgressResponse)
async def update_progress(request: ProgressUpdateRequest, db: AsyncSession = Depends(get_db)):
    """Update module completion progress."""
    return await crud.upsert_progress(db, request)


@router.delete("/{path_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_path(path_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a learning path by ID."""
    deleted = await crud.delete_learning_path(db, path_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found")
