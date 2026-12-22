"""Typed application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[6]


class Settings(BaseSettings):
    """Runtime settings shared by every application process."""

    model_config = SettingsConfigDict(
        env_prefix="SCHORDER_",
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: str = "postgresql+psycopg://schorder:change-me@localhost:5432/schorder"
    test_database_url: str | None = None
    database_connect_timeout_seconds: int = Field(default=3, ge=1, le=60)
    database_pool_timeout_seconds: int = Field(default=5, ge=1, le=60)
    redis_url: str = "redis://localhost:6379/0"
    s3_endpoint: str = "http://localhost:9000"
    s3_access_key: SecretStr = SecretStr("schorder-local")
    s3_secret_key: SecretStr = SecretStr("change-me-local-only")
    s3_bucket: str = "schorder-local"
    s3_region: str = "us-east-1"

    @field_validator("database_url", "test_database_url")
    @classmethod
    def validate_postgres_url(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith("postgresql+psycopg://"):
            raise ValueError("database URLs must use postgresql+psycopg://")
        return value

    @field_validator("redis_url")
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        if not value.startswith(("redis://", "rediss://", "unix://")):
            raise ValueError("redis_url must use redis://, rediss:// or unix://")
        return value

    @field_validator("s3_endpoint")
    @classmethod
    def validate_s3_endpoint(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("s3_endpoint must be an HTTP(S) URL")
        return value.rstrip("/")

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return one process-wide settings instance."""

    return Settings()
