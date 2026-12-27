"""Forwards selected EventBus events to ntfy and/or a webhook.

Delivery is best-effort and never blocks the bus: events are drained from a bounded queue by
one worker thread, failures are logged and counted, and nothing is invented when a sink is
unreachable. Only transitions that need a human (failures, safe mode, shutdown, controller
loss) are forwarded.
"""

from __future__ import annotations

import http.client
import json
import logging
import threading
from collections.abc import Callable
from urllib.parse import urljoin, urlparse

from MISSASI.core.events import Event, EventBus, EventType
from MISSASI.security.urls import (
    resolve_public_address,
    validate_outbound_url,
)

logger = logging.getLogger(__name__)

NOTIFY_TYPES = frozenset(
    {
        EventType.SERVICE_FAILED,
        EventType.SAFE_MODE_ENTERED,
        EventType.SHUTDOWN_REQUESTED,
        EventType.CONTROLLER_DISCONNECTED,
    }
)
_PRIORITY = {
    EventType.SERVICE_FAILED: "high",
    EventType.SAFE_MODE_ENTERED: "high",
    EventType.SHUTDOWN_REQUESTED: "default",
    EventType.CONTROLLER_DISCONNECTED: "default",
}


_REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})
_DEFAULT_PORTS = {"http": 80, "https": 443}


def validate_url(url: str, *, allow_private: bool = False) -> str:
    """Validate a notification URL, rejecting non-public destinations."""
    return validate_outbound_url(url, allow_private=allow_private)


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPS connection that connects to a pre-validated IP."""

    def __init__(self, host: str, port: int, *, ip: str, **kwargs: object) -> None:
        super().__init__(host, port, **kwargs)  # type: ignore[arg-type]
        self._pinned_ip = ip

    def connect(self) -> None:  # type: ignore[override]
        self.sock = self._create_connection(  # type: ignore[attr-defined]
            (self._pinned_ip, self.port), self.timeout, self.source_address
        )
        self.sock = self._context.wrap_socket(
            self.sock, server_hostname=self.host
        )


def _post(
    url: str,
    body: bytes,
    headers: dict[str, str],
    timeout: float,
    *,
    allow_private: bool = False,
) -> None:
    """POST with DNS pinning and revalidated redirects.

    The address returned by the last successful resolution is the one connected
    to, so a DNS answer that changes after validation cannot redirect the
    request to an internal service.
    """
    current = url
    method = "POST"
    payload = body
    request_headers = dict(headers)
    for _ in range(4):
        current = validate_outbound_url(current, allow_private=allow_private)
        parsed = urlparse(current)
        host = parsed.hostname
        port = parsed.port or _DEFAULT_PORTS[parsed.scheme]
        ip = host if allow_private else resolve_public_address(host, port)
        if parsed.scheme == "https":
            conn: http.client.HTTPConnection = _PinnedHTTPSConnection(
                host, port, ip=ip, timeout=timeout
            )
        else:
            conn = http.client.HTTPConnection(ip, port, timeout=timeout)
        try:
            conn.request(
                method, parsed.path or "/", body=payload, headers=request_headers
            )
            response = conn.getresponse()
            response.read(1024)
            location = response.getheader("Location")
            if response.status in _REDIRECT_STATUSES and location:
                if response.status in (301, 302, 303):
                    method = "GET"
                    payload = b""
                    request_headers = {
                        key: value
                        for key, value in request_headers.items()
                        if key.lower() not in ("content-type", "content-length")
                    }
                current = urljoin(current, location)
                continue
            return
        finally:
            conn.close()
    raise OSError("notification URL redirected too often")


class Notifier:
    def __init__(
        self,
        events: EventBus,
        ntfy_url: str = "",
        webhook_url: str = "",
        timeout: float = 5.0,
        post: Callable[[str, bytes, dict[str, str], float], None] = _post,
        allow_private_urls: bool = False,
    ) -> None:
        self._events = events
        self._ntfy = (
            validate_url(ntfy_url, allow_private=allow_private_urls)
            if ntfy_url
            else ""
        )
        self._webhook = (
            validate_url(webhook_url, allow_private=allow_private_urls)
            if webhook_url
            else ""
        )
        self._timeout, self._post = timeout, post
        self._allow_private = allow_private_urls
        self._queue = None
        self._unsub: Callable[[], None] | None = None
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self.delivered = 0
        self.failed = 0

    @property
    def active(self) -> bool:
        return bool(self._ntfy or self._webhook)

    def start(self) -> None:
        if not self.active or self._thread:
            return
        self._queue, self._unsub = self._events.subscribe_queue(32, NOTIFY_TYPES)
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._run, name="MISSASI-notify", daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._unsub:
            self._unsub()
            self._unsub = None
        if self._thread:
            self._thread.join(timeout=self._timeout + 2)
            self._thread = None

    def _run(self) -> None:
        while not self._stop.is_set():
            for event in self._queue.drain():
                self.deliver(event)
            self._stop.wait(0.25)

    def deliver(self, event: Event) -> None:
        title = f"MISSASI: {event.type.value}"
        text = f"{event.source} reported {event.type.value}"
        if event.data:
            text += " " + json.dumps(event.data, default=str, sort_keys=True)
        if self._ntfy:
            self._send(
                self._ntfy,
                text.encode(),
                {
                    "Title": title,
                    "Priority": _PRIORITY.get(event.type, "default"),
                    "Tags": "warning",
                },
            )
        if self._webhook:
            self._send(
                self._webhook,
                json.dumps(event.describe()).encode(),
                {"Content-Type": "application/json"},
            )

    def _send(self, url: str, body: bytes, headers: dict[str, str]) -> None:
        try:
            if self._post is _post:
                self._post(
                    url,
                    body,
                    headers,
                    self._timeout,
                    allow_private=self._allow_private,
                )
            else:
                self._post(url, body, headers, self._timeout)
            self.delivered += 1
        except (OSError, ValueError, http.client.HTTPException) as exc:
            self.failed += 1
            logger.warning("Notification to %s failed: %s", urlparse(url).hostname, exc)
