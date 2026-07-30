from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from agents.learning_path.models import LearningPath, LearningModule, Progress
from agents.learning_path.schemas import LearningPathResponse, ProgressResponse, ProgressUpdateRequest


async def save_learning_path(db: AsyncSession, user_id: int, response: LearningPathResponse) -> None:
    path = LearningPath(
        user_id=user_id,
        career_goal=response.career_goal,
        duration=response.estimated_duration,
    )
    db.add(path)
    await db.flush()

    for module in response.roadmap:
        db.add(LearningModule(
            learning_path_id=path.id,
            week=module.week,
            skill=module.skill,
            objective=module.objective,
            topics=module.topics,
            resources=[r.model_dump() for r in module.resources],
            practice=module.practice,
            mini_project=module.mini_project,
            hours=module.estimated_hours,
            difficulty=module.difficulty,
            motivational_tip=module.motivational_tip,
        ))

    await db.commit()


async def get_learning_path_by_user(db: AsyncSession, user_id: int) -> LearningPath | None:
    result = await db.execute(
        select(LearningPath)
        .where(LearningPath.user_id == user_id)
        .options(selectinload(LearningPath.modules))
        .order_by(LearningPath.created_at.desc())
    )
    return result.scalars().first()


async def upsert_progress(db: AsyncSession, req: ProgressUpdateRequest) -> Progress:
    result = await db.execute(
        select(Progress).where(
            Progress.user_id == req.user_id,
            Progress.module_id == req.module_id,
        )
    )
    progress = result.scalars().first()
    if progress:
        progress.completed = req.completed
        progress.percentage = req.percentage
    else:
        progress = Progress(
            user_id=req.user_id,
            module_id=req.module_id,
            completed=req.completed,
            percentage=req.percentage,
        )
        db.add(progress)
    await db.commit()
    await db.refresh(progress)
    return ProgressResponse(
        id=progress.id,
        user_id=progress.user_id,
        module_id=progress.module_id,
        completed=progress.completed,
        percentage=progress.percentage,
    )


async def delete_learning_path(db: AsyncSession, path_id: int) -> bool:
    result = await db.execute(select(LearningPath).where(LearningPath.id == path_id))
    path = result.scalars().first()
    if not path:
        return False
    await db.delete(path)
    await db.commit()
    return True
