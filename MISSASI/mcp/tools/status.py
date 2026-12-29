"""Status and capability MCP tools (read-only)."""

from __future__ import annotations

import importlib.metadata
from pathlib import Path

from MISSASI.core.capabilities import INITIAL_CAPABILITIES
from MISSASI.mcp.policy import redact
from MISSASI.services.health import collect_host_health
from MISSASI.tools.register import load as load_register


def register(server) -> None:
    server.tool(
        "get_system_status",
        "Return host health and service status.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(collect_host_health()),
    )
    server.tool(
        "get_capabilities",
        "Return the machine-readable capability register.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(load_register()),
    )
    server.tool(
        "get_initial_capabilities",
        "Return the declared capability set with evidence levels.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(
            [
                {
                    "name": c.name,
                    "state": c.state.value,
                    "evidence": c.evidence.value,
                    "detail": c.detail,
                }
                for c in INITIAL_CAPABILITIES
            ]
        ),
    )
    server.tool(
        "get_missasi_version",
        "Return the MISSASI package version.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: {"version": _missasi_version()},
    )
    server.tool(
        "list_validation_reports",
        "List validation report files under the validation directory.",
        {
            "type": "object",
            "properties": {"root": {"type": "string"}},
            "additionalProperties": False,
        },
        lambda root=".": {
            "files": sorted(
                str(p) for p in Path(root).joinpath("validation").glob("*.json")
            )
        },
    )


def _missasi_version() -> str:
    try:
        return importlib.metadata.version("MISSASI")
    except importlib.metadata.PackageNotFoundError:
        pass
    try:
        from pathlib import Path

        import tomllib

        data = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
        return data["project"]["version"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        pass
    try:
        from pathlib import Path

        return Path("VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "unknown"
