"""
tests/test_learning_path.py
Unit and integration tests for Agent 3 — Learning Path Planner.
"""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agents.learning_path.crud import delete_learning_path
from agents.learning_path.prompt import build_learning_path_prompt
from agents.learning_path.schemas import LearningPathRequest, LearningPathResponse
from agents.learning_path.utils import search_resources


# -- Schema validation ---------------------------------------------------------

def test_request_rejects_empty_career_goal():
    """Blank career_goal must raise a validation error."""
    with pytest.raises(Exception):
        LearningPathRequest(user_id=1, career_goal="  ", current_skills=[], missing_skills=["React"])


def test_request_accepts_empty_missing_skills_with_skills_to_learn():
    """Empty missing_skills is accepted when skills_to_learn is provided."""
    req = LearningPathRequest(
        user_id=1, career_goal="Dev", current_skills=[],
        missing_skills=[], skills_to_learn=["React"],
    )
    assert req.missing_skills == ["React"]


def test_valid_request_passes():
    """Valid input must construct without errors."""
    req = LearningPathRequest(
        user_id=1,
        career_goal="Full Stack Developer",
        current_skills=["HTML", "CSS"],
        missing_skills=["React", "Node.js"],
    )
    assert req.career_goal == "Full Stack Developer"
    assert len(req.missing_skills) == 2


# -- Prompt builder ------------------------------------------------------------

def test_prompt_contains_career_goal():
    """Career goal and missing skills must appear in the generated prompt."""
    prompt = build_learning_path_prompt("Full Stack Developer", ["HTML"], ["React"], [])
    assert "Full Stack Developer" in prompt
    assert "React" in prompt


def test_prompt_contains_resources():
    """Retrieved resources must appear in the prompt."""
    resources = [{"title": "React Docs", "type": "Documentation", "url": "https://react.dev"}]
    prompt = build_learning_path_prompt("Dev", [], ["React"], resources)
    assert "React Docs" in prompt


def test_prompt_sanitizes_xss():
    """HTML special characters in user input must be escaped in the prompt."""
    prompt = build_learning_path_prompt("<script>alert(1)</script>", [], ["React"], [])
    assert "<script>" not in prompt
    assert "&lt;script&gt;" in prompt


# -- FAISS utils ---------------------------------------------------------------

def test_search_resources_returns_empty_when_no_index():
    """Missing FAISS index directory must return [] without raising."""
    with patch(
        "agents.learning_path.utils.is_knowledge_base_ready",
        return_value=False,
    ):
        result = search_resources(["React"])
        assert result == []


def test_search_resources_returns_empty_on_empty_skills():
    """Empty skills list must return [] immediately."""
    result = search_resources([])
    assert result == []


# -- Service integration (mocked LLM + DB) ------------------------------------

_MOCK_ROADMAP = {
    "career_goal": "Full Stack Developer",
    "estimated_duration": "5 Weeks",
    "roadmap": [
        {
            "week": 1,
            "skill": "React",
            "objective": "Learn React fundamentals",
            "topics": ["JSX", "Components", "Hooks"],
            "resources": [{"title": "React Docs", "type": "Documentation"}],
            "practice": ["Todo App"],
            "mini_project": "Todo App",
            "estimated_hours": 10,
            "difficulty": "Beginner",
            "motivational_tip": "Keep going!",
        }
    ],
}


@pytest.mark.asyncio
async def test_generate_learning_path_success():
    """Full workflow with mocked LLM and DB must return a valid response."""
    from agents.learning_path.service import generate_learning_path

    request = LearningPathRequest(
        user_id=1,
        career_goal="Full Stack Developer",
        current_skills=["HTML"],
        missing_skills=["React"],
    )
    mock_db = AsyncMock()

    with (
        patch("agents.learning_path.service.search_resources", return_value=[]),
        patch("agents.learning_path.service.get_llm_client") as mock_factory,
        patch("agents.learning_path.service.crud.save_learning_path", new_callable=AsyncMock),
    ):
        mock_llm = AsyncMock()
        mock_llm.generate.return_value = json.dumps(_MOCK_ROADMAP)
        mock_factory.return_value = mock_llm

        result = await generate_learning_path(request, mock_db)

    assert result.career_goal == "Full Stack Developer"
    assert len(result.roadmap) == 1
    assert result.roadmap[0].skill == "React"


@pytest.mark.asyncio
async def test_generate_learning_path_llm_timeout():
    """LLM timeout must propagate as ValueError."""
    from agents.learning_path.service import generate_learning_path
    from core.exceptions import LLMError

    request = LearningPathRequest(
        user_id=1, career_goal="Full Stack Developer",
        current_skills=[], missing_skills=["React"],
    )
    mock_db = AsyncMock()

    with (
        patch("agents.learning_path.service.search_resources", return_value=[]),
        patch("agents.learning_path.service.get_llm_client") as mock_factory,
    ):
        mock_llm = AsyncMock()
        mock_llm.generate.side_effect = LLMError("All providers failed")
        mock_factory.return_value = mock_llm

        with pytest.raises(ValueError, match="LLM error"):
            await generate_learning_path(request, mock_db)


@pytest.mark.asyncio
async def test_generate_learning_path_invalid_json():
    """Unparseable LLM response must propagate as ValueError."""
    from agents.learning_path.service import generate_learning_path

    request = LearningPathRequest(
        user_id=1, career_goal="Dev", current_skills=[], missing_skills=["React"],
    )
    mock_db = AsyncMock()

    with (
        patch("agents.learning_path.service.search_resources", return_value=[]),
        patch("agents.learning_path.service.get_llm_client") as mock_factory,
    ):
        mock_llm = AsyncMock()
        mock_llm.generate.return_value = "this is not json"
        mock_factory.return_value = mock_llm

        with pytest.raises(ValueError, match="JSON"):
            await generate_learning_path(request, mock_db)


# -- CRUD unit tests -----------------------------------------------------------

@pytest.mark.asyncio
async def test_delete_learning_path_not_found():
    """Deleting a non-existent path must return False."""
    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = None
    mock_db.execute.return_value = mock_result

    result = await delete_learning_path(mock_db, 999)
    assert result is False
