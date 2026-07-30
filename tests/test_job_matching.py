"""
tests/test_job_matching.py
Unit and integration tests for Agent 4 — Job Matching Agent.
"""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agents.job_matching.prompt import build_job_match_prompt
from agents.job_matching.ranking import rank_jobs, score_job
from agents.job_matching.schemas import JobMatchRequest, RawJob


# ── Schema validation ──────────────────────────────────────────────────────────

def test_request_rejects_empty_goal():
    """Blank career_goal must raise a validation error."""
    with pytest.raises(Exception):
        JobMatchRequest(user_id=1, career_goal="", skills=["Python"], experience="Fresher")


def test_request_rejects_empty_skills():
    """Empty skills list must raise a validation error."""
    with pytest.raises(Exception):
        JobMatchRequest(user_id=1, career_goal="Backend Dev", skills=[], experience="Fresher")


def test_valid_request_passes():
    """Valid input must construct without errors."""
    req = JobMatchRequest(
        user_id=1, career_goal="Backend Developer",
        skills=["Python", "FastAPI"], experience="Fresher", preferred_location="Remote",
    )
    assert req.preferred_location == "Remote"


# ── Ranking algorithm ──────────────────────────────────────────────────────────

def _req(**kwargs) -> JobMatchRequest:
    defaults = dict(user_id=1, career_goal="Backend Developer",
                    skills=["Python", "FastAPI", "SQL"], experience="Fresher",
                    preferred_location="Remote")
    defaults.update(kwargs)
    return JobMatchRequest(**defaults)


def test_perfect_skill_match():
    """100% skill overlap with matching title and location must score > 80."""
    job = RawJob(title="Junior Backend Developer", company="Acme",
                 location="Remote", skills=["Python", "FastAPI", "SQL"])
    score, missing = score_job(job, _req())
    assert score > 80
    assert missing == []


def test_partial_skill_match():
    """Partial overlap must score lower and list missing skills."""
    job = RawJob(title="Backend Developer", company="Acme",
                 location="Remote", skills=["Python", "Docker", "AWS"])
    score, missing = score_job(job, _req())
    assert 0 < score < 80
    assert "Docker" in missing
    assert "AWS" in missing


def test_location_mismatch_lowers_score():
    """On-site job must score lower than remote for a remote-preferring user."""
    remote = RawJob(title="Junior Dev", company="A", location="Remote", skills=["Python"])
    onsite = RawJob(title="Junior Dev", company="B", location="New York", skills=["Python"])
    score_r, _ = score_job(remote, _req())
    score_o, _ = score_job(onsite, _req())
    assert score_r > score_o


def test_rank_jobs_returns_top_n():
    """rank_jobs must return exactly top_n results sorted descending."""
    jobs = [
        RawJob(title="Junior Backend Dev", company=f"Co{i}", location="Remote",
               skills=["Python"] if i % 2 == 0 else ["Java"])
        for i in range(15)
    ]
    ranked = rank_jobs(jobs, _req(), top_n=10)
    assert len(ranked) == 10
    scores = [s for _, s, _ in ranked]
    assert scores == sorted(scores, reverse=True)


def test_rank_jobs_fewer_than_top_n():
    """rank_jobs must handle fewer jobs than top_n without error."""
    jobs = [RawJob(title="Dev", company="Co", location="Remote", skills=["Python"])]
    ranked = rank_jobs(jobs, _req(), top_n=10)
    assert len(ranked) == 1


# ── Prompt builder ─────────────────────────────────────────────────────────────

def test_prompt_contains_career_goal():
    """Career goal and skills must appear in the generated prompt."""
    prompt = build_job_match_prompt("Backend Developer", ["Python"], "Fresher", [])
    assert "Backend Developer" in prompt
    assert "Python" in prompt


def test_prompt_sanitizes_xss():
    """HTML special characters in user input must be escaped in the prompt."""
    prompt = build_job_match_prompt("<script>xss</script>", ["Python"], "Fresher", [])
    assert "<script>" not in prompt
    assert "&lt;script&gt;" in prompt


# ── API clients ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_fetch_all_jobs_handles_provider_failure():
    """One failing provider must not block others; result may be empty."""
    from agents.job_matching.api_clients import fetch_all_jobs

    with (
        patch("agents.job_matching.api_clients.fetch_remoteok", side_effect=Exception("timeout")),
        patch("agents.job_matching.api_clients.fetch_adzuna", return_value=[]),
        patch("agents.job_matching.api_clients.fetch_jooble", return_value=[]),
    ):
        result = await fetch_all_jobs("Backend Developer", "Remote")
        assert result == []


@pytest.mark.asyncio
async def test_fetch_all_jobs_deduplicates():
    """Identical jobs from multiple providers must be merged into one."""
    from agents.job_matching.api_clients import fetch_all_jobs

    duplicate = RawJob(title="Backend Dev", company="Acme", location="Remote")
    with (
        patch("agents.job_matching.api_clients.fetch_remoteok", return_value=[duplicate]),
        patch("agents.job_matching.api_clients.fetch_adzuna", return_value=[duplicate]),
        patch("agents.job_matching.api_clients.fetch_jooble", return_value=[]),
    ):
        result = await fetch_all_jobs("Backend Dev", "Remote")
        assert len(result) == 1


# ── Service integration (mocked) ──────────────────────────────────────────────

_MOCK_AI = [
    {
        "job_index": 1,
        "match_reason": "Strong Python skills",
        "gap_reason": "Missing Docker",
        "skills_to_learn": ["Docker"],
        "resume_tip": "Add FastAPI projects",
        "interview_tip": "Practice system design",
        "salary_estimate": "$70,000 - $90,000",
    }
]


@pytest.mark.asyncio
async def test_match_jobs_success():
    """Full workflow with mocked providers, LLM, and DB must return results."""
    from agents.job_matching.service import match_jobs

    request = JobMatchRequest(
        user_id=1, career_goal="Backend Developer",
        skills=["Python", "FastAPI"], experience="Fresher", preferred_location="Remote",
    )
    mock_db = AsyncMock()
    raw_job = RawJob(title="Junior Backend Developer", company="Acme",
                     location="Remote", skills=["Python", "FastAPI"], salary="$70k")

    with (
        patch("agents.job_matching.service.fetch_all_jobs", new_callable=AsyncMock, return_value=[raw_job]),
        patch("agents.job_matching.service.get_llm_client") as mock_factory,
        patch("agents.job_matching.service.crud.upsert_job", new_callable=AsyncMock,
              return_value=MagicMock(id=1, company="Acme", title="Junior Backend Developer",
                                    location="Remote", salary="$70k", url="")),
        patch("agents.job_matching.service.crud.save_matches", new_callable=AsyncMock),
    ):
        mock_llm = AsyncMock()
        mock_llm.generate.return_value = json.dumps(_MOCK_AI)
        mock_factory.return_value = mock_llm

        result = await match_jobs(request, mock_db)

    assert len(result.recommended_jobs) == 1
    assert result.recommended_jobs[0].company == "Acme"
    assert result.recommended_jobs[0].salary == "$70,000 - $90,000"


@pytest.mark.asyncio
async def test_match_jobs_no_jobs_found():
    """Empty provider results must raise ValueError."""
    from agents.job_matching.service import match_jobs

    request = JobMatchRequest(
        user_id=1, career_goal="Backend Developer",
        skills=["Python"], experience="Fresher",
    )
    mock_db = AsyncMock()

    with patch("agents.job_matching.service.fetch_all_jobs", new_callable=AsyncMock, return_value=[]):
        with pytest.raises(ValueError, match="No jobs found"):
            await match_jobs(request, mock_db)


@pytest.mark.asyncio
async def test_match_jobs_llm_failure_is_nonfatal():
    """LLM failure must not crash the pipeline — score-only results returned."""
    from agents.job_matching.service import match_jobs
    from core.exceptions import LLMError

    request = JobMatchRequest(
        user_id=1, career_goal="Backend Developer",
        skills=["Python"], experience="Fresher", preferred_location="Remote",
    )
    mock_db = AsyncMock()
    raw_job = RawJob(title="Junior Dev", company="Acme", location="Remote", skills=["Python"])

    with (
        patch("agents.job_matching.service.fetch_all_jobs", new_callable=AsyncMock, return_value=[raw_job]),
        patch("agents.job_matching.service.get_llm_client") as mock_factory,
        patch("agents.job_matching.service.crud.upsert_job", new_callable=AsyncMock,
              return_value=MagicMock(id=1)),
        patch("agents.job_matching.service.crud.save_matches", new_callable=AsyncMock),
    ):
        mock_llm = AsyncMock()
        mock_llm.generate.side_effect = LLMError("All providers failed")
        mock_factory.return_value = mock_llm

        result = await match_jobs(request, mock_db)

    # Should still return results with score-based reason
    assert len(result.recommended_jobs) == 1
    assert "%" in result.recommended_jobs[0].reason
