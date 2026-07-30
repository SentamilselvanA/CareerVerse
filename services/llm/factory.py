"""
services/llm/factory.py

LLM provider factory — automatic fallback chain.

Priority order:
  1. Ollama  (local, free, no quota)
  2. Gemini  (reliable cloud fallback)

If every provider fails the factory raises an HTTPException (503) so
FastAPI returns a clean JSON error to the caller — no Python traceback
is ever exposed.

Adding a new provider (OpenAI, Claude, Groq, DeepSeek, Azure OpenAI):
  1. Implement BaseLLMProvider in services/llm/<name>.py
  2. Import it here
  3. Add an instance to the providers list in get_llm_client()
"""

from __future__ import annotations

from fastapi import HTTPException, status

from core.config import settings
from core.exceptions import LLMError
from core.logging import get_logger
from services.llm.base import BaseLLMProvider
from services.llm.gemini import GeminiProvider
from services.llm.ollama import OllamaProvider

logger = get_logger(__name__)

# ── Fallback banner templates ──────────────────────────────────────────────────

_BANNER_OLLAMA_UNAVAILABLE = (
    "\n=========================\n"
    "Ollama unavailable\n"
    "Switching to Gemini\n"
    "Model: {model}\n"
    "========================="
)

_BANNER_ALL_FAILED = (
    "\n=========================\n"
    "ALL LLM PROVIDERS FAILED\n"
    "Ollama: {ollama_err}\n"
    "Gemini: {gemini_err}\n"
    "========================="
)


class LLMClient:
    """Wraps an ordered provider chain and exposes a single ``generate`` method.

    Providers are tried in order.  The first successful response is
    returned.  If a provider raises :class:`LLMError` the next one is
    tried automatically.  If all providers fail an :class:`HTTPException`
    with status 503 is raised so FastAPI returns a clean JSON error.

    Usage::

        llm = get_llm_client()
        text = await llm.generate(prompt)
    """

    def __init__(self, providers: list[BaseLLMProvider]) -> None:
        """Initialise with an ordered list of providers.

        Args:
            providers: Providers tried in order; first success wins.
        """
        if not providers:
            raise ValueError("LLMClient requires at least one provider")
        self._providers = providers

    async def generate(self, prompt: str) -> str:
        """Try each provider in order and return the first successful response.

        Logs a fallback banner whenever a provider fails and the next one
        is about to be tried.

        Args:
            prompt: The fully-formed prompt string.

        Returns:
            The model's text output from the first provider that succeeds.

        Raises:
            HTTPException: 503 if every provider in the chain fails.
        """
        errors: dict[str, str] = {}

        for index, provider in enumerate(self._providers):
            try:
                result = await provider.generate(prompt)
                return result
            except LLMError as exc:
                errors[provider.name] = str(exc)
                logger.warning(
                    "llm_provider_failed",
                    extra={"provider": provider.name, "error": str(exc)},
                )

                # Log a fallback banner when moving to the next provider
                next_index = index + 1
                if next_index < len(self._providers):
                    next_provider = self._providers[next_index]
                    logger.info(
                        _BANNER_OLLAMA_UNAVAILABLE.format(
                            model=_model_label(next_provider)
                        )
                    )

        # All providers exhausted
        logger.error(
            "all_llm_providers_failed",
            extra={"errors": errors},
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "llm_unavailable",
                "message": "LLM service unavailable. Start Ollama with: ollama serve",
                "details": errors,
            },
        )


def _model_label(provider: BaseLLMProvider) -> str:
    """Return a display label for *provider* including its model name.

    Args:
        provider: The provider whose model label is needed.

    Returns:
        A string like ``gemini-2.0-flash`` or ``llama3.2``.
    """
    if provider.name == "Gemini":
        return settings.gemini_model
    if provider.name == "Ollama":
        return settings.ollama_model
    return provider.name


def get_llm_client() -> LLMClient:
    """Build the LLM client.

    Ollama is always Priority 1. Gemini is only added when
    ENABLE_GEMINI=true in .env — prevents a slow Gemini attempt
    (and its error logs) when no Gemini key is configured.

    Returns:
        A :class:`LLMClient` configured with the active provider chain.
    """
    providers: list[BaseLLMProvider] = [OllamaProvider()]

    if settings.enable_gemini:
        providers.append(GeminiProvider())
    else:
        logger.info(
            "gemini_disabled",
            extra={"reason": "ENABLE_GEMINI=false — Ollama-only mode"},
        )

    return LLMClient(providers=providers)
