"""
services/llm
Public interface for the LLM abstraction layer.

Import ``get_llm_client`` in agents — never import provider classes directly.
Import ``BaseLLMProvider`` only when implementing a new provider.
"""

from services.llm.base import BaseLLMProvider
from services.llm.factory import LLMClient, get_llm_client

__all__ = ["BaseLLMProvider", "LLMClient", "get_llm_client"]
