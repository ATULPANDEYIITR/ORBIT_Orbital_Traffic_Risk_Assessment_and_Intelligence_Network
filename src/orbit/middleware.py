"""Small dependency-free ASGI middleware for request safety and observability."""

from __future__ import annotations

import logging
import re
import time
import uuid

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger("orbit.http")
_REQUEST_ID_PATTERN = re.compile(rb"[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_SECURITY_HEADERS = (
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"strict-origin-when-cross-origin"),
    (b"permissions-policy", b"camera=(), microphone=(), geolocation=()"),
    (
        b"content-security-policy",
        (
            b"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            b"img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; "
            b"base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        ),
    ),
)


class _RequestBodyTooLarge(Exception):
    """Raised when the streamed request body exceeds the configured budget."""


class RequestContextMiddleware:
    """Attach a safe request ID to the ASGI scope, response, and completion log."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        supplied = next(
            (value for name, value in scope.get("headers", []) if name.lower() == b"x-request-id"),
            b"",
        )
        request_id = (
            supplied.decode("ascii")
            if _REQUEST_ID_PATTERN.fullmatch(supplied)
            else uuid.uuid4().hex
        )
        scope.setdefault("state", {})["request_id"] = request_id
        started = time.perf_counter()
        status_code = 500

        async def send_with_context(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
                managed_headers = {b"x-request-id", *(name for name, _ in _SECURITY_HEADERS)}
                headers = [
                    (name, value)
                    for name, value in message.get("headers", [])
                    if name.lower() not in managed_headers
                ]
                headers.append((b"x-request-id", request_id.encode("ascii")))
                headers.extend(_SECURITY_HEADERS)
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_context)
        finally:
            logger.info(
                "http_request_complete",
                extra={
                    "request_id": request_id,
                    "http_method": scope.get("method", ""),
                    "http_path": scope.get("path", ""),
                    "http_status_code": status_code,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                },
            )


class RequestSizeLimitMiddleware:
    """Reject oversized bodies using both Content-Length and actual streamed bytes."""

    def __init__(self, app: ASGIApp, max_body_bytes: int = 16_384) -> None:
        if max_body_bytes < 1:
            raise ValueError("max_body_bytes must be positive")
        self.app = app
        self.max_body_bytes = max_body_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        lengths = [
            value for name, value in scope.get("headers", []) if name.lower() == b"content-length"
        ]
        if len(lengths) > 1 or (lengths and not lengths[0].isdigit()):
            await JSONResponse(
                status_code=400,
                content={"detail": "Invalid Content-Length header."},
            )(scope, receive, send)
            return
        if lengths and int(lengths[0]) > self.max_body_bytes:
            await JSONResponse(
                status_code=413,
                content={"detail": "Request body too large."},
            )(scope, receive, send)
            return

        received_bytes = 0
        response_started = False

        async def limited_receive() -> Message:
            nonlocal received_bytes
            message = await receive()
            if message["type"] == "http.request":
                received_bytes += len(message.get("body", b""))
                if received_bytes > self.max_body_bytes:
                    raise _RequestBodyTooLarge
            return message

        async def tracking_send(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracking_send)
        except _RequestBodyTooLarge:
            if response_started:
                raise
            await JSONResponse(
                status_code=413,
                content={"detail": "Request body too large."},
            )(scope, receive, send)
