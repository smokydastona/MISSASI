import unittest

from MISSASI.camera.parking import IndependentParkingCamera, ParkingCameraStatus


class ParkingCameraTests(unittest.TestCase):
    def test_reverse_path_is_independent_and_live(self):
        now = [10.0]
        camera = IndependentParkingCamera(clock=lambda: now[0], stale_after=0.2)
        camera.set_reverse(True)
        camera.report_signal("composite0", True)
        camera.report_frame()

        state = camera.snapshot()

        self.assertEqual(state.status, ParkingCameraStatus.LIVE)
        self.assertTrue(state.reverse_active)
        self.assertEqual(state.source, "composite0")

    def test_signal_loss_is_not_reported_as_stale_live_video(self):
        camera = IndependentParkingCamera()
        camera.set_reverse(True)

        state = camera.snapshot()

        self.assertEqual(state.status, ParkingCameraStatus.SIGNAL_LOST)
        self.assertNotEqual(state.status, ParkingCameraStatus.LIVE)

    def test_frozen_frame_becomes_stale(self):
        now = [10.0]
        camera = IndependentParkingCamera(clock=lambda: now[0], stale_after=0.2)
        camera.set_reverse(True)
        camera.report_signal("composite0", True)
        camera.report_frame()
        now[0] = 10.3

        self.assertEqual(camera.snapshot().status, ParkingCameraStatus.STALE)


if __name__ == "__main__":
    unittest.main()
