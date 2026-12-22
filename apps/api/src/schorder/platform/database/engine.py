"""Build SQLAlchemy engines from validated settings."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import NullPool

from schorder.platform.config import Settings


def build_engine(settings: Settings, *, use_null_pool: bool = False) -> Engine:
    """Build a synchronous psycopg engine.

    ``NullPool`` is useful for migration and short-lived test processes. The API keeps a
    small bounded pool so database failures are visible before unbounded connection growth.
    """

    connect_args = {"connect_timeout": settings.database_connect_timeout_seconds}

    if use_null_pool:
        return create_engine(
            settings.database_url,
            connect_args=connect_args,
            poolclass=NullPool,
            pool_pre_ping=True,
        )

    return create_engine(
        settings.database_url,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_size=5,
        max_overflow=10,
        pool_timeout=settings.database_pool_timeout_seconds,
    )
