import unittest

from MISSASI.tools.register import load


class MissasiCapabilityRegisterTests(unittest.TestCase):
    def test_platform_capabilities_are_declared(self) -> None:
        entries = {entry["id"]: entry for entry in load()}
        expected = {
            "audio_routing",
            "terrestrial_radio",
            "offline_navigation",
            "phone_projection",
            "parking_camera",
            "surround_view",
            "vehicle_observation",
            "physical_controls",
            "power_supervision",
            "update_rollback",
            "ai_intent_gateway",
        }
        self.assertTrue(expected <= entries.keys())

    def test_hardware_capabilities_start_without_claimed_evidence(self) -> None:
        entries = {entry["id"]: entry for entry in load()}
        for name in (
            "terrestrial_radio",
            "offline_navigation",
            "phone_projection",
            "parking_camera",
            "surround_view",
            "vehicle_observation",
            "physical_controls",
            "power_supervision",
        ):
            with self.subTest(name=name):
                self.assertTrue(entries[name]["hardware"])
                self.assertEqual(entries[name]["evidence"], "E0")
                self.assertNotEqual(entries[name]["implementation"], "complete")


if __name__ == "__main__":
    unittest.main()
