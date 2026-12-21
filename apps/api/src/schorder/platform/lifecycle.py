"""Application resource construction and shutdown."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis import Redis

from schorder.platform.config import Settings
from schorder.platform.database import build_engine, build_session_factory
from schorder.platform.health.service import ReadinessProbe
from schorder.platform.observability import configure_logging

logger = logging.getLogger("schorder.lifecycle")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Build dependencies once and release them deterministically on shutdown."""

    settings: Settings = app.state.settings
    configure_logging(settings.log_level)

    engine = build_engine(settings)
    session_factory = build_session_factory(engine)
    redis_client: Redis = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
    )
    readiness_probe = ReadinessProbe(engine=engine, redis=redis_client)

    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.redis = redis_client
    app.state.readiness_probe = readiness_probe
    logger.info("application_started", extra={"service": "schorder-api"})

    try:
        yield
    finally:
        redis_client.close()
        engine.dispose()
        logger.info("application_stopped", extra={"service": "schorder-api"})
