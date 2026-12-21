"""Top-level HTTP router.

Business APIs will live under ``/api/v1``. Health endpoints remain stable and unversioned for
process supervisors, container orchestration and local diagnostics.
"""

from fastapi import APIRouter

from schorder import __version__
from schorder.platform.health import router as health_router

router = APIRouter()
router.include_router(health_router)


@router.get("/", include_in_schema=False)
def service_root() -> dict[str, str]:
    return {"name": "Schorder API", "version": __version__, "docs": "/docs"}
