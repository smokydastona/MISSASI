import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OsImageTests(unittest.TestCase):
    def test_image_pipeline_is_pinned_and_safe_by_default(self):
        script = (ROOT / "os-image" / "build.sh").read_text()
        self.assertIn("PI_GEN_COMMIT=", script)
        self.assertIn("STAGE_LIST='stage0 stage1 stage2 ${here}/stage-kenpi'", script)
        stage = (ROOT / "os-image" / "stage-kenpi" / "00-install-kenpi" / "01-run.sh").read_text()
        self.assertIn('"camera_enabled": false', stage)
        self.assertIn('"vehicle_uart_enabled": false', stage)

    def test_release_manifest_is_deterministic_and_marks_hardware_pending(self):
        stage = (ROOT / "os-image" / "stage-kenpi" / "00-install-kenpi" / "01-run.sh").read_text()
        self.assertIn('"product": "MISSASI"', stage)
        self.assertIn('"hardware_validation": "pending"', stage)

    def test_service_allows_only_state_directory_writes(self):
        unit = (ROOT / "deploy" / "kenpi-status.service").read_text()
        self.assertIn("ReadWritePaths=-/var/lib/kenpi", unit)
        self.assertNotIn("ReadWritePaths=-/\n", unit)


if __name__ == "__main__":
    unittest.main()
