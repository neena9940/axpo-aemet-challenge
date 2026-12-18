from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Required: The API key from your .env file
    AEMET_API_KEY: str

    # Optional: Defaults for the API base URL
    AEMET_BASE_URL: str = "https://opendata.aemet.es/opendata/api"

    # Pydantic v2 configuration to automatically read from .env
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# lru_cache ensures we only parse the .env file once per application lifecycle
@lru_cache()
def get_settings() -> Settings:
    return Settings()


# Global instance to import elsewhere
settings = get_settings()