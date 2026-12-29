"""Restore MCP read-only enforcement (R-006)."""
from pathlib import Path

path = Path("MISSASI/mcp/server.py")
text = path.read_text()

# 1. Add _tool_read_only dict and _admin_mode flag to __init__
old_init = """        self._tools: dict[str, Callable[..., Any]] = {}
        self._tool_schemas: dict[str, dict] = {}
        self._tool_descriptions: dict[str, dict] = {}
        self._read_only = True"""
new_init = """        self._tools: dict[str, Callable[..., Any]] = {}
        self._tool_schemas: dict[str, dict] = {}
        self._tool_descriptions: dict[str, dict] = {}
        self._tool_read_only: dict[str, bool] = {}
        self._read_only = True
        self._admin_mode = False"""
assert old_init in text
text = text.replace(old_init, new_init, 1)

# 2. Store per-tool read_only flag
old_tool = """        self._tools[name] = handler
        self._tool_schemas[name] = input_schema
        self._tool_descriptions[name] = description
        if not read_only:
            self._read_only = False"""
new_tool = """        self._tools[name] = handler
        self._tool_schemas[name] = input_schema
        self._tool_descriptions[name] = description
        self._tool_read_only[name] = read_only
        if not read_only:
            self._read_only = False"""
assert old_tool in text
text = text.replace(old_tool, new_tool, 1)

# 3. Enforce read-only in tools/call
old_call = """                args = params.get("arguments") or {}
                content = self._tools[name](**args)"""
new_call = """                args = params.get("arguments") or {}
                if not self._tool_read_only.get(name, True) and self._read_only and not self._admin_mode:
                    raise McpError(-32001, "tool is disabled in read-only mode: " + name)
                content = self._tools[name](**args)"""
assert old_call in text
text = text.replace(old_call, new_call, 1)

# 4. Add admin/set_mode method
old_ping = """            elif method == "ping":
                result = {}
            else:"""
new_ping = """            elif method == "ping":
                result = {}
            elif method == "admin/set_mode":
                enabled = params.get("arguments", {}).get("admin_mode", False)
                if not isinstance(enabled, bool):
                    raise McpError(-32602, "admin_mode must be a boolean")
                self._admin_mode = enabled
                result = {"admin_mode": self._admin_mode}
            else:"""
assert old_ping in text
text = text.replace(old_ping, new_ping, 1)

path.write_text(text)
print("MCP server.py fixed: read-only enforcement restored")
