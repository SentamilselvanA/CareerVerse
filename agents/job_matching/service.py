"""
agents/job_matching/service.py
LangGraph workflow for the Job Matching Agent (Agent 4).

Graph: fetch → rank → analyze → build

The LLM is accessed via the factory (Ollama → Groq → Gemini fallback).
Gemini analysis is non-fatal — algorithmic scores are always returned.
"""

import json
import re
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from agents.job_matching import crud
from agents.job_matching.api_clients import fetch_all_jobs
from agents.job_matching.prompt import build_job_match_prompt
from agents.job_matching.ranking import rank_jobs
from agents.job_matching.schemas import JobMatchRequest, JobMatchResponse, JobResult, RawJob
from core.logging import get_logger
from services.llm.factory import get_llm_client

logger = get_logger(__name__)


class MatcherState(TypedDict):
    """Immutable state passed between LangGraph nodes."""

    request: JobMatchRequest
    raw_jobs: list[RawJob]
    ranked: list[tuple]       # (RawJob, score: float, missing: list[str])
    ai_analysis: list[dict]
    result: list[JobResult]
    error: str | None


# ── Node functions ─────────────────────────────────────────────────────────────

async def _fetch_jobs(state: MatcherState) -> MatcherState:
    """Node 1: Fetch jobs from all providers concurrently.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with ``raw_jobs`` or ``error`` set.
    """
    try:
        jobs = await fetch_all_jobs(
            state["request"].career_goal,
            state["request"].preferred_location,
        )
        if not jobs:
            return {**state, "error": "No jobs found from any provider"}
        logger.info("jobs_fetched", extra={"count": len(jobs)})
        return {**state, "raw_jobs": jobs}
    except Exception as exc:
        return {**state, "error": f"Job API failure: {exc}"}


def _rank_jobs(state: MatcherState) -> MatcherState:
    """Node 2: Score and rank jobs using the weighted algorithm.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with ``ranked`` list.
    """
    if state.get("error"):
        return state
    ranked = rank_jobs(state["raw_jobs"], state["request"])
    logger.info("jobs_ranked", extra={"top_n": len(ranked)})
    return {**state, "ranked": ranked}


async def _call_llm(state: MatcherState) -> MatcherState:
    """Node 3: Enrich top jobs with AI narrative via the LLM factory.

    Non-fatal — if all providers fail, ``ai_analysis`` is set to ``[]``
    and the pipeline continues with score-only results.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with ``ai_analysis`` list.
    """
    if state.get("error"):
        return state

    jobs_payload = [
        {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "salary": job.salary,
            "skills": job.skills,
        }
        for job, _, _ in state["ranked"]
    ]
    prompt = build_job_match_prompt(
        career_goal=state["request"].career_goal,
        user_skills=state["request"].skills,
        experience=state["request"].experience,
        jobs=jobs_payload,
    )
    try:
        llm = get_llm_client()
        raw = await llm.generate(prompt)
        logger.info("job_llm_raw_preview", extra={"preview": raw[:200]})
        match = re.search(r"```(?:json)?\s*([\s\S]+?)```", raw)
        if match:
            json_str = match.group(1).strip()
        else:
            # Find first [ ... ] array in response
            arr_match = re.search(r"(\[[\s\S]+\])", raw)
            json_str = arr_match.group(1).strip() if arr_match else raw.strip()
        analysis = json.loads(json_str)
        # Normalise: LLM sometimes returns a dict with a key instead of a list
        if isinstance(analysis, dict):
            analysis = analysis.get("matches") or analysis.get("jobs") or list(analysis.values())[0] if analysis else []
        if not isinstance(analysis, list):
            analysis = []
        return {**state, "ai_analysis": analysis}
    except Exception as exc:
        logger.warning("llm_analysis_failed_nonfatal", extra={"error": repr(exc)})
        return {**state, "ai_analysis": []}


def _build_results(state: MatcherState) -> MatcherState:
    """Node 4: Merge algorithmic scores with AI narrative.

    Args:
        state: Current pipeline state.

    Returns:
        Updated state with ``result`` list of :class:`JobResult`.
    """
    if state.get("error"):
        return state

    ai_list = state.get("ai_analysis", [])
    if not isinstance(ai_list, list):
        ai_list = []
    analysis_map: dict[int, dict] = {}
    for a in ai_list:
        if isinstance(a, dict) and "job_index" in a:
            analysis_map[a["job_index"] - 1] = a
    results = [
        JobResult(
            company=job.company,
            position=job.title,
            match_percentage=score,
            salary=analysis_map.get(i, {}).get("salary_estimate", job.salary),
            location=job.location,
            missing_skills=missing,
            reason=analysis_map.get(i, {}).get(
                "match_reason", f"Matched {score}% based on skills and experience."
            ),
            url=job.url,
        )
        for i, (job, score, missing) in enumerate(state["ranked"])
    ]
    return {**state, "result": results}


# ── Graph assembly ─────────────────────────────────────────────────────────────

def _build_graph() -> Any:
    """Compile the LangGraph StateGraph.

    Returns:
        A compiled runnable graph.
    """
    graph: StateGraph = StateGraph(MatcherState)
    graph.add_node("fetch", _fetch_jobs)
    graph.add_node("rank", _rank_jobs)
    graph.add_node("analyze", _call_llm)
    graph.add_node("build", _build_results)
    graph.set_entry_point("fetch")
    graph.add_edge("fetch", "rank")
    graph.add_edge("rank", "analyze")
    graph.add_edge("analyze", "build")
    graph.add_edge("build", END)
    return graph.compile()


_graph = _build_graph()


# ── Public service function ────────────────────────────────────────────────────

async def match_jobs(request: JobMatchRequest, db: AsyncSession) -> JobMatchResponse:
    """Run the full job matching workflow and persist results.

    Args:
        request: Validated user request.
        db: Active async database session.

    Returns:
        The :class:`JobMatchResponse` with ranked job recommendations.

    Raises:
        ValueError: If no jobs are found from any provider.
    """
    initial: MatcherState = {
        "request": request,
        "raw_jobs": [],
        "ranked": [],
        "ai_analysis": [],
        "result": [],
        "error": None,
    }

    final: MatcherState = await _graph.ainvoke(initial)

    if final.get("error"):
        raise ValueError(final["error"])

    # Persist to DB
    db_jobs = []
    ai_map: dict[int, dict] = {}
    for a in final.get("ai_analysis", []):
        if isinstance(a, dict) and "job_index" in a:
            ai_map[a["job_index"] - 1] = a

    for i, (job, score, missing) in enumerate(final["ranked"]):
        db_job = await crud.upsert_job(db, job)
        ai = ai_map.get(i, {})
        db_jobs.append((db_job, score, missing, ai.get("match_reason", "")))
    await crud.save_matches(db, request.user_id, db_jobs)

    return JobMatchResponse(recommended_jobs=final["result"])
