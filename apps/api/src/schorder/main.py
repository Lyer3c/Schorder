"""FastAPI application factory and importable ASGI entry point."""

from fastapi import FastAPI

from schorder import __version__
from schorder.api.router import router
from schorder.platform.config import Settings, get_settings
from schorder.platform.errors import register_exception_handlers
from schorder.platform.lifecycle import lifespan
from schorder.platform.observability import RequestContextMiddleware, configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create an application with explicit settings for tests or deployment."""

    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)
    app = FastAPI(
        title="Schorder API",
        version=__version__,
        description="Campus ordering platform API",
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    app.include_router(router)
    return app


app = create_app()
