import tempfile
import unittest
from pathlib import Path

from MISSASI.diagnostics.incidents import IncidentEvent, IncidentTimeline


class IncidentTimelineTests(unittest.TestCase):
    def test_correlates_power_audio_and_usb_events(self):
        timeline = IncidentTimeline(window_seconds=10)
        timeline.record(
            IncidentEvent(100.0, "boot-a", "power", "power.undervoltage", "11.2V")
        )
        timeline.record(
            IncidentEvent(
                101.0, "boot-a", "pipewire", "audio.buffer_underrun", "xruns=1"
            )
        )
        timeline.record(
            IncidentEvent(102.0, "boot-a", "kernel", "usb.disconnect", "card=2")
        )

        incidents = timeline.incidents()

        self.assertEqual(len(incidents), 1)
        self.assertEqual(
            incidents[0].probable_cause, "power instability affecting the audio device"
        )
        self.assertEqual(incidents[0].confidence, 0.85)
        self.assertFalse(incidents[0].reproduced)
        self.assertEqual(len(incidents[0].evidence), 3)

    def test_does_not_correlate_across_boots_or_outside_window(self):
        timeline = IncidentTimeline(window_seconds=2)
        timeline.record(
            IncidentEvent(100.0, "boot-a", "power", "power.undervoltage", "11.2V")
        )
        timeline.record(
            IncidentEvent(
                101.0, "boot-b", "pipewire", "audio.buffer_underrun", "xruns=1"
            )
        )
        timeline.record(
            IncidentEvent(104.0, "boot-a", "kernel", "usb.disconnect", "card=2")
        )

        self.assertEqual(timeline.incidents(), [])

    def test_persistence_is_bounded_and_reloads(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "incidents.json"
            timeline = IncidentTimeline(path=path, limit=2)
            for index in range(3):
                timeline.record(
                    IncidentEvent(
                        float(index), "boot", "test", "test.event", str(index)
                    )
                )

            restored = IncidentTimeline(path=path, limit=2)

            self.assertEqual([event.detail for event in restored.recent()], ["1", "2"])
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
