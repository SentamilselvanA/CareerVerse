"""
agents/job_matching/prompt.py

Minimal job match prompt for llama3.2 via Ollama.
- Top 3 jobs only (not 8-10)
- No salary/description in input
- Output is a tiny JSON array (~150 tokens)
"""

import html
from typing import Any


def _safe(value: str) -> str:
    return html.escape(str(value), quote=True)


def build_job_match_prompt(
    career_goal: str,
    user_skills: list[str],
    experience: str,
    jobs: list[dict[str, Any]],
) -> str:
    safe_goal = _safe(career_goal)
    safe_skills = ", ".join(_safe(s) for s in user_skills[:6])  # cap at 6 skills
    safe_exp = _safe(experience)

    # Send only top 3 jobs, only title + top 4 required skills
    top_jobs = jobs[:3]
    jobs_text = "\n".join(
        f"{i + 1}. {_safe(j.get('title', ''))} at {_safe(j.get('company', ''))} "
        f"[skills: {', '.join(_safe(s) for s in j.get('skills', [])[:4])}]"
        for i, j in enumerate(top_jobs)
    ) or "No jobs available."

    return f"""Return ONLY a JSON array. No explanation. No markdown.

Candidate: {safe_goal}, {safe_exp}, skills: {safe_skills}

Jobs:
{jobs_text}

Return this exact structure:
[
  {{"job_index": 1, "match_reason": "one sentence", "salary_estimate": "$X - $Y"}}
]

One object per job. JSON array only:"""
