from __future__ import annotations

from unittest.mock import patch

from orbit import cli


def test_cli_uses_local_defaults() -> None:
    with patch("orbit.cli.uvicorn.run") as run:
        with patch.dict("os.environ", {}, clear=True):
            cli.main()
    run.assert_called_once_with(
        "orbit.api:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
    )


def test_cli_reads_environment_settings() -> None:
    with patch("orbit.cli.uvicorn.run") as run:
        with patch.dict(
            "os.environ",
            {"ORBIT_HOST": "0.0.0.0", "ORBIT_PORT": "8010", "ORBIT_RELOAD": "true", "ORBIT_LOG_LEVEL": "warning"},
        ):
            cli.main()
    run.assert_called_once_with(
        "orbit.api:app",
        host="0.0.0.0",
        port=8010,
        reload=True,
        log_level="warning",
    )
