"""Write-side repository for audit records."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from schorder.platform.audit.models import AuditLog


@dataclass(frozen=True, slots=True)
class AuditEvent:
    actor_type: str
    action: str
    resource_type: str
    actor_id: UUID | None = None
    resource_id: UUID | None = None
    request_id: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


def append_audit_event(session: Session, event: AuditEvent) -> AuditLog:
    """Append an audit fact inside the caller's transaction."""

    record = AuditLog(
        actor_type=event.actor_type,
        actor_id=event.actor_id,
        action=event.action,
        resource_type=event.resource_type,
        resource_id=event.resource_id,
        request_id=event.request_id,
        details=event.details,
    )
    session.add(record)
    session.flush()
    return record
