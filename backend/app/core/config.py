from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "EduMitra API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Security
    JWT_SECRET_KEY: str = "edumitra-hackathon-dev-secret-key-change-in-prod-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
    FEEDBACK_HMAC_SECRET: str = "edumitra-feedback-hmac-secret-2026"

    # CORS (open for Expo Go / web / local dev)
    CORS_ORIGINS: List[str] = ["*"]

    # Database: defaults to zero-config local SQLite for instant hackathon run
    DATABASE_URL: str = "sqlite+aiosqlite:///./edumitra.db"

    # AI Providers (optional — falls back to grounded syllabus RAG if empty)
    LLM_DEFAULT_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
