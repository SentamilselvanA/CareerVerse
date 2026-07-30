"""
agents/learning_path/prompt.py

Minimal prompt for llama3.2 via Ollama.
- No nested example that the model tries to copy verbatim
- Hard limit: 3 roadmap items max
- Context capped at 500 chars
"""

import html


def _safe(value: str) -> str:
    return html.escape(value, quote=True)


def build_learning_path_prompt(
    career_goal: str,
    current_skills: list[str],
    missing_skills: list[str],
    retrieved_resources: list[dict],
) -> str:
    safe_goal = _safe(career_goal)
    safe_current = ", ".join(_safe(s) for s in current_skills) or "None"
    # Limit to first 3 skills to keep output short
    top_skills = missing_skills[:3]
    safe_missing = ", ".join(_safe(s) for s in top_skills)

    # Cap context tightly
    raw_context = ", ".join(
        _safe(r.get("title", "")) for r in retrieved_resources[:2]
    ) or "standard free resources"
    context = raw_context[:300]

    return f"""Return ONLY a JSON object. No explanation. No markdown. No text before or after the JSON.

{{
  "career_goal": "{safe_goal}",
  "estimated_duration": "3 weeks",
  "roadmap": [
    {{
      "week": 1,
      "skill": "{top_skills[0] if top_skills else 'skill'}",
      "objective": "Learn the basics",
      "topics": ["topic1", "topic2"],
      "resources": [{{"title": "Official Docs", "type": "Documentation"}}],
      "practice": ["build a small project"],
      "mini_project": "starter project",
      "estimated_hours": 10,
      "difficulty": "Beginner",
      "motivational_tip": "Keep going!"
    }}
  ]
}}

Now generate for:
Goal: {safe_goal}
Current skills: {safe_current}
Skills to learn: {safe_missing}
Resources: {context}

Rules:
- Maximum 3 items in roadmap array
- Each item covers one skill from the skills-to-learn list
- difficulty must be exactly: Beginner, Intermediate, or Advanced
- Return ONLY the JSON object, nothing else

JSON:"""
