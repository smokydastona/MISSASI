import unittest

from MISSASI.vehicle.diagnostics import (
    DiagnosticProtocol,
    LivePid,
    PassiveCanFrame,
    ReadOnlyDiagnosticSession,
    TroubleCode,
)
from MISSASI.vehicle.power import PowerDecision, PowerReading, PowerSupervisorPolicy


class VehicleDiagnosticsTests(unittest.TestCase):
    def test_session_is_read_only_and_collects_evidence(self):
        session = ReadOnlyDiagnosticSession(DiagnosticProtocol.OBD2_CAN)
        session.record_code(TroubleCode("P0301", "pending", "cylinder misfire"))
        session.record_pid(LivePid("rpm", 900, "rpm", 10))
        session.record_passive_frame(PassiveCanFrame(0x123, "0102", 10))

        report = session.describe()

        self.assertTrue(report["read_only"])
        self.assertEqual(report["protocol"], "obd2_can")
        self.assertEqual(report["trouble_codes"][0]["code"], "P0301")
        self.assertEqual(report["passive_can_frames"][0]["arbitration_id"], 0x123)

    def test_can_frame_and_pid_validation(self):
        with self.assertRaises(ValueError):
            PassiveCanFrame(0x20000000, "00", 1)
        with self.assertRaises(ValueError):
            PassiveCanFrame(1, "0g", 1)
        with self.assertRaises(ValueError):
            LivePid("rpm", 1, "rpm", -1)


class PowerSupervisorTests(unittest.TestCase):
    def test_emergency_and_shutdown_decisions(self):
        policy = PowerSupervisorPolicy()
        self.assertEqual(
            policy.decide(PowerReading(10.4, False)), PowerDecision.EMERGENCY_ISOLATION
        )
        self.assertEqual(
            policy.decide(PowerReading(11.4, False)), PowerDecision.REQUEST_SHUTDOWN
        )
        self.assertEqual(
            policy.decide(PowerReading(12.2, True, cranking=True)),
            PowerDecision.KEEP_RUNNING,
        )


if __name__ == "__main__":
    unittest.main()
