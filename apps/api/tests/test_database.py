"""Database engine timeout tests."""

import socket
import threading
import time

import pytest
from sqlalchemy.pool import QueuePool

from schorder.platform.config import Settings
from schorder.platform.database import build_engine
from schorder.platform.health.service import ReadinessProbe


class _HealthyRedis:
    def ping(self) -> bool:
        return True


def _accept_without_responding(listener: socket.socket, release: threading.Event) -> None:
    listener.settimeout(5)
    try:
        connection, _ = listener.accept()
    except OSError:
        return
    with connection:
        release.wait(timeout=10)


def test_pool_uses_configured_timeout() -> None:
    settings = Settings(environment="test", database_pool_timeout_seconds=7)
    engine = build_engine(settings)

    try:
        assert isinstance(engine.pool, QueuePool)
        assert engine.pool.timeout() == 7.0
    finally:
        engine.dispose()


@pytest.mark.parametrize("use_null_pool", [False, True])
def test_unresponsive_database_connection_times_out(use_null_pool: bool) -> None:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    release = threading.Event()
    server = threading.Thread(
        target=_accept_without_responding,
        args=(listener, release),
        daemon=True,
    )
    server.start()

    settings = Settings(
        environment="test",
        database_url=f"postgresql+psycopg://schorder:secret@127.0.0.1:{port}/schorder",
        database_connect_timeout_seconds=1,
    )
    engine = build_engine(settings, use_null_pool=use_null_pool)
    started = time.monotonic()

    try:
        result = ReadinessProbe(engine=engine, redis=_HealthyRedis()).check()
    finally:
        elapsed = time.monotonic() - started
        engine.dispose()
        release.set()
        server.join(timeout=2)
        listener.close()

    assert result.checks["database"].status == "error"
    assert elapsed < 4.0
