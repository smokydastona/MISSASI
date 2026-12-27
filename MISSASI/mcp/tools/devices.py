"""Device registry MCP tools (read-only inspection; writes require confirmation)."""

from __future__ import annotations

from MISSASI.mcp.policy import redact
from MISSASI.security.devices import DeviceRegistry


def register(server) -> None:
    server.tool(
        "list_devices",
        "List enrolled devices from a state directory.",
        {
            "type": "object",
            "properties": {"state_dir": {"type": "string"}},
            "required": ["state_dir"],
            "additionalProperties": False,
        },
        lambda state_dir: redact({"devices": DeviceRegistry(state_dir).list_devices()}),
    )
