"""
main.py
CareerVerse FastAPI application entry point.
Mounts all routers, registers middleware, and attaches exception handlers.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import httpx
from fastapi import FastAPI

from agents.auth.router import router as auth_router
from agents.job_matching.router import router as job_matching_router
from agents.learning_path.router import router as learning_path_router
from core.config import settings
from core.exceptions import register_exception_handlers
from core.logging import configure_logging, get_logger
from core.middleware import register_middleware

import agents.auth.models          # noqa: F401
import agents.learning_path.models # noqa: F401
import agents.job_matching.models  # noqa: F401

configure_logging(level=settings.log_level, debug=settings.debug)
logger = get_logger(__name__)


async def _check_ollama_on_startup() -> None:
    """Verify Ollama is reachable and the configured model is pulled.
    Logs a clear warning if not — never blocks startup.
    """
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{settings.ollama_base_url}/api/tags")
            resp.raise_for_status()
            available = [
                m.get("name", "").split(":")[0].lower()
                for m in resp.json().get("models", [])
            ]
            target = settings.ollama_model.lower()
            if target in available:
                logger.info(
                    "ollama_ready",
                    extra={"model": settings.ollama_model, "url": settings.ollama_base_url},
                )
            else:
                logger.warning(
                    "ollama_model_not_pulled",
                    extra={
                        "model": settings.ollama_model,
                        "available": available,
                        "hint": f"Run: ollama pull {settings.ollama_model}",
                    },
                )
    except Exception as exc:
        logger.warning(
            "ollama_unreachable",
            extra={
                "url": settings.ollama_base_url,
                "error": repr(exc),
                "hint": "Start Ollama with: ollama serve",
            },
        )


async def _warmup_ollama_model() -> None:
    """Send a minimal prompt to load llama3.2 into RAM before the first
    real user request. Non-fatal — only a warning is logged on failure.
    """
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(connect=5.0, read=60.0, write=10.0, pool=10.0)
        ) as client:
            resp = await client.post(
                f"{settings.ollama_base_url}/api/generate",
                json={"model": settings.ollama_model, "prompt": "hello", "stream": False},
            )
            resp.raise_for_status()
        logger.info("ollama_model_warmed", extra={"model": settings.ollama_model})
    except Exception as exc:
        logger.warning(
            "ollama_warmup_failed",
            extra={"error": repr(exc), "hint": "First request may be slower"},
        )


async def _check_gemini_on_startup() -> None:
    """Warn if Gemini is disabled or API key is not configured."""
    if not settings.enable_gemini:
        logger.info(
            "gemini_disabled",
            extra={"reason": "ENABLE_GEMINI=false — Ollama-only mode"},
        )
        return
    key = settings.gemini_api_key
    if not key or key.startswith("your_"):
        logger.warning(
            "gemini_unavailable",
            extra={"reason": "GEMINI_API_KEY not configured", "fallback": "Ollama will be used"},
        )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan — runs startup and shutdown logic."""
    logger.info("careerverse_starting", extra={"version": settings.app_version})
    await _check_ollama_on_startup()
    await _warmup_ollama_model()
    await _check_gemini_on_startup()
    yield
    logger.info("careerverse_stopped")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Personalized Multi-Agent Career Guidance System",
    lifespan=lifespan,
)

register_middleware(app)
register_exception_handlers(app)

app.include_router(auth_router)
app.include_router(learning_path_router, prefix="/api/learning-path", tags=["Learning Path"])
app.include_router(job_matching_router, prefix="/api/jobs", tags=["Job Matching"])


@app.get("/health", tags=["Health"])
async def health() -> dict:
    """Liveness probe — returns 200 when the service is running."""
    return {"status": "ok", "version": settings.app_version}
