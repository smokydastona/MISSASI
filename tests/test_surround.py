import unittest

from MISSASI.camera.surround import (
    CameraCalibration,
    SurroundViewValidator,
    SynchronizedFrame,
)


class SurroundViewTests(unittest.TestCase):
    def _validator(self):
        validator = SurroundViewValidator(max_skew_seconds=0.02)
        for camera_id in ("front", "rear", "left", "right"):
            validator.add_calibration(
                CameraCalibration(camera_id, (1.0,) * 9, (0.0,) * 5)
            )
        return validator

    def test_requires_four_calibrated_synchronized_frames(self):
        validator = self._validator()
        frames = tuple(
            SynchronizedFrame(camera_id, 10.0 + index * 0.001, 1)
            for index, camera_id in enumerate(("front", "rear", "left", "right"))
        )
        self.assertEqual(
            validator.validate(frames),
            (True, "four calibrated frames are synchronized"),
        )

    def test_rejects_skewed_frames(self):
        validator = self._validator()
        frames = (
            SynchronizedFrame("front", 10.0, 1),
            SynchronizedFrame("rear", 10.1, 1),
            SynchronizedFrame("left", 10.0, 1),
            SynchronizedFrame("right", 10.0, 1),
        )
        self.assertFalse(validator.validate(frames)[0])


if __name__ == "__main__":
    unittest.main()
