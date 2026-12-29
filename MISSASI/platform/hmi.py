"""Typed boundary between MISSASI services and the Godwit HMI.

The boundary carries intent and observable state only. It does not access GPIO,
UART, display devices, or vehicle transports.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from enum import Enum
from typing import Callable


class HmiAction(str, Enum):
    MEDIA_PLAY_PAUSE = "media.play_pause"
    MEDIA_NEXT = "media.next"
    MEDIA_PREVIOUS = "media.previous"
    VOLUME_UP = "volume.up"
    VOLUME_DOWN = "volume.down"
    MUTE = "volume.mute"
    CAMERA_REVERSE = "camera.reverse"
    HOME = "home"


class PhysicalControl(str, Enum):
    VOLUME_ENCODER = "volume_encoder"
    MENU_ENCODER = "menu_encoder"
    VOLUME_BUTTON = "volume_button"
    MUTE_BUTTON = "mute_button"
    STEERING_WHEEL = "steering_wheel"


@dataclass(frozen=True, slots=True)
class HmiCommand:
    action: HmiAction
    source: PhysicalControl | str
    value: int | None = None

    def describe(self) -> dict[str, str | int | None]:
        return {
            "action": self.action.value,
            "source": self.source.value
            if isinstance(self.source, PhysicalControl)
            else self.source,
            "value": self.value,
        }


@dataclass(frozen=True, slots=True)
class HmiState:
    screen: str
    day_mode: bool
    brightness: int
    muted: bool

    def __post_init__(self) -> None:
        if not self.screen.strip():
            raise ValueError("HMI screen must be non-empty")
        if not 0 <= self.brightness <= 100:
            raise ValueError("HMI brightness must be between 0 and 100")


class ControlInputNormalizer:
    """Apply encoder/button debounce without claiming physical input exists."""

    def __init__(
        self,
        debounce_seconds: float = 0.05,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if debounce_seconds < 0:
            raise ValueError("debounce interval cannot be negative")
        self._debounce = debounce_seconds
        self._clock = clock
        self._last: dict[PhysicalControl, float] = {}

    def accept(self, control: PhysicalControl) -> bool:
        now = self._clock()
        previous = self._last.get(control)
        if previous is not None and now - previous < self._debounce:
            return False
        self._last[control] = now
        return True
