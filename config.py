"""Configuration globale du projet via pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # LLM
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_embed_model: str = "nomic-embed-text"
    groq_api_key: str = ""

    # France Travail API
    france_travail_client_id: str = ""
    france_travail_client_secret: str = ""

    # Storage
    chroma_persist_dir: str = "./data/chroma_db"
    database_url: str = "sqlite+aiosqlite:///./data/jobs.db"

    # App
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    @field_validator("ollama_base_url")
    @classmethod
    def strip_trailing_slash(cls, v: str) -> str:
        return v.rstrip("/")

    @field_validator("chroma_persist_dir")
    @classmethod
    def create_chroma_dir(cls, v: str) -> str:
        Path(v).mkdir(parents=True, exist_ok=True)
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in allowed:
            raise ValueError(f"log_level must be one of {allowed}")
        return v.upper()

    @computed_field
    @property
    def use_groq_fallback(self) -> bool:
        return bool(self.groq_api_key.strip())

    @computed_field
    @property
    def chroma_dir_path(self) -> Path:
        return Path(self.chroma_persist_dir)

    @computed_field
    @property
    def data_dir(self) -> Path:
        return Path("./data")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
