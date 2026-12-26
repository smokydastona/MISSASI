"""MQTT adapter boundary without coupling MISSASI to an MQTT client library."""

from __future__ import annotations

from typing import Protocol

from MISSASI.trailcurrent.bus import TrailCurrentUnavailable
from MISSASI.trailcurrent.events import TrailCurrentEvent


class MqttClient(Protocol):
    async def publish(self, topic: str, payload: bytes, qos: int) -> None: ...


class MqttTrailCurrentAdapter:
    """Safe outbound MQTT publisher; it never becomes a camera dependency."""

    def __init__(self, client: MqttClient, topic_prefix: str) -> None:
        prefix = topic_prefix.strip("/")
        if not prefix:
            raise ValueError("topic_prefix is required")
        self._client = client
        self._topic_prefix = prefix
        self._connected = False

    def mark_connected(self) -> None:
        self._connected = True

    def mark_disconnected(self) -> None:
        self._connected = False

    async def publish(self, event: TrailCurrentEvent) -> None:
        if not self._connected:
            raise TrailCurrentUnavailable("MQTT transport is not connected")
        topic = f"{self._topic_prefix}/{event.signal.name.value}"
        await self._client.publish(topic, event.encode(), qos=1)
