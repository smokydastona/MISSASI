import unittest

from MISSASI.platform.hmi import (
    ControlInputNormalizer,
    HmiAction,
    HmiCommand,
    HmiState,
    PhysicalControl,
)


class HmiBoundaryTests(unittest.TestCase):
    def test_commands_are_typed_and_serializable(self):
        command = HmiCommand(HmiAction.VOLUME_UP, PhysicalControl.VOLUME_ENCODER, 2)
        self.assertEqual(
            command.describe(),
            {
                "action": "volume.up",
                "source": "volume_encoder",
                "value": 2,
            },
        )

    def test_hmi_state_bounds(self):
        self.assertEqual(HmiState("home", True, 80, False).brightness, 80)
        with self.assertRaises(ValueError):
            HmiState("home", True, 101, False)

    def test_control_debounce_is_per_control(self):
        now = [0.0]
        normalizer = ControlInputNormalizer(debounce_seconds=0.1, clock=lambda: now[0])
        self.assertTrue(normalizer.accept(PhysicalControl.VOLUME_BUTTON))
        self.assertFalse(normalizer.accept(PhysicalControl.VOLUME_BUTTON))
        self.assertTrue(normalizer.accept(PhysicalControl.MUTE_BUTTON))
        now[0] = 0.1
        self.assertTrue(normalizer.accept(PhysicalControl.VOLUME_BUTTON))


if __name__ == "__main__":
    unittest.main()
