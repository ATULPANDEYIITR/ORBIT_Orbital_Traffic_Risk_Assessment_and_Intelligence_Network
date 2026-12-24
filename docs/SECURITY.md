# Security Notes

The API rejects unexpected input fields, bounds numeric values, caps search length/page size, and limits declared request bodies. Responses include baseline browser security headers and a Content Security Policy. An optional trusted-host allowlist is available through ORBIT_ALLOWED_HOSTS.

The UI has no third-party script, font or analytics dependency. Dynamic text derived from API records is HTML-escaped before insertion. CSV fields are quoted and embedded quote characters are doubled.

The container uses a non-root runtime user. Compose binds to loopback, enables a read-only filesystem, mounts a small no-exec temporary filesystem, drops Linux capabilities, and enables no-new-privileges.

The app does not implement authentication, authorization, rate limiting or persistent data protection. The request-size middleware checks Content-Length; enforce request limits at an ingress proxy as well. Use TLS, monitoring, access controls and a security review before remote exposure.
