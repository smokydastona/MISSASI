import unittest

from MISSASI.navigation.service import NavigationService, RoutePreference, RouteRequest
from MISSASI.platform.contracts import NavigationFix, ServiceStatus


class NavigationServiceTests(unittest.TestCase):
    def test_fix_and_route_are_offline_state(self):
        now = [100.0]
        service = NavigationService(clock=lambda: now[0], stale_after=5)
        service.update_fix(35.0, 139.0)
        service.request_route(RouteRequest("home", RoutePreference(avoid_tolls=True)))

        state = service.snapshot()

        self.assertEqual(state.fix, NavigationFix.VALID)
        self.assertTrue(state.route_active)
        self.assertEqual(service.route.preference.avoid_tolls, True)
        self.assertEqual(state.snapshot.status, ServiceStatus.DEGRADED)

    def test_gnss_fix_becomes_stale(self):
        now = [100.0]
        service = NavigationService(clock=lambda: now[0], stale_after=5)
        service.update_fix(35.0, 139.0)
        now[0] = 106.0

        state = service.snapshot()

        self.assertEqual(state.fix, NavigationFix.STALE)
        self.assertTrue(state.snapshot.stale)
        self.assertFalse(state.snapshot.status is ServiceStatus.READY)

    def test_destination_is_required(self):
        with self.assertRaises(ValueError):
            RouteRequest(" ")


if __name__ == "__main__":
    unittest.main()
