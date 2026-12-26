import unittest
from unittest.mock import AsyncMock

from MISSASI.core.events import EventBus, EventType
from MISSASI.trailcurrent.bus import TrailCurrentBus, TrailCurrentUnavailable
from MISSASI.trailcurrent.can import CanFrame, CanTrailCurrentAdapter
from MISSASI.trailcurrent.events import TrailCurrentEvent
from MISSASI.trailcurrent.mqtt import MqttTrailCurrentAdapter
from MISSASI.trailcurrent.signals import Signal, SignalName


def _signal() -> Signal:
    return Signal(SignalName.CAMERA_RECORDING, {"recording": True}, "camera")


class TrailCurrentTests(unittest.IsolatedAsyncioTestCase):
    async def test_bus_publishes_local_event_and_transport_event(self) -> None:
        events = EventBus()
        transport = AsyncMock()
        bus = TrailCurrentBus(events)
        bus.attach(transport)
        result = await bus.publish(_signal())
        transport.publish.assert_awaited_once_with(result)
        replay = events.events_after()
        self.assertEqual(
            replay["events"][0]["type"], EventType.TRAILCURRENT_SIGNAL.value
        )
        self.assertEqual(result.describe()["name"], "camera.recording.status")

    async def test_mqtt_requires_connection_and_uses_qos_one(self) -> None:
        client = AsyncMock()
        adapter = MqttTrailCurrentAdapter(client, "trailcurrent/vehicle-1")
        with self.assertRaises(TrailCurrentUnavailable):
            await adapter.publish(TrailCurrentEvent(_signal(), "event-1"))
        adapter.mark_connected()
        await adapter.publish(TrailCurrentEvent(_signal(), "event-2"))
        client.publish.assert_awaited_once()
        self.assertEqual(
            client.publish.await_args.args[0],
            "trailcurrent/vehicle-1/camera.recording.status",
        )
        self.assertEqual(client.publish.await_args.kwargs["qos"], 1)

    async def test_can_adapter_stays_blocked_until_mapping_exists(self) -> None:
        adapter = CanTrailCurrentAdapter(AsyncMock())
        event = TrailCurrentEvent(_signal(), "event-3")
        with self.assertRaises(TrailCurrentUnavailable):
            await adapter.publish(event)
        adapter.enable()
        with self.assertRaises(TrailCurrentUnavailable):
            await adapter.publish(event)

    def test_signal_and_event_encoding_are_versioned(self) -> None:
        event = TrailCurrentEvent(_signal(), "event-4")
        decoded = TrailCurrentEvent.decode(event.encode())
        self.assertEqual(decoded["schema_version"], 1)
        self.assertEqual(decoded["event_id"], "event-4")

    def test_can_frame_validates_classic_id_and_payload(self) -> None:
        self.assertEqual(CanFrame(0x123, b"\x01").data, b"\x01")
        with self.assertRaises(ValueError):
            CanFrame(0x800, b"")
        with self.assertRaises(ValueError):
            CanFrame(1, b"123456789")
