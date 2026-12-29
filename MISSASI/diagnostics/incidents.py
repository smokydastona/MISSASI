"""Bounded correlation of cross-subsystem events into incident timelines.

Correlation is deliberately conservative. It records observed evidence and emits a
probable cause only when known event relationships are present; it never turns a
correlation into an independently verified diagnosis.
"""

from __future__ import annotations

import json
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class IncidentEvent:
    timestamp: float
    boot_id: str
    component: str
    kind: str
    detail: str
    software_version: str = ""
    sensor_values: dict[str, Any] = field(default_factory=dict)
    event_id: str = ""

    def describe(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class Incident:
    started_at: float
    ended_at: float
    boot_id: str
    probable_cause: str
    confidence: float
    reproduced: bool
    evidence: tuple[IncidentEvent, ...]
    recommended_checks: tuple[str, ...]

    def describe(self) -> dict[str, Any]:
        return {
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "boot_id": self.boot_id,
            "probable_cause": self.probable_cause,
            "confidence": round(self.confidence, 2),
            "reproduced": self.reproduced,
            "evidence": [event.describe() for event in self.evidence],
            "recommended_checks": list(self.recommended_checks),
        }


class IncidentTimeline:
    """Keep recent events and derive conservative incidents within a time window."""

    def __init__(
        self, path: Path | None = None, limit: int = 500, window_seconds: float = 30.0
    ) -> None:
        if limit < 1:
            raise ValueError("incident limit must be positive")
        if window_seconds <= 0:
            raise ValueError("incident window must be positive")
        self._path = path
        self._limit = limit
        self._window = window_seconds
        self._events: deque[IncidentEvent] = deque(maxlen=limit)
        if path is not None:
            try:
                records = json.loads(path.read_text(encoding="utf-8"))
                for record in records[-limit:]:
                    self._events.append(IncidentEvent(**record))
            except (OSError, TypeError, ValueError):
                self._events.clear()

    def record(self, event: IncidentEvent) -> None:
        self._events.append(event)
        self._persist()

    def recent(self, count: int = 50) -> list[IncidentEvent]:
        if count < 1:
            raise ValueError("count must be positive")
        return list(self._events)[-count:]

    def incidents(self, count: int = 20) -> list[Incident]:
        events = list(self._events)
        found: list[Incident] = []
        for index, first in enumerate(events):
            window = [
                event
                for event in events[index:]
                if event.boot_id == first.boot_id
                and event.timestamp - first.timestamp <= self._window
            ]
            kinds = {event.kind for event in window}
            if {
                "power.undervoltage",
                "audio.buffer_underrun",
                "usb.disconnect",
            } <= kinds:
                evidence = tuple(
                    event
                    for event in window
                    if event.kind
                    in {"power.undervoltage", "audio.buffer_underrun", "usb.disconnect"}
                )
                found.append(
                    Incident(
                        started_at=evidence[0].timestamp,
                        ended_at=evidence[-1].timestamp,
                        boot_id=first.boot_id,
                        probable_cause="power instability affecting the audio device",
                        confidence=0.85,
                        reproduced=False,
                        evidence=evidence,
                        recommended_checks=(
                            "inspect input voltage and brownout history",
                            "inspect USB power and connector retention",
                            "repeat with an independent audio device",
                        ),
                    )
                )
                break
        return found[-count:]

    def describe(self, count: int = 20) -> dict[str, Any]:
        return {
            "events": [event.describe() for event in self.recent(count)],
            "incidents": [incident.describe() for incident in self.incidents(count)],
        }

    def _persist(self) -> None:
        if self._path is None:
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self._path.with_suffix(".tmp")
            temporary.write_text(
                json.dumps(
                    [event.describe() for event in self._events], separators=(",", ":")
                ),
                encoding="utf-8",
            )
            temporary.chmod(0o600)
            temporary.replace(self._path)
        except OSError:
            # Diagnostics must never take down the service because storage is unavailable.
            return
