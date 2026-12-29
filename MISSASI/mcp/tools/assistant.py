"""Assistant MCP tool (read-only query)."""

from __future__ import annotations

from MISSASI.mcp.policy import redact


def register(server) -> None:
    server.tool(
        "assistant_status",
        "Return whether the assistant feature is available.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(
            {"available": True, "note": "Use MISSASI-features to enable the assistant."}
        ),
    )
