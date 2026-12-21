"""HTTP endpoints for orchestration and local diagnostics."""

from typing import Literal, cast

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

from schorder import __version__
from schorder.platform.health.service import ReadinessProbe

router = APIRouter(prefix="/health", tags=["health"])


class LiveResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str


class DependencyCheckResponse(BaseModel):
    status: Literal["ok", "error"]
    detail: str | None = None


class ReadyResponse(BaseModel):
    status: Literal["ready", "unavailable"]
    checks: dict[str, DependencyCheckResponse]


@router.get("/live", response_model=LiveResponse)
def live() -> LiveResponse:
    """Report that the API process can execute requests."""

    return LiveResponse(status="ok", service="schorder-api", version=__version__)


@router.get(
    "/ready",
    response_model=ReadyResponse,
    responses={
        503: {"model": ReadyResponse, "description": "A required dependency is unavailable"}
    },
)
def ready(request: Request, response: Response) -> ReadyResponse:
    """Report whether required dependencies are currently usable."""

    probe = cast(ReadinessProbe, request.app.state.readiness_probe)
    result = probe.check()
    if not result.ready:
        response.status_code = 503
    return ReadyResponse(
        status="ready" if result.ready else "unavailable",
        checks={
            name: DependencyCheckResponse(status=check.status, detail=check.detail)
            for name, check in result.checks.items()
        },
    )
