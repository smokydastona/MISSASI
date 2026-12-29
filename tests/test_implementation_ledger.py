import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "validation" / "implementation-ledger.toml"
ALLOWED_STATUSES = {
    "NOT_STARTED",
    "IN_PROGRESS",
    "IMPLEMENTED",
    "SOFTWARE_VALIDATED",
    "SIMULATION_VALIDATED",
    "HARDWARE_VALIDATION_PENDING",
    "HARDWARE_VALIDATED",
    "EXTERNAL_DEPENDENCY_BLOCKED",
    "RELEASE_ACCEPTED",
}


class ImplementationLedgerTests(unittest.TestCase):
    def test_ledger_has_required_metadata_and_phases(self):
        with LEDGER.open("rb") as handle:
            ledger = tomllib.load(handle)
        self.assertEqual(ledger["schema_version"], 1)
        self.assertEqual(ledger["product"], "MISSASI")
        self.assertTrue(ledger["starting_commit"])
        self.assertTrue(ledger["phase"])

    def test_phase_ids_are_unique_and_statuses_are_known(self):
        with LEDGER.open("rb") as handle:
            phases = tomllib.load(handle)["phase"]
        ids = [phase["id"] for phase in phases]
        self.assertEqual(len(ids), len(set(ids)))
        for phase in phases:
            self.assertIn(phase["status"], ALLOWED_STATUSES)
            self.assertTrue(phase["requirements"])
            self.assertTrue(phase["remaining_tasks"])

    def test_phase_zero_records_baseline(self):
        with LEDGER.open("rb") as handle:
            phases = tomllib.load(handle)["phase"]
        phase_zero = next(phase for phase in phases if phase["id"] == "phase-0")
        self.assertIn(
            "Verified clean main branch and matching origin/main SHA",
            phase_zero["completed_tasks"],
        )
        self.assertTrue(
            phase_zero["remote_push_verification"].startswith("verified: origin/main=")
        )


if __name__ == "__main__":
    unittest.main()
