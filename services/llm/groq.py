"""
services/llm/groq.py
Groq provider — calls the Groq Chat Completions REST API directly via httpx.
"""

import httpx

from core.config import settings
from core.exceptions import LLMError
from core.logging import get_logger
from services.llm.base import BaseLLMProvider

logger = get_logger(__name__)

_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqProvider(BaseLLMProvider):
    """Calls the Groq inference API."""

    @property
    def name(self) -> str:
        return "Groq"

    async def generate(self, prompt: str) -> str:
        """Send *prompt* to Groq and return the text response.

        Args:
            prompt: The fully-formed prompt string.

        Returns:
            The model's text output.

        Raises:
            LLMError: If Groq returns an error or the API key is missing.
        """
        if not settings.groq_api_key:
            raise LLMError("GROQ_API_KEY is not configured")
        headers = {
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.groq_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": settings.llm_temperature,
        }
        try:
            async with httpx.AsyncClient(timeout=settings.llm_timeout) as client:
                resp = await client.post(_GROQ_URL, json=payload, headers=headers)
                resp.raise_for_status()
                return resp.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            logger.warning("Groq failed", extra={"error": str(exc)})
            raise LLMError(f"Groq error: {exc}") from exc
