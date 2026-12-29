import io
import json
import unittest

from MISSASI.mcp.server import McpServer
from MISSASI.mcp.tools import register_all


class McpServerTests(unittest.TestCase):
    def setUp(self):
        self.server = McpServer()
        register_all(self.server)

    def test_tools_list_is_sorted_and_nonempty(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        )
        self.assertIsNotNone(response)
        tools = response["result"]["tools"]
        names = [tool["name"] for tool in tools]
        self.assertEqual(names, sorted(names))
        self.assertGreater(len(names), 0)

    def test_initialize(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
        )
        self.assertEqual(response["result"]["protocolVersion"], "2024-11-05")
        self.assertIn("tools", response["result"]["capabilities"])

    def test_unknown_tool_returns_error(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "nope", "arguments": {}}}
        )
        self.assertIn("error", response)
        self.assertEqual(response["error"]["code"], -32601)

    def test_tool_call_returns_content(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "get_missasi_version", "arguments": {}}}
        )
        self.assertIn("result", response)
        self.assertIn("content", response["result"])

    def test_mutating_development_tools_are_rejected_in_read_only_mode(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "run_compile_check", "arguments": {}}}
        )
        self.assertEqual(response["error"]["code"], -32001)

    def test_malformed_tool_args_rejected(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "list_devices", "arguments": {}}}
        )
        self.assertIn("error", response)

    def test_ping(self):
        response = self.server.handle({"jsonrpc": "2.0", "id": 1, "method": "ping", "params": {}})
        self.assertEqual(response["result"], {})

    def test_notification_returns_none(self):
        response = self.server.handle(
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}
        )
        self.assertIsNone(response)


if __name__ == "__main__":
    unittest.main()
