import unittest

from MISSASI.intelligence.intents import (
    AutomotiveIntent,
    AutomotiveIntentGateway,
    IntentRequest,
)


class AutomotiveIntentTests(unittest.TestCase):
    def setUp(self):
        self.gateway = AutomotiveIntentGateway()

    def test_valid_intent_is_only_validated_not_executed(self):
        result = self.gateway.validate(
            IntentRequest("r1", AutomotiveIntent.SET_VOLUME, {"volume": 50}, "ai-local")
        )
        self.assertTrue(result.accepted)
        self.assertIn("approval", result.reason)
        self.assertEqual(result.effects, ())

    def test_missing_or_invalid_arguments_are_rejected(self):
        missing = self.gateway.validate(
            IntentRequest("r2", AutomotiveIntent.SET_DESTINATION, {}, "ai-local")
        )
        invalid = self.gateway.validate(
            IntentRequest(
                "r3", AutomotiveIntent.SET_VOLUME, {"volume": 101}, "ai-local"
            )
        )
        self.assertFalse(missing.accepted)
        self.assertFalse(invalid.accepted)

    def test_arbitrary_transport_and_vehicle_writes_are_rejected(self):
        result = self.gateway.validate(
            IntentRequest(
                "r4",
                AutomotiveIntent.SHOW_DIAGNOSTICS,
                {"vehicle_write": "unlock", "transport": "can0"},
                "ai-local",
            )
        )
        self.assertFalse(result.accepted)
        self.assertIn("forbidden", result.reason)


if __name__ == "__main__":
    unittest.main()
