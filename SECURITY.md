# Security Policy

## Supported scope

The current supported version is 1.0.x. Report suspected vulnerabilities privately to the repository owner through GitHub's private vulnerability reporting feature when available. Do not publish exploit details before a fix is available.

## Current safeguards

- Strict Pydantic input validation rejects extra fields and out-of-range values.
- Query length and pagination are bounded.
- Requests with a declared body larger than 16 KiB are rejected.
- Baseline browser security headers and a restrictive same-origin Content Security Policy are set.
- Trusted host validation can be enabled with ORBIT_ALLOWED_HOSTS.
- Containers run as a non-root user and Compose drops capabilities.

## Limitations

This prototype has no authentication, authorization, persistence, rate limiting, live-data adapter or production secrets. Do not expose it directly to the public Internet or use it for safety-critical decisions without a separate security and domain review. The request-size guard currently relies on the Content-Length header; place a body-size limit at the reverse proxy as well.
