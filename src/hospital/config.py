"""Typed application settings loaded from the environment / .env."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Gestão Hospitalar."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Gestão Hospitalar"
    environment: str = "development"
    log_level: str = "INFO"
    log_json: bool = False

    # Persistência (MongoDB)
    mongo_url: str = "mongodb://localhost:27017"
    mongo_db: str = "hospital"

    # Autenticação (JWT)
    jwt_secret: str = "change-me-please-32-bytes-minimum"
    jwt_algorithm: str = "HS256"
    access_token_ttl_seconds: int = 900

    # Usuário administrador semeado quando a base está vazia.
    admin_username: str = "admin"
    admin_password: str = "admin123"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
