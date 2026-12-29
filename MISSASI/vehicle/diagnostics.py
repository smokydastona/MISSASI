"""Read-only automotive diagnostic models and passive observation policy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class DiagnosticProtocol(str, Enum):
    OBD2_CAN = "obd2_can"
    OBD2_KLINE = "obd2_kline"
    PASSIVE_CAN = "passive_can"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class TroubleCode:
    code: str
    status: str
    description: str = ""

    def __post_init__(self) -> None:
        if not self.code.strip() or not self.status.strip():
            raise ValueError("trouble code and status are required")


@dataclass(frozen=True, slots=True)
class LivePid:
    name: str
    value: float
    unit: str
    observed_at: float

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.unit.strip():
            raise ValueError("PID name and unit are required")
        if self.observed_at < 0:
            raise ValueError("PID timestamp cannot be negative")


@dataclass(frozen=True, slots=True)
class PassiveCanFrame:
    arbitration_id: int
    data_hex: str
    observed_at: float

    def __post_init__(self) -> None:
        if not 0 <= self.arbitration_id <= 0x1FFFFFFF:
            raise ValueError("CAN arbitration ID is out of range")
        if len(self.data_hex) % 2 or any(
            char not in "0123456789abcdefABCDEF" for char in self.data_hex
        ):
            raise ValueError("CAN data must be hexadecimal")


class ReadOnlyDiagnosticSession:
    """Collect observed diagnostics while exposing no ECU write operation."""

    def __init__(
        self, protocol: DiagnosticProtocol = DiagnosticProtocol.UNKNOWN
    ) -> None:
        self.protocol = protocol
        self._codes: list[TroubleCode] = []
        self._pids: list[LivePid] = []
        self._frames: list[PassiveCanFrame] = []

    def record_code(self, code: TroubleCode) -> None:
        self._codes.append(code)

    def record_pid(self, pid: LivePid) -> None:
        self._pids.append(pid)

    def record_passive_frame(self, frame: PassiveCanFrame) -> None:
        self._frames.append(frame)

    def describe(self) -> dict[str, object]:
        return {
            "protocol": self.protocol.value,
            "read_only": True,
            "trouble_codes": [
                code.__dict__
                if hasattr(code, "__dict__")
                else {
                    "code": code.code,
                    "status": code.status,
                    "description": code.description,
                }
                for code in self._codes
            ],
            "live_pids": [
                {
                    "name": pid.name,
                    "value": pid.value,
                    "unit": pid.unit,
                    "observed_at": pid.observed_at,
                }
                for pid in self._pids
            ],
            "passive_can_frames": [
                {
                    "arbitration_id": frame.arbitration_id,
                    "data_hex": frame.data_hex,
                    "observed_at": frame.observed_at,
                }
                for frame in self._frames
            ],
        }
