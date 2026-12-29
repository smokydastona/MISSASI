import json
import tempfile
import unittest
from pathlib import Path

from MISSASI.diagnostics.recorder import DiagnosticFlightRecorder, validate_bundle


class FlightRecorderTests(unittest.TestCase):
    def test_records_bounded_events_and_reloads(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "state"
            recorder = DiagnosticFlightRecorder(state, pre_failure_events=2)
            recorder.record({"kind": "one"})
            recorder.record({"kind": "two"})
            recorder.record({"kind": "three"})
            self.assertEqual(
                [item["kind"] for item in recorder.recent()], ["two", "three"]
            )
            restored = DiagnosticFlightRecorder(state, pre_failure_events=2)
            self.assertEqual(
                [item["kind"] for item in restored.recent()], ["two", "three"]
            )

    def test_trigger_captures_pre_and_post_events(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = DiagnosticFlightRecorder(
                Path(directory), pre_failure_events=3, post_failure_events=2
            )
            recorder.record({"kind": "before"})
            capture_id = recorder.trigger("service_failed", component="gateway")
            recorder.record({"kind": "after-one"})
            recorder.record({"kind": "after-two"})
            capture = recorder.capture()
            self.assertEqual(capture["capture_id"], capture_id)
            self.assertTrue(capture["completed"])
            self.assertEqual(capture["pre_events"][0]["kind"], "before")
            self.assertEqual(len(capture["post_events"]), 2)

    def test_unwritable_storage_is_reported_without_losing_memory_events(self):
        recorder = DiagnosticFlightRecorder(Path("/proc/missasi-flight-recorder"))
        recorder.record({"kind": "not_persisted"})
        self.assertFalse(recorder.status()["persistent"])
        self.assertEqual(recorder.recent()[0]["kind"], "not_persisted")

    def test_export_contains_manifest_checksums_and_safe_unavailable_states(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = DiagnosticFlightRecorder(Path(directory) / "state")
            recorder.record({"kind": "power_transition", "state": "active"})
            output = recorder.export_bundle(
                Path(directory) / "bundle", system_info={"measured": True}
            )
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["format"], "missasi-diagnostic-bundle")
            self.assertTrue((output / "SHA256SUMS").is_file())
            self.assertTrue((output / "event-timeline.jsonl").read_text().strip())
            camera = json.loads((output / "camera-health.json").read_text())
            self.assertFalse(camera["available"])
            validation = validate_bundle(output)
            self.assertTrue(validation["valid"])
            self.assertGreater(validation["files_checked"], 3)

    def test_validation_rejects_modified_file(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = DiagnosticFlightRecorder(Path(directory) / "state")
            output = recorder.export_bundle(Path(directory) / "bundle")
            (output / "manifest.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                validate_bundle(output)


if __name__ == "__main__":
    unittest.main()
