import asyncio
import unittest

from MISSASI.audio.service import AudioFocusService, AudioUnavailable
from MISSASI.platform.contracts import AudioRoute, ServiceStatus


class AudioFocusServiceTests(unittest.TestCase):
    def test_requires_start_and_prioritizes_alerts(self):
        service = AudioFocusService(clock=lambda: 1.0)
        with self.assertRaises(AudioUnavailable):
            service.acquire(AudioRoute.MEDIA, "media")

        asyncio.run(service.start())
        service.acquire(AudioRoute.MEDIA, "media")
        service.acquire(AudioRoute.NAVIGATION, "nav")
        service.acquire(AudioRoute.ALERT, "alert")

        state = service.snapshot()

        self.assertEqual(state.snapshot.status, ServiceStatus.DEGRADED)
        self.assertEqual(state.active_route, AudioRoute.ALERT)
        self.assertTrue(state.ducked)

    def test_release_restores_lower_priority_source(self):
        service = AudioFocusService()
        asyncio.run(service.start())
        service.acquire(AudioRoute.MEDIA, "media")
        service.acquire(AudioRoute.PHONE, "call")
        service.release("call")

        self.assertEqual(service.snapshot().active_route, AudioRoute.MEDIA)
        self.assertFalse(service.snapshot().ducked)

    def test_volume_is_bounded_and_stop_clears_focus(self):
        service = AudioFocusService()
        asyncio.run(service.start())
        service.set_volume(AudioRoute.MEDIA, 91)
        self.assertEqual(service.snapshot().media_volume, 91)
        with self.assertRaises(ValueError):
            service.set_volume(AudioRoute.MEDIA, 101)
        asyncio.run(service.stop())
        self.assertIsNone(service.snapshot().active_route)
        self.assertEqual(service.snapshot().snapshot.status, ServiceStatus.UNAVAILABLE)


if __name__ == "__main__":
    unittest.main()
