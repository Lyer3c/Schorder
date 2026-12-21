"""Application exceptions that are safe to translate into API responses."""

from collections.abc import Mapping
from typing import Any


class AppError(Exception):
    """A controlled error with a stable machine-readable code."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int = 400,
        details: Mapping[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = dict(details or {})
