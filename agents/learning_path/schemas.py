from pydantic import BaseModel, Field, field_validator


class LearningPathRequest(BaseModel):
    user_id: int
    career_goal: str
    current_skills: list[str]
    # Accept both "missing_skills" (original) and "skills_to_learn" (frontend)
    missing_skills: list[str] = Field(default=[], alias="missing_skills")
    skills_to_learn: list[str] = Field(default=[], alias="skills_to_learn")

    model_config = {"populate_by_name": True}

    @field_validator("career_goal")
    @classmethod
    def career_goal_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("career_goal cannot be empty")
        return v.strip()

    def model_post_init(self, __context) -> None:
        """Merge skills_to_learn into missing_skills so the rest of the pipeline
        only needs to reference missing_skills."""
        if not self.missing_skills and self.skills_to_learn:
            self.missing_skills = self.skills_to_learn

    @field_validator("missing_skills", mode="after")
    @classmethod
    def missing_skills_not_empty(cls, v: list[str]) -> list[str]:
        # Validation runs before model_post_init, so we allow empty here
        # and let model_post_init merge skills_to_learn before use.
        return v


class ResourceSchema(BaseModel):
    title: str
    type: str = "Resource"
    url: str = ""


class ModuleSchema(BaseModel):
    week: int
    skill: str
    objective: str = ""
    topics: list[str] = []
    resources: list[ResourceSchema] = []
    practice: list[str] = []
    mini_project: str = ""
    estimated_hours: int = 10
    difficulty: str = "Beginner"
    motivational_tip: str = "Keep improving your skills"


class LearningPathResponse(BaseModel):
    career_goal: str = ""
    # LLMs sometimes return an integer (e.g. 24) instead of "24 weeks"
    estimated_duration: str = "8 weeks"
    roadmap: list[ModuleSchema]

    @field_validator("estimated_duration", mode="before")
    @classmethod
    def coerce_duration_to_str(cls, v) -> str:
        """Accept int or str; always store as a string like '24 weeks'."""
        if isinstance(v, int):
            return f"{v} weeks"
        return str(v)


class ProgressUpdateRequest(BaseModel):
    user_id: int
    module_id: int
    completed: bool
    percentage: float


class ProgressResponse(BaseModel):
    id: int
    user_id: int
    module_id: int
    completed: bool
    percentage: float

    model_config = {"from_attributes": True}
