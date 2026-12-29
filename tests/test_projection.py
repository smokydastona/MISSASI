import unittest

from MISSASI.platform.contracts import ServiceSnapshot, ServiceStatus
from MISSASI.platform.projection import (
    PhoneCallState,
    ProjectionProtocol,
    ProjectionState,
    ProjectionTransport,
    TelephonyState,
    disconnected_projection,
)


class ProjectionContractTests(unittest.TestCase):
    def test_connected_projection_requires_protocol_and_transport(self):
        state = ProjectionState(
            ServiceSnapshot("phone_projection", ServiceStatus.READY, 1),
            ProjectionProtocol.ANDROID_AUTO,
            ProjectionTransport.USB,
            "phone-a",
            True,
        )
        self.assertTrue(state.connected)
        with self.assertRaises(ValueError):
            ProjectionState(
                ServiceSnapshot("phone_projection", ServiceStatus.READY, 1),
                connected=True,
            )

    def test_disconnected_projection_is_explicitly_unavailable(self):
        state = disconnected_projection()
        self.assertFalse(state.connected)
        self.assertEqual(state.snapshot.status, ServiceStatus.UNAVAILABLE)

    def test_idle_telephony_does_not_leak_number(self):
        state = TelephonyState(
            ServiceSnapshot("telephony", ServiceStatus.READY, 1), microphone_ready=True
        )
        self.assertEqual(state.call, PhoneCallState.IDLE)
        with self.assertRaises(ValueError):
            TelephonyState(
                ServiceSnapshot("telephony", ServiceStatus.READY, 1),
                number_redacted="***1234",
            )


if __name__ == "__main__":
    unittest.main()
