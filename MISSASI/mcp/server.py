"""MISSASI MCP server: stdio JSON-RPC 2.0 implementing the Model Context Protocol.

The server is read-only by default. It exposes MISSASI status, diagnostics,
device, backup, and assistant tools over stdio. It never executes arbitrary
shell commands, never bypasses device scopes or gateway authentication, and
never logs secrets or private keys.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from typing import Any


class McpError(Exception):
    def __init__(self, code: int, message: str) -> None:
        self.code = code
        self.message = message


PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "missasi-mcp", "version": "0.1.0"}


class McpServer:
    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., Any]] = {}
        self._tool_schemas: dict[str, dict] = {}
        self._tool_descriptions: dict[str, str] = {}
        self._tool_read_only: dict[str, bool] = {}
        self._read_only = True

    def tool(
        self,
        name: str,
        description: str,
        input_schema: dict,
        handler: Callable[..., Any],
        *,
        read_only: bool = True,
    ) -> None:
        self._tools[name] = handler
        self._tool_schemas[name] = input_schema
        self._tool_descriptions[name] = description
        self._tool_read_only[name] = read_only

    def handle(self, request: dict) -> dict | None:
        method = request.get("method")
        params = request.get("params") or {}
        req_id = request.get("id")

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                }
            elif method == "notifications/initialized":
                return None
            elif method == "tools/list":
                result = {
                    "tools": [
                        {
                            "name": name,
                            "description": self._tool_descriptions[name],
                            "inputSchema": self._tool_schemas[name],
                        }
                        for name in sorted(self._tools)
                    ]
                }
            elif method == "tools/call":
                name = params.get("name")
                if name not in self._tools:
                    raise McpError(-32601, f"unknown tool: {name}")
                if not self._tool_read_only.get(name, False) and self._read_only:
                    raise McpError(-32001, f"tool is disabled in read-only mode: {name}")
                args = params.get("arguments") or {}
                content = self._tools[name](**args)
                result = {"content": [{"type": "text", "text": json.dumps(content, default=str)}]}
            elif method == "ping":
                result = {}
            else:
                raise McpError(-32601, f"method not found: {method}")
        except McpError as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": exc.code, "message": exc.message}}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}

        if req_id is None:
            return None
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def run(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                request = json.loads(line)
            except json.JSONDecodeError:
                continue
            response = self.handle(request)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()


def main() -> int:
    from MISSASI.mcp.tools import register_all

    server = McpServer()
    register_all(server)
    server.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
