"""Versioned, transport-neutral TrailCurrent signal values."""

from __future__ import annotations

import time
from dataclasses import dataclass
from enum import StrEnum


class SignalName(StrEnum):
    CAMERA_RECORDING = "camera.recording.status"
    CAMERA_CONNECTION = "camera.connection.status"
    CAMERA_PREVIEW = "camera.preview.status"
    CAMERA_FAULT = "camera.fault"
    VEHICLE_STATUS = "vehicle.status"
    BUS_STATUS = "trailcurrent.bus.status"


@dataclass(frozen=True, slots=True)
class Signal:
    """A validated signal that can be published over MQTT, CAN or the API."""

    name: SignalName
    value: object
    source: str
    timestamp: float = 0.0
    schema_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.name, SignalName):
            raise TypeError("name must be a SignalName")
        if not self.source.strip() or "/" in self.source:
            raise ValueError("source must be a non-empty identifier")
        if self.schema_version != 1:
            raise ValueError("unsupported signal schema version")
        if self.timestamp == 0.0:
            object.__setattr__(self, "timestamp", time.time())

    def describe(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "name": self.name.value,
            "source": self.source,
            "timestamp": self.timestamp,
            "value": self.value,
        }
