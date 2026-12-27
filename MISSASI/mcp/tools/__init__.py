"""MCP tool registration."""


def register_all(server) -> None:
    from MISSASI.mcp.tools import (
        assistant,
        backups,
        devices,
        devtools,
        diagnostics,
        operations,
        status,
    )

    status.register(server)
    diagnostics.register(server)
    devices.register(server)
    backups.register(server)
    assistant.register(server)
    operations.register(server)
    devtools.register(server)
