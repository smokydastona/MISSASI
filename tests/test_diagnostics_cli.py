import io
import json
import logging
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from MISSASI.diagnostics.structured import JsonFormatter, configure_logging, redact
from MISSASI.tools.diagnostics import main


class StructuredDiagnosticsTests(unittest.TestCase):
    def test_redacts_credentials_recursively(self):
        value = redact({"token": "abc", "nested": ["password=secret"]})
        self.assertEqual(value["token"], "abc")
        self.assertEqual(value["nested"][0], "password=[REDACTED]")

    def test_formatter_contains_measurement_context(self):
        record = logging.LogRecord(
            "MISSASI.test", logging.INFO, __file__, 1, "ready", (), None
        )
        payload = json.loads(JsonFormatter().format(record))
        self.assertEqual(payload["severity"], "INFO")
        self.assertEqual(payload["message"], "ready")
        self.assertIn("monotonic_ns", payload)
        self.assertIn("wall_time", payload)

    def test_configure_logging_is_idempotent(self):
        root = configure_logging()
        before = len(root.handlers)
        configure_logging()
        self.assertEqual(len(root.handlers), before)


class DiagnosticCliTests(unittest.TestCase):
    def test_health_is_structured_json(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main(["health"])
        self.assertEqual(result, 0)
        payload = json.loads(output.getvalue())
        self.assertIn("collection_status", payload)
        self.assertIn("collection_errors", payload)

    def test_unavailable_hardware_reports_non_success(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main(["camera"])
        self.assertEqual(result, 3)
        self.assertEqual(json.loads(output.getvalue())["state"], "unavailable")

    def test_export_writes_measured_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with redirect_stdout(output):
                result = main(["diagnostics", "export", "--output", directory])
            self.assertEqual(result, 0)
            self.assertTrue((Path(directory) / "manifest.json").is_file())
            self.assertTrue((Path(directory) / "system-info.json").is_file())


if __name__ == "__main__":
    unittest.main()
