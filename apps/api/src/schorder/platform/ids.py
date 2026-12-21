"""Public identifier and request identifier generation."""

from uuid import UUID, uuid4


def new_uuid4() -> UUID:
    """Return a random UUIDv4 that does not encode creation time."""

    return uuid4()


def new_request_id() -> str:
    """Return an opaque request identifier suitable for logs and error envelopes."""

    return f"req_{uuid4().hex}"
