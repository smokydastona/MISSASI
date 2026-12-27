import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TargetAcceptanceTests(unittest.TestCase):
    def test_collect_target_acceptance_script_exists(self):
        path = ROOT / "deploy" / "collect-target-acceptance.sh"
        self.assertTrue(path.exists(), "deploy/collect-target-acceptance.sh must exist")
        script = path.read_text()
        self.assertIn("MISSASI_COMMIT", script)
        self.assertIn("MISSASI_UPGRADE_COMMIT", script)
        self.assertIn("MISSASI_ROLLBACK_COMMIT", script)
        self.assertIn("systemctl is-active MISSASI-status.service", script)
        self.assertIn("curl", script)
        self.assertIn("healthz", script)
        self.assertIn("evidence_type", script)
        self.assertIn("target_acceptance", script)

    def test_script_requires_root(self):
        script = (ROOT / "deploy" / "collect-target-acceptance.sh").read_text()
        self.assertIn("EUID", script)
        self.assertIn("sudo", script)

    def test_script_records_upgrade_and_rollback(self):
        script = (ROOT / "deploy" / "collect-target-acceptance.sh").read_text()
        self.assertIn("install-status.sh", script)
        self.assertIn("rollback-status.sh", script)
        self.assertIn("upgrade_result", script)
        self.assertIn("rollback_result", script)

    def test_script_writes_json_evidence(self):
        script = (ROOT / "deploy" / "collect-target-acceptance.sh").read_text()
        self.assertIn("json.dump", script)
        self.assertIn("generated_at", script)
        self.assertIn("hardware_validation", script)

    def test_script_does_not_claim_hardware_validated(self):
        script = (ROOT / "deploy" / "collect-target-acceptance.sh").read_text()
        self.assertIn('"pending"', script)
        # The JSON evidence must record hardware_validation as pending, not
        # RELEASE_ACCEPTED, even if the word appears in a comment.
        self.assertIn('"hardware_validation": "pending"', script)

    def test_install_and_rollback_scripts_are_included_in_bundle(self):
        bundle = (ROOT / ".github" / "workflows" / "bundle.yml").read_text()
        self.assertIn("install-status.sh", bundle)
        self.assertIn("rollback-status.sh", bundle)


if __name__ == "__main__":
    unittest.main()
