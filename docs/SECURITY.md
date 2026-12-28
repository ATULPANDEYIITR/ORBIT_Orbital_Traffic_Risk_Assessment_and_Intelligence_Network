# Security Notes

## Implemented safeguards

- Strict Pydantic input validation rejects extra fields and out-of-range values.
- Query length and pagination are bounded.
- ASGI middleware checks declared request size and counts actual streamed bytes, rejecting oversized bodies with HTTP 413.
- Malformed or duplicate Content-Length headers are rejected with HTTP 400.
- Request IDs are limited to a safe character set and length. Invalid IDs are replaced; all responses receive an X-Request-ID header.
- Request completion logs include request ID, HTTP method, path, status code, and elapsed milliseconds. Request/response bodies and credentials are not logged.
- Responses include nosniff, frame, referrer, permissions, and Content Security Policy headers.
- Optional trusted-host validation can be enabled with ORBIT_ALLOWED_HOSTS.
- The UI has no third-party script, font, or analytics dependency. Dynamic text derived from catalog records is HTML-escaped before insertion; CSV fields are quoted and embedded quote characters are doubled.
- The container uses a non-root runtime user. Compose binds to loopback, uses a read-only filesystem, mounts a small no-exec temporary filesystem, drops Linux capabilities, and enables no-new-privileges.

## Remaining limitations

The prototype has no authentication, authorization, persistent audit store, rate limiting, database, live-data adapter, or production secrets management. Request IDs and process logs are observability aids, not an immutable audit system. In-memory readiness only verifies that the synthetic catalog loaded.

Do not expose this application directly to the public Internet. Remote deployment requires TLS, identity and access controls, shared rate limiting, ingress body-size limits, log collection/retention, dependency review, incident response, backup/recovery design, and orbital-domain validation. The heuristic score and orbital estimates must never be used for operational flight-safety decisions.
