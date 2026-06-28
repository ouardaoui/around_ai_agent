"""
core/config.py

Central configuration using pydantic-settings.
All environment variables are read ONCE here and accessed everywhere else
via `get_settings()`. This avoids scattering os.getenv() calls across files
and gives you type safety + validation for free.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Provider ---
    groq_api_key: str

    # --- App ---
    app_env: str = "development"
    allowed_origins: str = "http://localhost:3000"

    # --- Groq base URL (OpenAI-compatible) ---
    groq_base_url: str = "https://api.groq.com/openai/v1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def origins_list(self) -> list[str]:
        """Split comma-separated ALLOWED_ORIGINS into a list."""
        return [o.strip() for o in self.allowed_origins.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """
    Cache the Settings object so .env is only parsed once per process.
    lru_cache ensures this is a singleton — safe to call from anywhere.
    """
    return Settings()
