"""Readiness probes for required local and production dependencies."""

import logging
from dataclasses import dataclass
from typing import Literal, Protocol

from sqlalchemy import Engine, text

CheckState = Literal["ok", "error"]
PublicCode = Literal["DATABASE_UNAVAILABLE", "REDIS_UNAVAILABLE"]

logger = logging.getLogger("schorder.health")
detail_logger = logging.getLogger("schorder.health.detail")


class RedisPing(Protocol):
    """The subset of a Redis client needed by readiness checks."""

    def ping(self) -> bool: ...


@dataclass(frozen=True, slots=True)
class DependencyCheck:
    status: CheckState


@dataclass(frozen=True, slots=True)
class ReadinessResult:
    checks: dict[str, DependencyCheck]

    @property
    def ready(self) -> bool:
        return all(check.status == "ok" for check in self.checks.values())


class ReadinessProbe:
    """Check only dependencies required to serve requests."""

    def __init__(self, engine: Engine, redis: RedisPing) -> None:
        self._engine = engine
        self._redis = redis

    def check(self) -> ReadinessResult:
        checks = {
            "database": self._check_database(),
            "redis": self._check_redis(),
        }
        return ReadinessResult(checks=checks)

    def _check_database(self) -> DependencyCheck:
        try:
            with self._engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except Exception as exc:
            self._record_failure(
                dependency="database",
                public_code="DATABASE_UNAVAILABLE",
                exc=exc,
            )
            return DependencyCheck(status="error")
        return DependencyCheck(status="ok")

    def _check_redis(self) -> DependencyCheck:
        try:
            self._redis.ping()
        except Exception as exc:
            self._record_failure(
                dependency="redis",
                public_code="REDIS_UNAVAILABLE",
                exc=exc,
            )
            return DependencyCheck(status="error")
        return DependencyCheck(status="ok")

    @staticmethod
    def _record_failure(
        *,
        dependency: str,
        public_code: PublicCode,
        exc: Exception,
    ) -> None:
        logger.warning(
            "readiness_check_failed",
            extra={
                "dependency": dependency,
                "public_code": public_code,
                "error_type": type(exc).__name__,
            },
        )
        detail_logger.debug(
            "readiness_check_failed_detail",
            extra={
                "dependency": dependency,
                "public_code": public_code,
            },
            exc_info=(type(exc), exc, exc.__traceback__),
        )
