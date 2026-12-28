# Security Policy

## Supported scope

The current supported version is 1.0.x. Report suspected vulnerabilities privately to the repository owner through GitHub's private vulnerability reporting feature when available. Do not publish exploit details before a fix is available.

## Current safeguards

- Strict Pydantic input validation rejects extra fields and out-of-range values.
- Query length and pagination are bounded.
- ASGI middleware rejects oversized request bodies using both Content-Length and actual streamed-byte counts.
- Request IDs are validated/generated and returned through the X-Request-ID response header.
- Request completion logs capture correlation, method, path, status, and latency without recording request bodies.
- Baseline browser security headers and a restrictive same-origin Content Security Policy are set.
- Trusted host validation can be enabled with ORBIT_ALLOWED_HOSTS.
- Containers run as a non-root user and Compose drops capabilities.

## Limitations

This prototype has no authentication, authorization, persistent audit store, rate limiting, live-data adapter, or production secrets. Do not expose it directly to the public Internet or use it for safety-critical decisions without a separate security and domain review. Apply request-size and rate limits at the reverse proxy as well as in the application.
