"""Configuration validation tests."""

import pytest
from pydantic import ValidationError

from schorder.platform.config import Settings


def test_s3_endpoint_is_normalized() -> None:
    settings = Settings(environment="test", s3_endpoint="https://storage.example.test/")

    assert settings.s3_endpoint == "https://storage.example.test"


def test_database_url_requires_psycopg_driver() -> None:
    with pytest.raises(ValidationError):
        Settings(environment="test", database_url="postgresql://localhost/example")


def test_redis_url_requires_supported_scheme() -> None:
    with pytest.raises(ValidationError):
        Settings(environment="test", redis_url="http://localhost:6379")
