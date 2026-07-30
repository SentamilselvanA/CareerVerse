"""
services/llm/gemini.py

Google Gemini provider — Priority 2 in the fallback chain.
Uses the google-genai SDK (v1 API endpoint) directly.

Specific failure modes detected and reported:
  - Missing API key
  - Invalid / revoked API key  (HTTP 400 / 401 / 403)
  - Quota exceeded             (HTTP 429)
  - Model unavailable          (HTTP 404)
  - Network / timeout errors
"""

from __future__ import annotations

import google.genai as genai
import google.genai.types as genai_types

from core.config import settings
from core.exceptions import LLMError
from core.logging import get_logger
from services.llm.base import BaseLLMProvider

logger = get_logger(__name__)


class GeminiProvider(BaseLLMProvider):
    """Calls Google Gemini via the google-genai SDK (v1 API endpoint).

    A single :class:`google.genai.Client` is created lazily and reused
    across calls to avoid repeated authentication overhead.
    """

    def __init__(self) -> None:
        # Lazy init — a missing key only raises when generate() is called.
        self._client: genai.Client | None = None

    @property
    def name(self) -> str:
        return "Gemini"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_client(self) -> genai.Client:
        """Return the cached Gemini client, creating it on first access.

        Returns:
            A configured :class:`google.genai.Client` instance.

        Raises:
            LLMError: If GEMINI_API_KEY is not set in the environment.
        """
        if not settings.gemini_api_key:
            raise LLMError(
                "GEMINI_API_KEY is not configured. "
                "Set it in your .env file: GEMINI_API_KEY=your_key_here"
            )
        if self._client is None:
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    @staticmethod
    def _classify_error(exc: Exception) -> str:
        """Map a raw SDK exception to a human-readable failure reason.

        Args:
            exc: The exception raised by the Gemini SDK.

        Returns:
            A short string describing the failure category.
        """
        msg = str(exc).lower()
        if "api_key" in msg or "api key" in msg or "401" in msg or "403" in msg:
            return "invalid or revoked API key"
        if "429" in msg or "quota" in msg or "resource_exhausted" in msg:
            return "quota exceeded"
        if "404" in msg or "not found" in msg or "model" in msg:
            return f"model '{settings.gemini_model}' unavailable"
        if "timeout" in msg or "deadline" in msg:
            return "request timed out"
        return str(exc)

    # ------------------------------------------------------------------
    # BaseLLMProvider interface
    # ------------------------------------------------------------------

    async def generate(self, prompt: str) -> str:
        """Send *prompt* to Gemini and return the text response.

        Uses ``client.aio.models.generate_content`` — the native async
        interface — so the event loop is never blocked.

        Args:
            prompt: The fully-formed prompt string.

        Returns:
            The model's text output as a plain string.

        Raises:
            LLMError: If the API call fails for any reason.
        """
        try:
            client = self._get_client()
        except LLMError:
            raise

        # ── Banner log ─────────────────────────────────────────────────
        logger.info(
            "\n=========================\n"
            "Using Gemini\n"
            f"Model: {settings.gemini_model}\n"
            "========================="
        )

        try:
            config = genai_types.GenerateContentConfig(
                temperature=settings.llm_temperature,
            )
            response = await client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=config,
            )
            return response.text
        except LLMError:
            raise
        except Exception as exc:
            reason = self._classify_error(exc)
            logger.warning(
                "gemini_failed",
                extra={"reason": reason, "model": settings.gemini_model},
            )
            raise LLMError(f"Gemini error ({reason})") from exc
