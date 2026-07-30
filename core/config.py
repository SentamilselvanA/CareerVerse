"""
core/config.py
Centralised application settings loaded from environment variables / .env file.
All agents and services import ``settings`` from here — never read os.environ directly.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application-wide configuration.

    All fields have sensible defaults so the app can start in development
    without a fully populated .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────────
    app_name: str = "CareerVerse"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # ── PostgreSQL ─────────────────────────────────────────────────────────────
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/careerverse"

    # ── JWT Authentication ─────────────────────────────────────────────────────
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # ── FAISS vector store ─────────────────────────────────────────────────────
    # Directory where index.faiss + index.pkl are stored.
    # Created automatically on first write.
    faiss_index_dir: str = "./faiss_index"

    # ── LLM — Ollama (Priority 1, local) ──────────────────────────────────────
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    # Read timeout for generate requests — llama3.2 on CPU needs ~120-180s
    ollama_timeout: int = 180
    # Max tokens for learning path generation
    ollama_num_predict: int = 600
    # Context window size
    ollama_num_ctx: int = 2048

    # ── LLM — Gemini (Priority 2, cloud fallback) ──────────────────────────────
    # Set ENABLE_GEMINI=true in .env to activate Gemini as fallback.
    # When false, Ollama failures return 503 immediately — no Gemini delay.
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    enable_gemini: bool = False

    # ── LLM shared settings ────────────────────────────────────────────────────
    llm_timeout: int = 180       # legacy field — ollama_timeout takes precedence
    llm_temperature: float = 0.3

    # ── Job API Providers ──────────────────────────────────────────────────────
    adzuna_app_id: str = ""
    adzuna_api_key: str = ""
    jooble_api_key: str = ""

    # ── HTTP Client ────────────────────────────────────────────────────────────
    http_timeout: float = 10.0
    http_max_retries: int = 3


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()


# Module-level singleton for convenience imports
settings: Settings = get_settings()
