"""Stable API error types and response handlers."""

from schorder.platform.errors.exceptions import AppError
from schorder.platform.errors.handlers import register_exception_handlers

__all__ = ["AppError", "register_exception_handlers"]
