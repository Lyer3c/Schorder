"""Request correlation middleware for structured logs and error responses."""

import logging
import re
from contextvars import ContextVar, Token
from time import perf_counter
from typing import cast

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from schorder.platform.ids import new_request_id

REQUEST_ID_HEADER = "X-Request-ID"
_VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)
logger = logging.getLogger("schorder.http")


def get_request_id() -> str | None:
    """Return the current request identifier, if execution is inside an HTTP request."""

    return _request_id_context.get()


class RequestContextMiddleware:
    """Attach a validated request ID to context, response headers and access logs."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming_request_id = Headers(scope=scope).get(REQUEST_ID_HEADER)
        request_id = (
            incoming_request_id
            if incoming_request_id and _VALID_REQUEST_ID.fullmatch(incoming_request_id)
            else new_request_id()
        )
        token: Token[str | None] = _request_id_context.set(request_id)
        started_at = perf_counter()
        status_code = 500
        response_started = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal status_code, response_started
            if message["type"] == "http.response.start":
                response_started = True
                status_code = cast(int, message["status"])
                headers = MutableHeaders(scope=message)
                headers[REQUEST_ID_HEADER] = request_id
            await send(message)

        method = cast(str, scope.get("method", ""))
        path = cast(str, scope.get("path", ""))
        try:
            try:
                await self.app(scope, receive, send_with_request_id)
            except Exception as exc:
                logger.error(
                    "unhandled_exception",
                    exc_info=(type(exc), exc, exc.__traceback__),
                )
                if response_started:
                    raise
                response = JSONResponse(
                    status_code=500,
                    content={
                        "code": "INTERNAL_ERROR",
                        "message": "服务器内部错误",
                        "request_id": request_id,
                        "details": {},
                    },
                    headers={REQUEST_ID_HEADER: request_id},
                )
                await response(scope, receive, send)
        finally:
            logger.info(
                "request_completed",
                extra={
                    "http_method": method,
                    "http_path": path,
                    "http_status": status_code,
                    "duration_ms": round((perf_counter() - started_at) * 1000, 2),
                },
            )
            _request_id_context.reset(token)
