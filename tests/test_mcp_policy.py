import tempfile
import unittest
from pathlib import Path

from MISSASI.mcp.policy import redact, safe_path


class McpPolicyTests(unittest.TestCase):
    def test_redact_removes_secret_keys(self):
        data = {
            "access_token": "secret",
            "name": "device",
            "nested": {"refresh_token": "x", "value": 1},
        }
        result = redact(data)
        self.assertEqual(result["access_token"], "[redacted]")
        self.assertEqual(result["name"], "device")
        self.assertEqual(result["nested"]["refresh_token"], "[redacted]")
        self.assertEqual(result["nested"]["value"], 1)

    def test_safe_path_rejects_outside_root(self):
        with tempfile.TemporaryDirectory() as d:
            outside = str(Path(d).resolve() / "evil.txt")
            with self.assertRaises(ValueError):
                safe_path(outside)

    def test_redact_list(self):
        data = [{"secret": "x"}, {"name": "y"}]
        result = redact(data)
        self.assertEqual(result[0]["secret"], "[redacted]")
        self.assertEqual(result[1]["name"], "y")


if __name__ == "__main__":
    unittest.main()
