"""
services/llm/ollama.py

Ollama provider — calls a locally running Ollama server.
Priority 1. Gemini is only attempted when ENABLE_GEMINI=true.

Generate request uses granular httpx.Timeout so the read phase gets
the full ollama_timeout budget while connect/write fail fast.
"""

from __future__ import annotations

import time

import httpx

from core.config import settings
from core.exceptions import LLMError
from core.logging import get_logger
from services.llm.base import BaseLLMProvider

logger = get_logger(__name__)

_PING_TIMEOUT = 3.0


def _generate_timeout() -> httpx.Timeout:
    """Build the generate timeout at call time so settings is fully loaded."""
    return httpx.Timeout(
        connect=10.0,
        read=settings.ollama_timeout,
        write=30.0,
        pool=30.0,
    )


class OllamaProvider(BaseLLMProvider):
    """Calls a locally running Ollama inference server."""

    @property
    def name(self) -> str:
        return "Ollama"

    async def _check_server(self) -> list[str]:
        url = f"{settings.ollama_base_url}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=_PING_TIMEOUT) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return [m.get("name", "") for m in resp.json().get("models", [])]
        except (httpx.ConnectError, httpx.TimeoutException) as exc:
            raise LLMError(
                f"Ollama server unreachable at {settings.ollama_base_url}. "
                "Start Ollama with: ollama serve"
            ) from exc
        except Exception as exc:
            raise LLMError(f"Ollama health check failed: {repr(exc)}") from exc

    def _model_present(self, available: list[str]) -> bool:
        target = settings.ollama_model.lower()
        for entry in available:
            base = entry.split(":")[0].lower()
            if base == target or entry.lower() == target:
                return True
        return False

    async def generate(self, prompt: str) -> str:
        # ── 1. Server + model check ────────────────────────────────────
        available_models = await self._check_server()
        if not self._model_present(available_models):
            raise LLMError(
                f"Ollama model '{settings.ollama_model}' is not pulled. "
                f"Run: ollama pull {settings.ollama_model}"
            )

        # ── 2. Generate ────────────────────────────────────────────────
        url = f"{settings.ollama_base_url}/api/generate"
        payload = {
            "model": settings.ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": settings.llm_temperature,
                "num_predict": settings.ollama_num_predict,
                "num_ctx": settings.ollama_num_ctx,
            },
        }

        logger.info(
            "ollama_generation_started",
            extra={"model": settings.ollama_model, "prompt_length": len(prompt)},
        )
        t0 = time.monotonic()

        try:
            async with httpx.AsyncClient(timeout=_generate_timeout()) as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
                text = data.get("response") or data.get("message", {}).get("content", "")
                if not text:
                    raise LLMError(
                        f"Ollama returned empty response. Body: {resp.text[:200]}"
                    )

            elapsed = round(time.monotonic() - t0, 2)
            logger.info(
                "ollama_generation_completed",
                extra={
                    "model": settings.ollama_model,
                    "elapsed_s": elapsed,
                    "eval_count": data.get("eval_count", "?"),
                },
            )
            return text

        except LLMError:
            raise
        except httpx.TimeoutException as exc:
            err = f"Ollama request timed out after {settings.ollama_timeout}s (read timeout)"
            logger.warning("ollama_generate_failed", extra={"error": err})
            raise LLMError(f"Ollama unavailable: {err}") from exc
        except httpx.ConnectError as exc:
            err = f"Cannot connect to Ollama at {settings.ollama_base_url}"
            logger.warning("ollama_generate_failed", extra={"error": err})
            raise LLMError(f"Ollama unavailable: {err}") from exc
        except Exception as exc:
            err = repr(exc)
            logger.warning("ollama_generate_failed", extra={"error": err})
            raise LLMError(f"Ollama unavailable: {err}") from exc
