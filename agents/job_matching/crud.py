from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from agents.job_matching.models import Job, UserMatch, SavedJob
from agents.job_matching.schemas import BookmarkResponse, RawJob, JobResult


async def upsert_job(db: AsyncSession, raw: RawJob) -> Job:
    result = await db.execute(
        select(Job).where(Job.title == raw.title, Job.company == raw.company)
    )
    job = result.scalars().first()
    if not job:
        job = Job(
            title=raw.title,
            company=raw.company,
            location=raw.location,
            salary=raw.salary,
            skills=raw.skills,
            url=raw.url,
        )
        db.add(job)
        await db.flush()
    return job


async def save_matches(
    db: AsyncSession,
    user_id: int,
    matches: list[tuple[Job, float, list[str], str]],
) -> None:
    for job, score, missing_skills, ai_reason in matches:
        db.add(UserMatch(
            user_id=user_id,
            job_id=job.id,
            match_percentage=score,
            reason=f"Match score: {score}%",
            missing_skills=missing_skills,
            ai_reason=ai_reason,
        ))
    await db.commit()


async def get_recommended_jobs(db: AsyncSession, user_id: int) -> list[UserMatch]:
    result = await db.execute(
        select(UserMatch)
        .where(UserMatch.user_id == user_id)
        .options(selectinload(UserMatch.job))
        .order_by(UserMatch.match_percentage.desc())
        .limit(10)
    )
    return result.scalars().all()


async def bookmark_job(db: AsyncSession, user_id: int, job_id: int) -> BookmarkResponse:
    saved = SavedJob(user_id=user_id, job_id=job_id)
    db.add(saved)
    await db.commit()
    await db.refresh(saved)
    return BookmarkResponse(id=saved.id, user_id=saved.user_id, job_id=saved.job_id)


async def delete_bookmark(db: AsyncSession, bookmark_id: int) -> bool:
    result = await db.execute(select(SavedJob).where(SavedJob.id == bookmark_id))
    saved = result.scalars().first()
    if not saved:
        return False
    await db.delete(saved)
    await db.commit()
    return True
