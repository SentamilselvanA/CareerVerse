from agents.job_matching.schemas import RawJob, JobMatchRequest

EXPERIENCE_KEYWORDS = {
    "fresher": ["fresher", "entry", "junior", "graduate", "intern", "0-1", "0-2"],
    "junior": ["junior", "entry", "1-2", "1-3"],
    "mid": ["mid", "2-4", "3-5", "intermediate"],
    "senior": ["senior", "lead", "5+", "principal"],
}


def _skill_score(user_skills: list[str], job_skills: list[str]) -> tuple[float, list[str]]:
    """Returns (match_ratio 0-1, missing_skills)."""
    if not job_skills:
        return 0.5, []
    user_lower = {s.lower() for s in user_skills}
    job_lower = [s.lower() for s in job_skills]
    matched = sum(1 for s in job_lower if s in user_lower)
    missing = [s for s in job_skills if s.lower() not in user_lower]
    return matched / len(job_lower), missing


def _experience_score(user_exp: str, job_title: str) -> float:
    user_level = user_exp.lower()
    title_lower = job_title.lower()
    keywords = EXPERIENCE_KEYWORDS.get(user_level, EXPERIENCE_KEYWORDS["fresher"])
    return 1.0 if any(k in title_lower for k in keywords) else 0.5


def _location_score(preferred: str, job_location: str) -> float:
    if preferred.lower() == "remote" and "remote" in job_location.lower():
        return 1.0
    if preferred.lower() in job_location.lower():
        return 1.0
    return 0.3


def score_job(job: RawJob, request: JobMatchRequest) -> tuple[float, list[str]]:
    """Compute weighted final score and return (score 0-100, missing_skills)."""
    skill_ratio, missing = _skill_score(request.skills, job.skills)
    exp_ratio = _experience_score(request.experience, job.title)
    loc_ratio = _location_score(request.preferred_location, job.location)

    # Weights: skill 70%, experience 20%, location 10%
    final = (skill_ratio * 0.70 + exp_ratio * 0.20 + loc_ratio * 0.10) * 100
    return round(final, 1), missing


def rank_jobs(jobs: list[RawJob], request: JobMatchRequest, top_n: int = 10) -> list[tuple[RawJob, float, list[str]]]:
    """Score all jobs and return top N sorted descending."""
    scored = [(job, *score_job(job, request)) for job in jobs]
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_n]
