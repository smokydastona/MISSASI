import asyncio
import unittest

from MISSASI.vehicle.link import LinkState, VehicleCoordinator, VehicleLinkService
from MISSASI.vehicle.messages import Heartbeat, PowerState, PowerStateReport
from MISSASI.vehicle.simulation import SimulatedVehicle


class SimulatedVehicleTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.vehicle = SimulatedVehicle()
        self.service = VehicleLinkService(
            VehicleCoordinator(heartbeat_timeout_seconds=1.0), lambda: self.vehicle
        )
        await self.service.start()
        self.addAsyncCleanup(self.service.stop)

    async def _yield_to_link(self) -> None:
        for _ in range(5):
            await asyncio.sleep(0)

    async def test_partial_frame_reaches_vehicle_snapshot(self) -> None:
        self.vehicle.emit_chunks(Heartbeat(123), (1, 4, 7))
        await self._yield_to_link()
        snapshot = self.service.snapshot()
        self.assertEqual(snapshot.link_state, LinkState.CONNECTED)
        self.assertEqual(snapshot.controller_uptime_ms, 123)

    async def test_power_state_is_observed_without_control_side_effects(self) -> None:
        self.vehicle.emit(PowerStateReport(PowerState.RUNNING, True))
        await self._yield_to_link()
        snapshot = self.service.snapshot()
        self.assertEqual(snapshot.power_state, PowerState.RUNNING)
        self.assertTrue(snapshot.ignition_on)
        self.assertFalse(snapshot.shutdown_acknowledged)
        self.assertEqual(self.vehicle.writes, [])

    async def test_disconnect_reports_loss_without_requesting_shutdown(self) -> None:
        self.vehicle.emit(Heartbeat(1))
        await self._yield_to_link()
        self.vehicle.close()
        await self._yield_to_link()
        snapshot = self.service.snapshot()
        self.assertEqual(snapshot.link_state, LinkState.CONNECTED)
        self.assertFalse(snapshot.shutdown_requested)
        self.assertEqual(self.vehicle.writes, [])


class SimulatedVehicleFailureTests(unittest.IsolatedAsyncioTestCase):
    async def test_opener_failure_is_not_hidden_by_service_start(self) -> None:
        def fail() -> SimulatedVehicle:
            raise OSError("controller unavailable")

        service = VehicleLinkService(VehicleCoordinator(), fail)
        with self.assertRaisesRegex(OSError, "controller unavailable"):
            await service.start()
        self.assertIsNone(service._task)
        self.assertIsNone(service._stream)

    async def test_repeated_start_is_rejected_and_stop_is_idempotent(self) -> None:
        vehicle = SimulatedVehicle()
        service = VehicleLinkService(VehicleCoordinator(), lambda: vehicle)
        await service.start()
        with self.assertRaisesRegex(RuntimeError, "already running"):
            await service.start()
        await service.stop()
        await service.stop()


if __name__ == "__main__":
    unittest.main()
