"""
agents/job_matching/api_clients.py
Async HTTP clients for RemoteOK, Adzuna, and Jooble job APIs.
Each provider uses httpx + tenacity retry logic.
fetch_all_jobs aggregates all providers concurrently and deduplicates results.
"""

import asyncio

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from agents.job_matching.schemas import RawJob
from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

_TIMEOUT = httpx.Timeout(settings.http_timeout)
_RETRY = dict(
    stop=stop_after_attempt(settings.http_max_retries),
    wait=wait_exponential(multiplier=1, min=1, max=5),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.NetworkError)),
    reraise=False,
)


@retry(**_RETRY)
async def fetch_remoteok(query: str) -> list[RawJob]:
    """Fetch remote jobs from the RemoteOK public API.

    Args:
        query: Job search keyword (e.g. "backend developer").

    Returns:
        A list of :class:`RawJob` instances, empty on failure.
    """
    url = f"https://remoteok.com/api?tag={query.replace(' ', '+')}"
    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        resp = await client.get(url, headers={"User-Agent": "CareerVerse/1.0"})
        resp.raise_for_status()
        data = resp.json()
        return [
            RawJob(
                title=item.get("position", ""),
                company=item.get("company", ""),
                location=item.get("location", "Remote"),
                salary=(
                    f"{item.get('salary_min', '')} - {item.get('salary_max', '')}".strip(" -")
                    or "Not specified"
                ),
                skills=item.get("tags", []),
                url=item.get("url", ""),
                source="RemoteOK",
            )
            for item in data[1:11]  # skip metadata entry at index 0
            if isinstance(item, dict)
        ]


@retry(**_RETRY)
async def fetch_adzuna(query: str, location: str) -> list[RawJob]:
    """Fetch jobs from the Adzuna REST API.

    Args:
        query: Job search keyword.
        location: Preferred job location.

    Returns:
        A list of :class:`RawJob` instances, empty if API key is missing.
    """
    if not settings.adzuna_app_id or not settings.adzuna_api_key:
        return []
    url = (
        f"https://api.adzuna.com/v1/api/jobs/us/search/1"
        f"?app_id={settings.adzuna_app_id}&app_key={settings.adzuna_api_key}"
        f"&results_per_page=10&what={query.replace(' ', '+')}&content-type=application/json"
    )
    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return [
            RawJob(
                title=r.get("title", ""),
                company=r.get("company", {}).get("display_name", ""),
                location=r.get("location", {}).get("display_name", location),
                salary=f"${r.get('salary_min', 0):,.0f} - ${r.get('salary_max', 0):,.0f}",
                skills=[r.get("category", {}).get("label", "").replace(" Jobs", "")]
                       if r.get("category", {}).get("label") else [],
                url=r.get("redirect_url", ""),
                source="Adzuna",
            )
            for r in resp.json().get("results", [])
        ]


@retry(**_RETRY)
async def fetch_jooble(query: str, location: str) -> list[RawJob]:
    """Fetch jobs from the Jooble REST API.

    Args:
        query: Job search keyword.
        location: Preferred job location.

    Returns:
        A list of :class:`RawJob` instances, empty if API key is missing.
    """
    if not settings.jooble_api_key:
        return []
    url = f"https://jooble.org/api/{settings.jooble_api_key}"
    async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
        resp = await client.post(url, json={"keywords": query, "location": location})
        resp.raise_for_status()
        return [
            RawJob(
                title=j.get("title", ""),
                company=j.get("company", ""),
                location=j.get("location", location),
                salary=j.get("salary", "Not specified"),
                url=j.get("link", ""),
                source="Jooble",
            )
            for j in resp.json().get("jobs", [])[:10]
        ]


async def fetch_all_jobs(query: str, location: str) -> list[RawJob]:
    """Fetch from all providers concurrently, merge, and deduplicate.

    One failing provider never blocks the others thanks to
    ``return_exceptions=True`` in ``asyncio.gather``.

    Args:
        query: Job search keyword.
        location: Preferred job location.

    Returns:
        A deduplicated list of :class:`RawJob` instances.
    """
    results = await asyncio.gather(
        fetch_remoteok(query),
        fetch_adzuna(query, location),
        fetch_jooble(query, location),
        return_exceptions=True,
    )

    seen: set[tuple[str, str]] = set()
    merged: list[RawJob] = []

    for batch in results:
        if isinstance(batch, Exception):
            logger.warning("provider_failed", extra={"error": str(batch)})
            continue
        for job in batch:
            key = (job.title.lower(), job.company.lower())
            if key not in seen:
                seen.add(key)
                merged.append(job)

    return merged
