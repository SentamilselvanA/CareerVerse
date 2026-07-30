"""
agents/learning_path/service.py
LangGraph workflow for the Learning Path Planner (Agent 3).

Graph: check_kb → retrieve → generate → parse

Nodes:
  check_kb  — verifies FAISS index exists; sets error if not built yet
  retrieve  — queries FAISS for resources matching missing_skills
  generate  — sends structured prompt to LLM (Ollama → Gemini fallback)
  parse     — strips markdown fences and validates JSON response

State flows through pure functions so each node is independently testable.
"""

import json
import re
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from agents.learning_path import crud
from agents.learning_path.prompt import build_learning_path_prompt
from agents.learning_path.schemas import LearningPathRequest, LearningPathResponse
from agents.learning_path.utils import (
    KNOWLEDGE_BASE_MISSING_MSG,
    is_knowledge_base_ready,
    search_resources,
)
from core.logging import get_logger
from services.llm.factory import get_llm_client

logger = get_logger(__name__)


class PlannerState(TypedDict):
    """Immutable state passed between LangGraph nodes."""

    request: LearningPathRequest
    retrieved_resources: list[dict]
    raw_response: str
    roadmap: dict[str, Any]
    error: str | None


# ── Node functions ─────────────────────────────────────────────────────────────

def _check_knowledge_base(state: PlannerState) -> PlannerState:
    """Node 1: Verify the FAISS index is built before attempting retrieval.

    If the index is missing, sets a descriptive error message that tells
    the operator exactly what command to run. The remaining nodes are
    skipped (they all short-circuit on state["error"]).

    Args:
        state: Current pipeline state.

    Returns:
        Updated state — error set if index is missing, unchanged otherwise.
    """
    if not is_knowledge_base_ready():
        logger.warning(
            "knowledge_base_not_ready",
            extra={"hint": "Run python scripts/build_faiss_index.py"},
        )
        # Not a hard failure — agent continues with LLM's built-in knowledge
        # but logs a clear warning so operators know to build the index.
        return {**state, "retrieved_resources": []}

    return state


def _retrieve_resources(state: PlannerState) -> PlannerState:
    """Node 2: Query FAISS index for resources matching missing skills.

    Skipped if state["error"] is already set.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with retrieved_resources populated.
    """
    if state.get("error"):
        return state

    resources = search_resources(state["request"].missing_skills, n_results=2)
    logger.info("faiss_retrieved", extra={"count": len(resources)})
    return {**state, "retrieved_resources": resources}


async def _call_llm(state: PlannerState) -> PlannerState:
    """Node 3: Send the structured prompt to the LLM via the factory.

    Skipped if state["error"] is already set.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with raw_response or error set.
    """
    if state.get("error"):
        return state

    prompt = build_learning_path_prompt(
        career_goal=state["request"].career_goal,
        current_skills=state["request"].current_skills,
        missing_skills=state["request"].missing_skills,
        retrieved_resources=state["retrieved_resources"],
    )
    try:
        llm = get_llm_client()
        raw = await llm.generate(prompt)
        return {**state, "raw_response": raw}
    except Exception as exc:
        return {**state, "error": f"LLM error: {exc}"}


def _normalize_roadmap(raw: dict, career_goal: str) -> dict:
    """Fill in missing fields so Pydantic validation never fails on LLM output.

    Handles the two most common llama3.2 deviations:
      - estimated_duration returned as int  → coerced to "<n> weeks"
      - motivational_tip / other optional fields missing from a week item

    Args:
        raw: Parsed JSON dict from the LLM.
        career_goal: Original request career goal used as fallback.

    Returns:
        Normalized dict safe to pass to LearningPathResponse(**...).
    """
    # Ensure top-level career_goal is present
    if not raw.get("career_goal"):
        raw["career_goal"] = career_goal

    # Coerce integer duration to string
    duration = raw.get("estimated_duration", "")
    if isinstance(duration, int):
        raw["estimated_duration"] = f"{duration} weeks"
    elif not duration:
        raw["estimated_duration"] = "8 weeks"

    # Normalize each roadmap item
    for item in raw.get("roadmap", []):
        item.setdefault("objective",       "")
        item.setdefault("topics",          [])
        item.setdefault("resources",       [])
        item.setdefault("practice",        [])
        item.setdefault("mini_project",    "")
        item.setdefault("estimated_hours", 10)
        item.setdefault("difficulty",      "Beginner")
        item.setdefault("motivational_tip", "Keep improving your skills")

        # difficulty sometimes comes as "Beginner|Intermediate" — take first
        diff = item["difficulty"]
        if "|" in str(diff):
            item["difficulty"] = diff.split("|")[0].strip()

    return raw


def _parse_response(state: PlannerState) -> PlannerState:
    """Node 4: Strip markdown fences, extract JSON, and validate the roadmap."""
    if state.get("error"):
        return state

    raw = state["raw_response"]

    # Strategy 1: find a ```json ... ``` block
    match = re.search(r"```(?:json)?\s*([\s\S]+?)```", raw)
    if match:
        json_str = match.group(1).strip()
    else:
        # Strategy 2: find the first { ... } block in the response
        brace_match = re.search(r"(\{[\s\S]+\})", raw)
        json_str = brace_match.group(1).strip() if brace_match else raw.strip()

    logger.info("llm_raw_response_preview", extra={"preview": raw[:200]})

    try:
        roadmap = json.loads(json_str)
    except json.JSONDecodeError as exc:
        logger.warning(
            "json_parse_failed",
            extra={"error": str(exc), "raw": raw[:300]},
        )
        return {**state, "error": f"Failed to parse LLM response as JSON: {exc}"}

    roadmap = _normalize_roadmap(roadmap, state["request"].career_goal)
    return {**state, "roadmap": roadmap}


# ── Graph assembly ─────────────────────────────────────────────────────────────

def _build_graph() -> Any:
    """Compile the LangGraph StateGraph.

    Returns:
        A compiled runnable graph.
    """
    graph: StateGraph = StateGraph(PlannerState)
    graph.add_node("check_kb",  _check_knowledge_base)
    graph.add_node("retrieve",  _retrieve_resources)
    graph.add_node("generate",  _call_llm)
    graph.add_node("parse",     _parse_response)
    graph.set_entry_point("check_kb")
    graph.add_edge("check_kb",  "retrieve")
    graph.add_edge("retrieve",  "generate")
    graph.add_edge("generate",  "parse")
    graph.add_edge("parse",     END)
    return graph.compile()


_graph = _build_graph()


# ── Public service function ────────────────────────────────────────────────────

async def generate_learning_path(
    request: LearningPathRequest,
    db: AsyncSession,
) -> LearningPathResponse:
    """Run the full planner workflow and persist the result.

    Flow:
        check_kb → retrieve → generate → parse → save to DB

    If the FAISS index is missing the agent still generates a roadmap
    using the LLM's built-in knowledge and logs a warning.

    Args:
        request: Validated user request.
        db: Active async database session.

    Returns:
        The generated LearningPathResponse.

    Raises:
        ValueError: If the LLM fails or returns unparseable JSON.
    """
    # Ensure at least one skill to learn was provided (after alias merging)
    if not request.missing_skills:
        raise ValueError(
            "Provide at least one skill to learn via 'missing_skills' or 'skills_to_learn'."
        )

    initial: PlannerState = {
        "request": request,
        "retrieved_resources": [],
        "raw_response": "",
        "roadmap": {},
        "error": None,
    }

    final: PlannerState = await _graph.ainvoke(initial)

    if final.get("error"):
        raise ValueError(final["error"])

    logger.info("roadmap_parsed", extra={"weeks": len(final["roadmap"].get("roadmap", []))})

    try:
        response = LearningPathResponse(**final["roadmap"])
    except Exception as exc:
        logger.warning(
            "roadmap_validation_failed",
            extra={"error": repr(exc), "roadmap_keys": list(final["roadmap"].keys())},
        )
        raise ValueError(f"Roadmap validation failed: {exc}")

    logger.info("saving_roadmap", extra={"user_id": request.user_id})
    await crud.save_learning_path(db, request.user_id, response)
    logger.info("roadmap_saved")
    return response
