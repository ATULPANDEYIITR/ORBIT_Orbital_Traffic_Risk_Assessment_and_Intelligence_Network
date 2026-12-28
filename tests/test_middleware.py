from __future__ import annotations

import asyncio
from typing import Any

from orbit.middleware import RequestContextMiddleware, RequestSizeLimitMiddleware


def invoke_asgi(
    app: Any,
    *,
    chunks: list[bytes] | None = None,
    headers: list[tuple[bytes, bytes]] | None = None,
) -> list[dict[str, Any]]:
    messages = [
        {
            "type": "http.request",
            "body": chunk,
            "more_body": index < len(chunks or []) - 1,
        }
        for index, chunk in enumerate(chunks or [b""])
    ]
    sent: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        if messages:
            return messages.pop(0)
        return {"type": "http.disconnect"}

    async def send(message: dict[str, Any]) -> None:
        sent.append(message)

    scope: dict[str, Any] = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/upload",
        "raw_path": b"/upload",
        "query_string": b"",
        "headers": headers or [],
        "server": ("test", 80),
        "client": ("127.0.0.1", 12345),
        "state": {},
    }
    asyncio.run(app(scope, receive, send))
    return sent


async def echo_body(scope: dict[str, Any], receive: Any, send: Any) -> None:
    body = bytearray()
    while True:
        message = await receive()
        if message["type"] == "http.disconnect":
            break
        body.extend(message.get("body", b""))
        if not message.get("more_body", False):
            break
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": bytes(body)})


def response_status(messages: list[dict[str, Any]]) -> int:
    return next(message["status"] for message in messages if message["type"] == "http.response.start")


def response_headers(messages: list[dict[str, Any]]) -> dict[bytes, bytes]:
    start = next(message for message in messages if message["type"] == "http.response.start")
    return dict(start["headers"])


def test_streamed_body_without_content_length_is_limited() -> None:
    middleware = RequestSizeLimitMiddleware(echo_body, max_body_bytes=5)
    sent = invoke_asgi(middleware, chunks=[b"123", b"456"])
    assert response_status(sent) == 413


def test_body_at_exact_limit_is_accepted() -> None:
    middleware = RequestSizeLimitMiddleware(echo_body, max_body_bytes=5)
    sent = invoke_asgi(middleware, chunks=[b"123", b"45"])
    assert response_status(sent) == 200


def test_malformed_content_length_is_rejected() -> None:
    middleware = RequestSizeLimitMiddleware(echo_body, max_body_bytes=5)
    sent = invoke_asgi(middleware, headers=[(b"content-length", b"five")])
    assert response_status(sent) == 400


def test_declared_oversize_is_rejected_before_body_read() -> None:
    middleware = RequestSizeLimitMiddleware(echo_body, max_body_bytes=5)
    sent = invoke_asgi(middleware, headers=[(b"content-length", b"6")])
    assert response_status(sent) == 413


def test_request_id_is_returned_and_untrusted_values_are_replaced() -> None:
    middleware = RequestContextMiddleware(echo_body)
    sent = invoke_asgi(middleware, headers=[(b"x-request-id", b"bad\\r\\nvalue")])
    request_id = response_headers(sent)[b"x-request-id"]
    assert request_id
    assert request_id != b"bad\\r\\nvalue"
    assert len(request_id) == 32


def test_valid_request_id_is_preserved() -> None:
    middleware = RequestContextMiddleware(echo_body)
    sent = invoke_asgi(middleware, headers=[(b"x-request-id", b"orbit-req-42")])
    assert response_headers(sent)[b"x-request-id"] == b"orbit-req-42"
