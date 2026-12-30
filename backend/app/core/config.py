"""Configurações que podem variar de um ambiente para outro."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Raiz do backend
BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    """Valores locais, normalmente definidos em backend/.env."""

    APP_ENV: str = "development"
    APP_DEBUG: bool = False
    DATABASE_URL: str = ""
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Carrega as configurações uma vez e reutiliza o resultado."""
    return Settings()
