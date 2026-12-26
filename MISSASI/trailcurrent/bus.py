"""Transport-independent TrailCurrent publication boundary."""

from __future__ import annotations

import uuid
from typing import Protocol

from MISSASI.core.events import EventBus, EventType
from MISSASI.trailcurrent.events import TrailCurrentEvent
from MISSASI.trailcurrent.signals import Signal


class TrailCurrentUnavailable(RuntimeError):
    """Raised when a transport cannot safely accept a signal."""


class SignalTransport(Protocol):
    async def publish(self, event: TrailCurrentEvent) -> None: ...


class TrailCurrentBus:
    """Publishes local events and forwards them to an optional transport."""

    def __init__(self, events: EventBus | None = None) -> None:
        self._events = events
        self._transport: SignalTransport | None = None

    def attach(self, transport: SignalTransport) -> None:
        if self._transport is not None:
            raise RuntimeError("a TrailCurrent transport is already attached")
        self._transport = transport

    async def publish(self, signal: Signal) -> TrailCurrentEvent:
        event = TrailCurrentEvent(signal, uuid.uuid4().hex)
        if self._events is not None:
            self._events.publish(
                EventType.TRAILCURRENT_SIGNAL,
                signal.source,
                payload=event.describe(),
            )
        if self._transport is not None:
            await self._transport.publish(event)
        return event
