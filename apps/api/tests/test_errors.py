"""Stable error-envelope tests."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from schorder.main import create_app
from schorder.platform.config import Settings
from schorder.platform.errors import AppError


def _app() -> FastAPI:
    app = create_app(Settings(environment="test"))

    @app.get("/controlled-error")
    def controlled_error() -> None:
        raise AppError("TEST_CONFLICT", "controlled", status_code=409, details={"field": "value"})

    @app.get("/unexpected-error")
    def unexpected_error() -> None:
        raise RuntimeError("must not leak to the caller")

    @app.get("/validated")
    def validated(number: int) -> dict[str, int]:
        return {"number": number}

    return app


def test_controlled_error_uses_envelope() -> None:
    with TestClient(_app(), raise_server_exceptions=False) as client:
        response = client.get("/controlled-error")

    body = response.json()
    assert response.status_code == 409
    assert body["code"] == "TEST_CONFLICT"
    assert body["message"] == "controlled"
    assert body["details"] == {"field": "value"}
    assert body["request_id"] == response.headers["X-Request-ID"]


def test_unexpected_error_is_sanitized() -> None:
    with TestClient(_app(), raise_server_exceptions=False) as client:
        response = client.get("/unexpected-error")

    body = response.json()
    assert response.status_code == 500
    assert body["code"] == "INTERNAL_ERROR"
    assert "RuntimeError" not in response.text
    assert "must not leak" not in response.text
    assert body["request_id"] == response.headers["X-Request-ID"]


def test_not_found_uses_envelope() -> None:
    with TestClient(_app()) as client:
        response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]


def test_validation_error_does_not_echo_input() -> None:
    with TestClient(_app()) as client:
        response = client.get("/validated", params={"number": "not-an-int"})

    body = response.json()
    assert response.status_code == 422
    assert body["code"] == "VALIDATION_ERROR"
    assert "not-an-int" not in response.text
