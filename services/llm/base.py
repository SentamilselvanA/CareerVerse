"""
services/llm/base.py

Abstract base class for LLM providers.
Every provider implements ``generate(prompt) -> str``.
Providers may optionally override ``is_available()`` to expose a cheap
health-check that the factory can use for pre-flight validation.

Adding a new provider (e.g. OpenAI, Claude, Groq, DeepSeek, Azure):
  1. Create ``services/llm/<provider>.py``
  2. Subclass ``BaseLLMProvider``
  3. Implement ``name`` and ``generate()``
  4. Optionally override ``is_available()``
  5. Add an instance to the list in ``get_llm_client()`` in factory.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    """Contract that every LLM backend must satisfy.

    Subclasses must implement:
      - ``name``       — human-readable identifier used in logs
      - ``generate()`` — send a prompt and return the text response

    Subclasses may override:
      - ``is_available()`` — cheap pre-flight check (default: True)
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name used in logs and error messages."""

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """Send *prompt* to the LLM and return the raw text response.

        Args:
            prompt: The fully-formed prompt string.

        Returns:
            The model's text output as a plain string.

        Raises:
            LLMError: If the provider fails to return a response.
        """

    async def is_available(self) -> bool:
        """Return True if this provider appears to be reachable.

        The default implementation always returns True.  Providers that
        can perform a cheap health-check (e.g. Ollama's ``/api/tags``
        endpoint) should override this method.

        Returns:
            True if the provider is likely available, False otherwise.
        """
        return True
