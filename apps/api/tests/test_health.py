"""Liveness and request-correlation tests."""

from fastapi.testclient import TestClient

from schorder.main import create_app
from schorder.platform.config import Settings


def _test_client() -> TestClient:
    settings = Settings(environment="test")
    return TestClient(create_app(settings))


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
