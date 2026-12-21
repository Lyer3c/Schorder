"""PostgreSQL and Redis integration checks."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from schorder.main import create_app
from schorder.platform.audit import AuditEvent, AuditLog, append_audit_event
from schorder.platform.config import Settings
from schorder.platform.database.engine import build_engine
from schorder.platform.ids import new_uuid4
from schorder.platform.outbox import OutboxEvent, OutboxMessage, enqueue_outbox_event

pytestmark = pytest.mark.integration


def _settings() -> Settings:
    base = Settings(environment="test")
    test_database_url = os.environ.get("SCHORDER_TEST_DATABASE_URL") or base.test_database_url
    if test_database_url is None:
        pytest.fail("SCHORDER_TEST_DATABASE_URL is required for integration tests")
    return Settings(environment="test", database_url=test_database_url)


def test_readiness_reports_database_and_redis() -> None:
    with TestClient(create_app(_settings())) as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {
            "database": {"status": "ok", "detail": None},
            "redis": {"status": "ok", "detail": None},
        },
    }


def test_audit_and_outbox_records_are_persisted() -> None:
    settings = _settings()
    engine = build_engine(settings, use_null_pool=True)
    audit_id = new_uuid4()
    aggregate_id = new_uuid4()

    try:
        with Session(engine) as session:
            audit = append_audit_event(
                session,
                AuditEvent(
                    actor_type="SYSTEM",
                    action="M0_TEST",
                    resource_type="PLATFORM",
                    resource_id=audit_id,
                    request_id="req_integration",
                    details={"safe": True},
                ),
            )
            outbox = enqueue_outbox_event(
                session,
                OutboxMessage(
                    event_type="m0.test",
                    aggregate_type="platform",
                    aggregate_id=aggregate_id,
                    payload={"audit_id": str(audit_id)},
                ),
            )
            session.flush()

            assert (
                session.scalar(select(AuditLog).where(AuditLog.resource_id == audit_id)) is not None
            )
            stored_outbox = session.scalar(
                select(OutboxEvent).where(OutboxEvent.aggregate_id == aggregate_id)
            )
            assert stored_outbox is not None
            assert stored_outbox.status == "PENDING"
            assert audit.id is not None
            assert outbox.id is not None
            session.rollback()
    finally:
        engine.dispose()
