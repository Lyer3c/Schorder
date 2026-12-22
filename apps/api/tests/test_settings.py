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


def test_database_timeouts_have_bounded_defaults() -> None:
    settings = Settings(environment="test")

    assert settings.database_connect_timeout_seconds == 3
    assert settings.database_pool_timeout_seconds == 5


def test_database_timeouts_reject_values_outside_safe_range() -> None:
    with pytest.raises(ValidationError):
        Settings(environment="test", database_connect_timeout_seconds=0)
    with pytest.raises(ValidationError):
        Settings(environment="test", database_pool_timeout_seconds=61)
