"""Session factory and safe session lifecycle helpers."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

type SessionFactory = sessionmaker[Session]


def build_session_factory(engine: Engine) -> SessionFactory:
    """Build the application session factory."""

    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@contextmanager
def session_scope(session_factory: SessionFactory) -> Iterator[Session]:
    """Close a session even when the caller raises."""

    session = session_factory()
    try:
        yield session
    finally:
        session.close()
