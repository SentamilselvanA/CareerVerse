from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from agents.job_matching.database import get_db
from agents.job_matching.schemas import (
    JobMatchRequest,
    JobMatchResponse,
    BookmarkRequest,
    BookmarkResponse,
    JobResult,
)
from agents.job_matching import service, crud

router = APIRouter()


@router.post("/match", response_model=JobMatchResponse, status_code=status.HTTP_200_OK)
async def match_jobs(request: JobMatchRequest, db: AsyncSession = Depends(get_db)):
    """Match user profile against live job listings and return ranked results."""
    try:
        return await service.match_jobs(request, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/recommended/{user_id}", response_model=JobMatchResponse)
async def get_recommended(user_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieve previously matched jobs for a user."""
    matches = await crud.get_recommended_jobs(db, user_id)
    if not matches:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No job matches found for this user")
    jobs = [
        JobResult(
            company=m.job.company,
            position=m.job.title,
            match_percentage=m.match_percentage,
            salary=m.job.salary,
            location=m.job.location,
            missing_skills=m.missing_skills or [],
            reason=m.ai_reason or m.reason,
            url=m.job.url,
        )
        for m in matches
    ]
    return JobMatchResponse(recommended_jobs=jobs)


@router.post("/bookmark", response_model=BookmarkResponse, status_code=status.HTTP_201_CREATED)
async def bookmark(request: BookmarkRequest, db: AsyncSession = Depends(get_db)):
    """Bookmark a job for a user."""
    return await crud.bookmark_job(db, request.user_id, request.job_id)


@router.delete("/bookmark/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_bookmark(bookmark_id: int, db: AsyncSession = Depends(get_db)):
    """Remove a bookmarked job."""
    deleted = await crud.delete_bookmark(db, bookmark_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
