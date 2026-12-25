"""Liveness, readiness, and request-correlation tests."""

import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Never, cast

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from schorder.main import create_app
from schorder.platform.config import Settings
from schorder.platform.health.service import ReadinessProbe
from schorder.platform.observability.logging import JsonFormatter


def _test_client() -> TestClient:
    settings = Settings(environment="test")
    return TestClient(create_app(settings))


class _HealthyRedis:
    def ping(self) -> bool:
        return True


class _FailingRedis:
    def __init__(self, message: str) -> None:
        self._message = message

    def ping(self) -> bool:
        raise RuntimeError(self._message)


class _FailingEngine:
    def __init__(self, message: str) -> None:
        self._message = message

    def connect(self) -> Never:
        raise RuntimeError(self._message)


class _HealthyConnection:
    def __enter__(self) -> "_HealthyConnection":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def execute(self, _statement: object) -> None:
        return None


class _HealthyEngine:
    def connect(self) -> _HealthyConnection:
        return _HealthyConnection()


class _LogCapture(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


@contextmanager
def _capture_health_logs(level: int) -> Iterator[list[logging.LogRecord]]:
    logger = logging.getLogger("schorder.health")
    handler = _LogCapture()
    previous_level = logger.level
    logger.addHandler(handler)
    logger.setLevel(level)
    try:
        yield handler.records
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous_level)


def test_liveness_returns_service_identity() -> None:
    with _test_client() as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "schorder-api",
        "version": "0.1.0",
    }


def test_request_id_is_echoed_when_valid() -> None:
    with _test_client() as client:
        response = client.get("/health/live", headers={"X-Request-ID": "client.trace:123"})

    assert response.headers["X-Request-ID"] == "client.trace:123"


def test_invalid_request_id_is_replaced() -> None:
    with _test_client() as client:
        response = client.get("/health/live", headers={"X-Request-ID": "bad id"})

    request_id = response.headers["X-Request-ID"]
    assert request_id.startswith("req_")
    assert " " not in request_id


def test_readiness_failure_is_sanitized_and_logged() -> None:
    leak_marker = "database connection failed: marker=leak-sentinel"
    app = create_app(Settings(environment="test"))
    probe = ReadinessProbe(
        engine=cast(Engine, _FailingEngine(leak_marker)),
        redis=_HealthyRedis(),
    )

    with _capture_health_logs(logging.DEBUG) as captured, TestClient(app) as client:
        app.state.readiness_probe = probe
        response = client.get("/health/ready")

    body = response.json()
    assert response.status_code == 503
    assert body == {
        "status": "unavailable",
        "checks": {
            "database": {"status": "error"},
            "redis": {"status": "ok"},
        },
    }
    assert "detail" not in body["checks"]["database"]
    assert "RuntimeError" not in response.text
    assert leak_marker not in response.text

    records = {record.getMessage(): record for record in captured}
    summary = records["readiness_check_failed"]
    detail = records["readiness_check_failed_detail"]
    summary_extra = cast(Any, summary)
    detail_extra = cast(Any, detail)

    assert summary.name == "schorder.health"
    assert summary.levelno == logging.WARNING
    assert summary_extra.dependency == "database"
    assert summary_extra.public_code == "DATABASE_UNAVAILABLE"
    assert summary_extra.error_type == "RuntimeError"
    assert summary.exc_info is None

    assert detail.name == "schorder.health.detail"
    assert detail.levelno == logging.DEBUG
    assert detail_extra.dependency == "database"
    assert detail_extra.public_code == "DATABASE_UNAVAILABLE"
    assert detail.exc_info is not None

    summary_payload = json.loads(JsonFormatter().format(summary))
    assert summary_payload["dependency"] == "database"
    assert summary_payload["public_code"] == "DATABASE_UNAVAILABLE"
    assert summary_payload["error_type"] == "RuntimeError"
    assert "exception" not in summary_payload

    detail_payload = json.loads(JsonFormatter().format(detail))
    assert "Traceback (most recent call last)" in detail_payload["exception"]
    assert f"RuntimeError: {leak_marker}" in detail_payload["exception"]


def test_readiness_redis_failure_uses_redis_code() -> None:
    leak_marker = "redis authentication failed: marker=leak-sentinel"
    probe = ReadinessProbe(
        engine=cast(Engine, _HealthyEngine()),
        redis=_FailingRedis(leak_marker),
    )

    with _capture_health_logs(logging.DEBUG) as captured:
        result = probe.check()

    assert result.checks["database"].status == "ok"
    assert result.checks["redis"].status == "error"

    records = {record.getMessage(): record for record in captured}
    summary = records["readiness_check_failed"]
    detail = records["readiness_check_failed_detail"]
    summary_extra = cast(Any, summary)

    assert summary_extra.dependency == "redis"
    assert summary_extra.public_code == "REDIS_UNAVAILABLE"
    assert summary_extra.error_type == "RuntimeError"
    assert detail.exc_info is not None
    detail_payload = json.loads(JsonFormatter().format(detail))
    assert f"RuntimeError: {leak_marker}" in detail_payload["exception"]


def test_readiness_detail_log_is_suppressed_at_info_level() -> None:
    probe = ReadinessProbe(
        engine=cast(Engine, _HealthyEngine()),
        redis=_FailingRedis("redis unavailable"),
    )

    with _capture_health_logs(logging.INFO) as captured:
        probe.check()

    messages = [record.getMessage() for record in captured]
    assert "readiness_check_failed" in messages
    assert "readiness_check_failed_detail" not in messages
