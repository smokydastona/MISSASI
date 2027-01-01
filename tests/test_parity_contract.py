import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "validation" / "parity-contract.json"


class ParityContractTests(unittest.TestCase):
    def test_contract_loads_and_has_required_sections(self):
        data = json.loads(CONTRACT.read_text())
        self.assertEqual(data["schema_version"], 1)
        self.assertTrue(data["native_apps"])
        self.assertTrue(data["settings_sections"])
        self.assertTrue(data["companion_tabs"])

    def test_implemented_apps_point_to_existing_files(self):
        data = json.loads(CONTRACT.read_text())
        for app in data["native_apps"]:
            if app["status"] in ("IMPLEMENTED", "PARTIAL"):
                self.assertTrue(app["simulator_component"])
                self.assertTrue((ROOT / app["simulator_component"]).exists(), app["simulator_component"])

    def test_every_app_has_status(self):
        data = json.loads(CONTRACT.read_text())
        for app in data["native_apps"]:
            self.assertIn(app["status"], {"IMPLEMENTED", "PARTIAL", "NOT_STARTED", "EXTERNAL_DEPENDENCY_BLOCKED"})


if __name__ == "__main__":
    unittest.main()
