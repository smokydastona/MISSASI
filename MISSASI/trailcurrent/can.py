"""SocketCAN boundary; frame decoding stays outside the MISSASI core."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from MISSASI.trailcurrent.bus import TrailCurrentUnavailable
from MISSASI.trailcurrent.events import TrailCurrentEvent


@dataclass(frozen=True, slots=True)
class CanFrame:
    arbitration_id: int
    data: bytes
    is_extended: bool = False

    def __post_init__(self) -> None:
        maximum = 0x1FFFFFFF if self.is_extended else 0x7FF
        if not 0 <= self.arbitration_id <= maximum:
            raise ValueError("invalid CAN arbitration id")
        if not isinstance(self.data, bytes) or len(self.data) > 8:
            raise ValueError("classic CAN data must contain at most 8 bytes")


class CanTransport(Protocol):
    async def send(self, frame: CanFrame) -> None: ...


class CanTrailCurrentAdapter:
    """Outbound CAN boundary with no vehicle-specific signal assumptions."""

    def __init__(self, transport: CanTransport) -> None:
        self._transport = transport
        self._enabled = False

    def enable(self) -> None:
        self._enabled = True

    def disable(self) -> None:
        self._enabled = False

    async def publish(self, event: TrailCurrentEvent) -> None:
        if not self._enabled:
            raise TrailCurrentUnavailable("CAN transport is disabled")
        raise TrailCurrentUnavailable(
            f"no CAN mapping is registered for {event.signal.name.value}"
        )
