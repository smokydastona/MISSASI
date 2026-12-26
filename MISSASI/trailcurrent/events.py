"""TrailCurrent event contract shared by all transports."""

from __future__ import annotations

import json
from dataclasses import dataclass

from MISSASI.trailcurrent.signals import Signal


@dataclass(frozen=True, slots=True)
class TrailCurrentEvent:
    signal: Signal
    event_id: str

    def __post_init__(self) -> None:
        if not self.event_id.strip() or "/" in self.event_id:
            raise ValueError("event_id must be a non-empty identifier")

    def describe(self) -> dict[str, object]:
        return {"event_id": self.event_id, **self.signal.describe()}

    def encode(self) -> bytes:
        return json.dumps(
            self.describe(), separators=(",", ":"), sort_keys=True
        ).encode()

    @classmethod
    def decode(cls, payload: bytes) -> dict[str, object]:
        value = json.loads(payload)
        if (
            not isinstance(value, dict)
            or "event_id" not in value
            or "name" not in value
        ):
            raise ValueError("invalid TrailCurrent event")
        return value
