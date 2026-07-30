"""
tests/test_llm_factory.py
Unit tests for the LLM provider factory, Ollama provider, and Gemini provider.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from core.exceptions import LLMError
from services.llm.base import BaseLLMProvider
from services.llm.factory import LLMClient, get_llm_client
from services.llm.ollama import OllamaProvider
from services.llm.gemini import GeminiProvider


# ---------------------------------------------------------------------------
# Helpers — concrete stub providers
# ---------------------------------------------------------------------------

class _SuccessProvider(BaseLLMProvider):
    @property
    def name(self) -> str:
        return "Success"

    async def generate(self, prompt: str) -> str:
        return "ok"


class _FailProvider(BaseLLMProvider):
    @property
    def name(self) -> str:
        return "Fail"

    async def generate(self, prompt: str) -> str:
        raise LLMError("provider down")


# ---------------------------------------------------------------------------
# LLMClient — fallback chain behaviour
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_first_provider_succeeds():
    """First provider success returns its response immediately."""
    client = LLMClient(providers=[_SuccessProvider(), _FailProvider()])
    assert await client.generate("prompt") == "ok"


@pytest.mark.asyncio
async def test_fallback_to_second_provider():
    """When the first provider fails the second is tried."""
    client = LLMClient(providers=[_FailProvider(), _SuccessProvider()])
    assert await client.generate("prompt") == "ok"


@pytest.mark.asyncio
async def test_all_providers_fail_raises_http_503():
    """When all providers fail an HTTPException 503 is raised."""
    client = LLMClient(providers=[_FailProvider(), _FailProvider()])
    with pytest.raises(HTTPException) as exc_info:
        await client.generate("prompt")
    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["error"] == "llm_unavailable"


@pytest.mark.asyncio
async def test_all_providers_fail_detail_contains_provider_names():
    """The 503 detail must list errors for each failed provider."""
    client = LLMClient(providers=[_FailProvider(), _FailProvider()])
    with pytest.raises(HTTPException) as exc_info:
        await client.generate("prompt")
    details = exc_info.value.detail["details"]
    assert "Fail" in details


@pytest.mark.asyncio
async def test_empty_provider_list_raises_value_error():
    """Constructing LLMClient with no providers raises ValueError."""
    with pytest.raises(ValueError, match="at least one provider"):
        LLMClient(providers=[])


def test_get_llm_client_returns_ollama_first():
    """get_llm_client() must return a client whose first provider is Ollama."""
    client = get_llm_client()
    assert client._providers[0].name == "Ollama"


def test_get_llm_client_returns_gemini_second():
    """When ENABLE_GEMINI=true, get_llm_client() second provider is Gemini."""
    with patch("services.llm.factory.settings") as mock_settings:
        mock_settings.enable_gemini = True
        client = get_llm_client()
    assert client._providers[1].name == "Gemini"


# ---------------------------------------------------------------------------
# OllamaProvider — server and model checks
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ollama_server_unreachable_raises_llm_error():
    """ConnectError from the health-check must raise LLMError."""
    import httpx
    provider = OllamaProvider()
    with patch(
        "services.llm.ollama.httpx.AsyncClient",
        return_value=AsyncMock(
            __aenter__=AsyncMock(
                return_value=AsyncMock(
                    get=AsyncMock(side_effect=httpx.ConnectError("refused"))
                )
            ),
            __aexit__=AsyncMock(return_value=False),
        ),
    ):
        with pytest.raises(LLMError, match="unreachable"):
            await provider.generate("test")


@pytest.mark.asyncio
async def test_ollama_model_not_pulled_raises_llm_error():
    """Missing model must raise LLMError with pull instruction."""
    provider = OllamaProvider()
    with patch.object(provider, "_check_server", new_callable=AsyncMock,
                      return_value=["mistral:latest"]):
        with patch("services.llm.ollama.settings") as mock_settings:
            mock_settings.ollama_model = "llama3.2"
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.llm_timeout = 60
            with pytest.raises(LLMError, match="ollama pull"):
                await provider.generate("test")


@pytest.mark.asyncio
async def test_ollama_model_present_generates_successfully():
    """When server is up and model exists, generate() returns the response."""
    provider = OllamaProvider()
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"response": "hello from ollama"}

    with patch.object(provider, "_check_server", new_callable=AsyncMock,
                      return_value=["llama3.2:latest"]):
        with patch("services.llm.ollama.settings") as mock_settings:
            mock_settings.ollama_model = "llama3.2"
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.llm_timeout = 60
            mock_settings.llm_temperature = 0.4
            with patch(
                "services.llm.ollama.httpx.AsyncClient",
                return_value=AsyncMock(
                    __aenter__=AsyncMock(
                        return_value=AsyncMock(post=AsyncMock(return_value=mock_response))
                    ),
                    __aexit__=AsyncMock(return_value=False),
                ),
            ):
                result = await provider.generate("test prompt")
    assert result == "hello from ollama"


def test_ollama_model_present_exact_match():
    """_model_present matches exact name."""
    provider = OllamaProvider()
    with patch("services.llm.ollama.settings") as s:
        s.ollama_model = "llama3.2"
        assert provider._model_present(["llama3.2:latest"]) is True


def test_ollama_model_present_no_match():
    """_model_present returns False when model is absent."""
    provider = OllamaProvider()
    with patch("services.llm.ollama.settings") as s:
        s.ollama_model = "llama3.2"
        assert provider._model_present(["mistral:latest", "phi3:latest"]) is False


# ---------------------------------------------------------------------------
# GeminiProvider — error classification
# ---------------------------------------------------------------------------

def test_gemini_missing_api_key_raises_llm_error():
    """Missing GEMINI_API_KEY must raise LLMError before any network call."""
    provider = GeminiProvider()
    with patch("services.llm.gemini.settings") as mock_settings:
        mock_settings.gemini_api_key = ""
        with pytest.raises(LLMError, match="GEMINI_API_KEY"):
            provider._get_client()


@pytest.mark.asyncio
async def test_gemini_quota_exceeded_raises_llm_error():
    """HTTP 429 from Gemini must raise LLMError with quota message."""
    provider = GeminiProvider()
    with patch("services.llm.gemini.settings") as mock_settings:
        mock_settings.gemini_api_key = "fake-key"
        mock_settings.gemini_model = "gemini-2.5-flash"
        mock_settings.llm_temperature = 0.4
        mock_client = MagicMock()
        mock_client.aio.models.generate_content = AsyncMock(
            side_effect=Exception("429 quota exceeded")
        )
        provider._client = mock_client
        with pytest.raises(LLMError, match="quota"):
            await provider.generate("test")


@pytest.mark.asyncio
async def test_gemini_invalid_key_raises_llm_error():
    """HTTP 401 from Gemini must raise LLMError with key message."""
    provider = GeminiProvider()
    with patch("services.llm.gemini.settings") as mock_settings:
        mock_settings.gemini_api_key = "bad-key"
        mock_settings.gemini_model = "gemini-2.5-flash"
        mock_settings.llm_temperature = 0.4
        mock_client = MagicMock()
        mock_client.aio.models.generate_content = AsyncMock(
            side_effect=Exception("401 api_key invalid")
        )
        provider._client = mock_client
        with pytest.raises(LLMError, match="invalid or revoked"):
            await provider.generate("test")


@pytest.mark.asyncio
async def test_gemini_success():
    """Valid Gemini response must be returned as a plain string."""
    provider = GeminiProvider()
    mock_response = MagicMock()
    mock_response.text = "gemini response"
    with patch("services.llm.gemini.settings") as mock_settings:
        mock_settings.gemini_api_key = "valid-key"
        mock_settings.gemini_model = "gemini-2.5-flash"
        mock_settings.llm_temperature = 0.4
        mock_client = MagicMock()
        mock_client.aio.models.generate_content = AsyncMock(return_value=mock_response)
        provider._client = mock_client
        result = await provider.generate("test prompt")
    assert result == "gemini response"


# ---------------------------------------------------------------------------
# Full fallback: Ollama down → Gemini succeeds
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ollama_down_falls_back_to_gemini():
    """When Ollama is unreachable the factory must use Gemini."""
    ollama = OllamaProvider()
    gemini = GeminiProvider()

    with patch.object(ollama, "generate", new_callable=AsyncMock,
                      side_effect=LLMError("Ollama server unreachable")):
        with patch.object(gemini, "generate", new_callable=AsyncMock,
                          return_value="gemini fallback response"):
            client = LLMClient(providers=[ollama, gemini])
            result = await client.generate("test prompt")

    assert result == "gemini fallback response"


@pytest.mark.asyncio
async def test_gemini_down_falls_back_to_ollama():
    """When Gemini fails first the factory must use Ollama."""
    gemini = GeminiProvider()
    ollama = OllamaProvider()

    with patch.object(gemini, "generate", new_callable=AsyncMock,
                      side_effect=LLMError("Gemini quota exceeded")):
        with patch.object(ollama, "generate", new_callable=AsyncMock,
                          return_value="ollama fallback response"):
            client = LLMClient(providers=[gemini, ollama])
            result = await client.generate("test prompt")

    assert result == "ollama fallback response"
