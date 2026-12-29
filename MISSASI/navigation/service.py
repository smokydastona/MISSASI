"""Offline navigation policy independent of a specific map or routing engine."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable

from MISSASI.platform.contracts import (
    NavigationFix,
    NavigationState,
    ServiceSnapshot,
    ServiceStatus,
)


@dataclass(frozen=True, slots=True)
class RoutePreference:
    avoid_tolls: bool = False
    avoid_highways: bool = False
    avoid_ferries: bool = False


@dataclass(frozen=True, slots=True)
class RouteRequest:
    destination: str
    preference: RoutePreference = RoutePreference()

    def __post_init__(self) -> None:
        if not self.destination.strip():
            raise ValueError("destination must be non-empty")


class NavigationService:
    """Track GNSS freshness and route intent without requiring network access."""

    def __init__(
        self, clock: Callable[[], float] = time.time, stale_after: float = 5.0
    ) -> None:
        if stale_after <= 0:
            raise ValueError("stale_after must be positive")
        self._clock = clock
        self._stale_after = stale_after
        self._last_fix_at: float | None = None
        self._state = NavigationState(
            ServiceSnapshot(
                "navigation", ServiceStatus.UNAVAILABLE, clock(), "no GNSS fix"
            ),
        )
        self._route: RouteRequest | None = None

    def update_fix(
        self, latitude: float, longitude: float, observed_at: float | None = None
    ) -> NavigationState:
        timestamp = self._clock() if observed_at is None else observed_at
        if timestamp < 0:
            raise ValueError("fix timestamp cannot be negative")
        self._last_fix_at = timestamp
        self._state = NavigationState(
            ServiceSnapshot(
                "navigation", ServiceStatus.DEGRADED, timestamp, "GNSS fix received"
            ),
            NavigationFix.VALID,
            latitude,
            longitude,
            self._route is not None,
        )
        return self._state

    def request_route(self, request: RouteRequest) -> None:
        self._route = request
        if self._state.fix is NavigationFix.VALID:
            self._state = NavigationState(
                self._state.snapshot,
                self._state.fix,
                self._state.latitude,
                self._state.longitude,
                True,
            )

    def snapshot(self) -> NavigationState:
        if (
            self._last_fix_at is not None
            and self._clock() - self._last_fix_at > self._stale_after
        ):
            return NavigationState(
                ServiceSnapshot(
                    "navigation",
                    ServiceStatus.DEGRADED,
                    self._clock(),
                    "GNSS fix is stale",
                    stale=True,
                ),
                NavigationFix.STALE,
                self._state.latitude,
                self._state.longitude,
                self._route is not None,
            )
        return self._state

    @property
    def route(self) -> RouteRequest | None:
        return self._route
