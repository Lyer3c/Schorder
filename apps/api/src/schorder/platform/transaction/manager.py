"""Explicit transaction boundary used by application services."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session


@contextmanager
def transaction(session: Session) -> Iterator[None]:
    """Commit one service operation atomically and roll back on any exception."""

    if session.in_transaction():
        raise RuntimeError("transaction() cannot start inside an active transaction")
    try:
        yield
        session.commit()
    except BaseException:
        session.rollback()
        raise
