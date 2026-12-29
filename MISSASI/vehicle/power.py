"""Deterministic power-supervision policy for the Pi/ESP32 boundary."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


class PowerDecision(str, Enum):
    KEEP_RUNNING = "keep_running"
    REQUEST_SHUTDOWN = "request_shutdown"
    EMERGENCY_ISOLATION = "emergency_isolation"


@dataclass(frozen=True, slots=True)
class PowerReading:
    voltage: float
    ignition: bool
    cranking: bool = False
    temperature_c: float | None = None

    def __post_init__(self) -> None:
        if not math.isfinite(self.voltage):
            raise ValueError("voltage must be finite")
        if self.voltage < 0:
            raise ValueError("voltage cannot be negative")


class PowerSupervisorPolicy:
    """Decide safe power transitions; an ESP32 adapter must enforce them."""

    def __init__(
        self, cutoff_voltage: float = 11.5, emergency_voltage: float = 10.5
    ) -> None:
        if not 0 < emergency_voltage < cutoff_voltage:
            raise ValueError("emergency voltage must be below cutoff voltage")
        self.cutoff_voltage = cutoff_voltage
        self.emergency_voltage = emergency_voltage

    def decide(self, reading: PowerReading, parked_seconds: float = 0) -> PowerDecision:
        if reading.voltage <= self.emergency_voltage:
            return PowerDecision.EMERGENCY_ISOLATION
        if (
            not reading.ignition
            and not reading.cranking
            and (reading.voltage <= self.cutoff_voltage or parked_seconds > 300)
        ):
            return PowerDecision.REQUEST_SHUTDOWN
        return PowerDecision.KEEP_RUNNING
