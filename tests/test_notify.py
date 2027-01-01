import json
import threading
import time
import unittest
from unittest import mock
from http.server import BaseHTTPRequestHandler, HTTPServer

from MISSASI.core.errors import ConfigurationError
from MISSASI.core.events import Event, EventBus, EventType
from MISSASI.notify.notifier import Notifier, validate_url


class Sink(BaseHTTPRequestHandler):
    received: list = []

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        Sink.received.append((self.path, dict(self.headers), self.rfile.read(length)))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


class NotifierTests(unittest.TestCase):
    def setUp(self):
        Sink.received = []
        self.server = HTTPServer(("127.0.0.1", 0), Sink)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def wait(self, count):
        deadline = time.monotonic() + 5
        while len(Sink.received) < count and time.monotonic() < deadline:
            time.sleep(0.05)

    def test_failure_reaches_ntfy_and_webhook_over_real_http(self):
        bus = EventBus()
        notifier = Notifier(
            bus,
            self.base + "/topic",
            self.base + "/hook",
            allow_private_urls=True,
        )
        notifier.start()
        try:
            bus.publish(EventType.SERVICE_FAILED, "camera", reason="boom")
            bus.publish(EventType.SERVICE_STARTED, "camera")  # not forwarded
            self.wait(2)
        finally:
            notifier.stop()
            bus.close()
        paths = {entry[0]: entry for entry in Sink.received}
        self.assertEqual(set(paths), {"/topic", "/hook"})
        self.assertEqual(paths["/topic"][1]["Priority"], "high")
        self.assertIn(b"boom", paths["/topic"][2])
        self.assertEqual(json.loads(paths["/hook"][2])["type"], "system.service_failed")
        self.assertEqual(notifier.delivered, 2)

    def test_unreachable_sink_is_counted_not_raised(self):
        bus = EventBus()
        notifier = Notifier(
            bus, "http://127.0.0.1:9/t", timeout=0.5, allow_private_urls=True
        )
        notifier.deliver(Event(1, "x", 0.0, EventType.SAFE_MODE_ENTERED, "main"))
        self.assertEqual((notifier.delivered, notifier.failed), (0, 1))

    def test_inactive_without_urls(self):
        self.assertFalse(Notifier(EventBus()).active)

    def test_url_validation(self):
        for bad in ("ftp://x/y", "http://", "http://u:p@host/t", "nonsense"):
            with self.assertRaises(ValueError):
                validate_url(bad)
        resolved = [
            (2, 1, 6, "", ("203.0.113.10", 443)),
        ]
        with mock.patch("MISSASI.security.urls.socket.getaddrinfo", return_value=resolved):
            resolved = [
                (2, 1, 6, "", ("203.0.113.10", 443)),
            ]
            with mock.patch(
                "MISSASI.security.urls.ipaddress.ip_address",
                return_value=mock.Mock(is_global=True),
            ):
                self.assertEqual(
                    validate_url("https://ntfy.sh/MISSASI"),
                    "https://ntfy.sh/MISSASI",
                )

    def test_private_destinations_are_rejected(self):
        for bad in (
            self.base + "/topic",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/hook",
            "http://192.168.1.20/hook",
            "http://[::1]/hook",
            "http://0.0.0.0/hook",
        ):
            with self.assertRaises(ValueError):
                validate_url(bad)

    def test_private_destinations_need_explicit_opt_in(self):
        self.assertEqual(
            validate_url(self.base + "/topic", allow_private=True),
            self.base + "/topic",
        )

    def test_config_rejects_private_notification_url(self):
        from MISSASI.core.config import MISSASIConfig

        with self.assertRaises(ConfigurationError):
            MISSASIConfig(notify_ntfy_url=self.base + "/topic")

    def test_config_rejects_bad_url(self):
        from MISSASI.core.config import MISSASIConfig

        with self.assertRaises(ConfigurationError):
            MISSASIConfig(notify_ntfy_url="file:///etc/passwd")


if __name__ == "__main__":
    unittest.main()
