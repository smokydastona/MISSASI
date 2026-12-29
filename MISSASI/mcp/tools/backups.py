"""Backup MCP tools (read-only status; creation requires confirmation)."""

from __future__ import annotations

from pathlib import Path

from MISSASI.mcp.policy import redact, safe_path
from MISSASI.recovery.backup import list_backups
from MISSASI.recovery.destinations import LocalDirectoryDestination


def register(server) -> None:
    server.tool(
        "list_backups",
        "List backup archives in a destination directory.",
        {
            "type": "object",
            "properties": {"destination": {"type": "string"}},
            "required": ["destination"],
            "additionalProperties": False,
        },
        lambda destination: redact(
            {"backups": list_backups(LocalDirectoryDestination(safe_path(destination)))}
        ),
    )
