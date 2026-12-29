"""Safe operation MCP tools (read-only by default; writes require confirmation)."""

from __future__ import annotations

from MISSASI.mcp.policy import redact
from MISSASI.services.health import collect_host_health


def register(server) -> None:
    server.tool(
        "run_recovery_check",
        "Run a read-only host recovery check.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(collect_host_health()),
    )
