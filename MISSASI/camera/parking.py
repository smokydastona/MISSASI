"""Independent reverse-camera safety path state and stale-frame policy."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from enum import Enum
from typing import Callable


class ParkingCameraStatus(str, Enum):
    UNAVAILABLE = "unavailable"
    READY = "ready"
    LIVE = "live"
    STALE = "stale"
    SIGNAL_LOST = "signal_lost"


@dataclass(frozen=True, slots=True)
class ParkingCameraState:
    status: ParkingCameraStatus
    source: str
    frame_age_seconds: float | None
    reverse_active: bool
    detail: str


class IndependentParkingCamera:
    """Keep reverse-camera state independent from MISSASI and dashcam services."""

    def __init__(
        self, clock: Callable[[], float] = time.monotonic, stale_after: float = 0.2
    ) -> None:
        if stale_after <= 0:
            raise ValueError("stale_after must be positive")
        self._clock = clock
        self._stale_after = stale_after
        self._reverse_active = False
        self._last_frame: float | None = None
        self._source = ""
        self._signal = False

    def set_reverse(self, active: bool) -> None:
        self._reverse_active = active
        if not active:
            self._last_frame = None

    def report_signal(self, source: str, present: bool) -> None:
        if present and not source.strip():
            raise ValueError("camera source is required when signal is present")
        if present and source.strip() != self._source:
            # Clear freshness on source change
            self._last_frame = None
        if not present:
            # Clear freshness on signal loss
            self._last_frame = None
        self._source = source if present else ""
        self._signal = present

    def report_frame(self, observed_at: float | None = None) -> None:
        if not self._signal:
            raise RuntimeError("cannot accept a frame without camera signal")
        frame_time = self._clock() if observed_at is None else observed_at
        if not math.isfinite(frame_time):
            raise ValueError("frame timestamp must be finite")
        if frame_time > self._clock():
            raise ValueError("frame timestamp cannot be in the future")
        self._last_frame = frame_time

    def snapshot(self) -> ParkingCameraState:
        if not self._reverse_active:
            return ParkingCameraState(
                ParkingCameraStatus.READY, self._source, None, False, "reverse inactive"
            )
        if not self._signal:
            return ParkingCameraState(
                ParkingCameraStatus.SIGNAL_LOST,
                "",
                None,
                True,
                "reverse camera signal unavailable",
            )
        if self._last_frame is None:
            return ParkingCameraState(
                ParkingCameraStatus.STALE, self._source, None, True, "no frame received"
            )
        age = max(0.0, self._clock() - self._last_frame)
        status = (
            ParkingCameraStatus.LIVE
            if age <= self._stale_after
            else ParkingCameraStatus.STALE
        )
        detail = (
            "live frame" if status is ParkingCameraStatus.LIVE else "frame is stale"
        )
        return ParkingCameraState(status, self._source, age, True, detail)
