"""Write-side repository for transactional outbox events."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from schorder.platform.outbox.models import OutboxEvent, OutboxStatus


@dataclass(frozen=True, slots=True)
class OutboxMessage:
    event_type: str
    aggregate_type: str
    aggregate_id: UUID
    payload: dict[str, Any] = field(default_factory=dict)


def enqueue_outbox_event(session: Session, message: OutboxMessage) -> OutboxEvent:
    """Persist an outbox event in the same transaction as the business change."""

    record = OutboxEvent(
        event_type=message.event_type,
        aggregate_type=message.aggregate_type,
        aggregate_id=message.aggregate_id,
        payload=message.payload,
        status=OutboxStatus.PENDING.value,
    )
    session.add(record)
    session.flush()
    return record
