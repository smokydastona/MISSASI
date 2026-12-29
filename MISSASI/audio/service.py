"""Deterministic audio focus policy independent of a PipeWire installation."""

from __future__ import annotations

import time
from dataclasses import dataclass
from enum import IntEnum
from typing import Callable

from MISSASI.platform.contracts import (
    AudioRoute,
    AudioState,
    ServiceSnapshot,
    ServiceStatus,
)


class AudioUnavailable(RuntimeError):
    """Raised when an audio operation cannot be performed safely."""


class FocusPriority(IntEnum):
    MEDIA = 10
    AI = 20
    NAVIGATION = 30
    PHONE = 40
    ALERT = 50


@dataclass(frozen=True, slots=True)
class FocusLease:
    route: AudioRoute
    priority: FocusPriority
    token: str


class AudioFocusService:
    """Own source selection, ducking and volume state for all audio clients.

    This class owns policy only. A future PipeWire/WirePlumber adapter consumes
    the resulting state and reports device-specific failures separately.
    """

    def __init__(self, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock
        self._started = False
        self._leases: dict[str, FocusLease] = {}
        self._volumes = {
            AudioRoute.MEDIA: 50,
            AudioRoute.NAVIGATION: 60,
            AudioRoute.PHONE: 70,
            AudioRoute.AI: 60,
            AudioRoute.ALERT: 80,
        }
        self._snapshot = self._make_snapshot(ServiceStatus.UNAVAILABLE, "not started")

    async def start(self) -> None:
        self._started = True
        self._snapshot = self._make_snapshot(
            ServiceStatus.DEGRADED, "policy ready; audio backend not attached"
        )

    async def stop(self) -> None:
        self._leases.clear()
        self._started = False
        self._snapshot = self._make_snapshot(ServiceStatus.UNAVAILABLE, "stopped")

    def acquire(self, route: AudioRoute, token: str) -> FocusLease:
        if not self._started:
            raise AudioUnavailable("audio service is not started")
        if not token.strip():
            raise ValueError("audio focus token must be non-empty")
        priority = FocusPriority[route.name]
        lease = FocusLease(route, priority, token)
        self._leases[token] = lease
        return lease

    def release(self, token: str) -> None:
        self._leases.pop(token, None)

    def set_volume(self, route: AudioRoute, volume: int) -> None:
        if not 0 <= volume <= 100:
            raise ValueError("audio volume must be between 0 and 100")
        self._volumes[route] = volume

    def snapshot(self) -> AudioState:
        active = max(
            self._leases.values(), key=lambda lease: lease.priority, default=None
        )
        ducked = active is not None and active.route in {
            AudioRoute.NAVIGATION,
            AudioRoute.PHONE,
            AudioRoute.ALERT,
        }
        return AudioState(
            snapshot=self._snapshot,
            active_route=active.route if active else None,
            media_volume=self._volumes[AudioRoute.MEDIA],
            navigation_volume=self._volumes[AudioRoute.NAVIGATION],
            phone_volume=self._volumes[AudioRoute.PHONE],
            ai_volume=self._volumes[AudioRoute.AI],
            ducked=ducked,
        )

    def _make_snapshot(self, status: ServiceStatus, detail: str) -> ServiceSnapshot:
        return ServiceSnapshot(
            name="audio",
            status=status,
            observed_at=self._clock(),
            detail=detail,
            metadata={"backend": "unattached", "focus_leases": len(self._leases)},
        )
