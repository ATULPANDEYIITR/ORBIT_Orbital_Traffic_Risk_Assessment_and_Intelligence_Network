"""Command-line entry point for the ORBIT web service."""

from __future__ import annotations

import os

import uvicorn


def main() -> None:
    """Start the ORBIT ASGI application with environment-based settings."""
    uvicorn.run(
        "orbit.api:app",
        host=os.getenv("ORBIT_HOST", "127.0.0.1"),
        port=int(os.getenv("ORBIT_PORT", "8000")),
        reload=os.getenv("ORBIT_RELOAD", "false").lower() == "true",
        log_level=os.getenv("ORBIT_LOG_LEVEL", "info").lower(),
    )
