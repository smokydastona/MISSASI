import asyncio
import unittest

from MISSASI.core.events import EventBus
from MISSASI.gateway.server import GatewayServer


class GatewayBoundPortTests(unittest.IsolatedAsyncioTestCase):
    async def test_bound_ports_cleared_on_stop(self) -> None:
        events = EventBus()
        server = GatewayServer(
            None,
            events=events,
            snapshot_provider=lambda _: {},
            hosts=("127.0.0.1",),
            port=0,
            ssl_context=None,
        )
        try:
            await server.start()
            self.assertGreater(len(server.bound_ports), 0)
            self.assertTrue(server.bound_ports[0] > 0)
        finally:
            await server.stop()
        self.assertEqual(server.bound_ports, [])
        self.assertEqual(server._servers, [])

    async def test_stop_before_start_is_safe(self) -> None:
        events = EventBus()
        server = GatewayServer(
            None,
            events=events,
            snapshot_provider=lambda _: {},
            hosts=("127.0.0.1",),
            port=0,
            ssl_context=None,
        )
        await server.stop()
        self.assertEqual(server.bound_ports, [])


if __name__ == "__main__":
    unittest.main()
