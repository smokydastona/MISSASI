import unittest

from MISSASI.platform.contracts import (
    AudioState,
    CameraState,
    NavigationFix,
    NavigationState,
    PowerSnapshot,
    PowerState,
    ServiceSnapshot,
    ServiceStatus,
)


class PlatformContractTests(unittest.TestCase):
    def snapshot(self, **changes) -> ServiceSnapshot:
        values = {
            "name": "test-service",
            "status": ServiceStatus.READY,
            "observed_at": 1.0,
        }
        values.update(changes)
        return ServiceSnapshot(**values)

    def test_snapshot_requires_failure_detail(self) -> None:
        with self.assertRaises(ValueError):
            self.snapshot(status=ServiceStatus.FAILED)

    def test_stale_state_cannot_be_ready(self) -> None:
        with self.assertRaises(ValueError):
            self.snapshot(stale=True)

    def test_audio_volume_bounds_are_explicit(self) -> None:
        with self.assertRaises(ValueError):
            AudioState(self.snapshot(), media_volume=101)

    def test_navigation_fix_requires_coordinates(self) -> None:
        with self.assertRaises(ValueError):
            NavigationState(self.snapshot(), fix=NavigationFix.VALID)

    def test_camera_live_state_rejects_missing_frame_metadata(self) -> None:
        with self.assertRaises(ValueError):
            CameraState(self.snapshot(), live=True, source="rear")

    def test_power_acknowledgement_requires_request(self) -> None:
        with self.assertRaises(ValueError):
            PowerSnapshot(
                self.snapshot(),
                PowerState.SHUTDOWN_PENDING,
                shutdown_acknowledged=True,
            )


if __name__ == "__main__":
    unittest.main()
