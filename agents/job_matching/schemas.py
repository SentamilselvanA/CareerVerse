from pydantic import BaseModel, field_validator
from typing import Optional


class JobMatchRequest(BaseModel):
    user_id: int
    career_goal: str
    skills: list[str]
    experience: str
    preferred_location: str = "Remote"

    @field_validator("career_goal")
    @classmethod
    def goal_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("career_goal cannot be empty")
        return v.strip()

    @field_validator("skills")
    @classmethod
    def skills_not_empty(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("skills list cannot be empty")
        return v


class JobResult(BaseModel):
    company: str
    position: str
    match_percentage: float
    salary: str
    location: str
    missing_skills: list[str]
    reason: str
    url: str = ""
    apply_link: str = ""


class JobMatchResponse(BaseModel):
    recommended_jobs: list[JobResult]


class BookmarkRequest(BaseModel):
    user_id: int
    job_id: int


class BookmarkResponse(BaseModel):
    id: int
    user_id: int
    job_id: int

    model_config = {"from_attributes": True}


class RawJob(BaseModel):
    """Internal model for jobs fetched from external APIs."""
    title: str
    company: str
    location: str
    salary: str = "Not specified"
    skills: list[str] = []
    url: str = ""
    source: str = ""
