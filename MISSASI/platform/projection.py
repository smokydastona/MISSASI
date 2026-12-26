"""Phone projection and telephony contracts without vendor protocol assumptions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from MISSASI.platform.contracts import ServiceSnapshot, ServiceStatus


class ProjectionProtocol(str, Enum):
    ANDROID_AUTO = "android_auto"
    CARPLAY = "carplay"


class ProjectionTransport(str, Enum):
    USB = "usb"
    WIFI = "wifi"


class PhoneCallState(str, Enum):
    IDLE = "idle"
    DIALING = "dialing"
    RINGING = "ringing"
    ACTIVE = "active"
    ENDED = "ended"


@dataclass(frozen=True, slots=True)
class ProjectionState:
    snapshot: ServiceSnapshot
    protocol: ProjectionProtocol | None = None
    transport: ProjectionTransport | None = None
    phone_id: str | None = None
    connected: bool = False
    reconnect_attempt: int = 0

    def __post_init__(self) -> None:
        if self.connected and (self.protocol is None or self.transport is None):
            raise ValueError("connected projection requires protocol and transport")
        if self.reconnect_attempt < 0:
            raise ValueError("reconnect attempt cannot be negative")


@dataclass(frozen=True, slots=True)
class TelephonyState:
    snapshot: ServiceSnapshot
    call: PhoneCallState = PhoneCallState.IDLE
    phone_id: str | None = None
    number_redacted: str | None = None
    microphone_ready: bool = False
    echo_cancellation: bool = False

    def __post_init__(self) -> None:
        if self.call is PhoneCallState.IDLE and self.number_redacted is not None:
            raise ValueError("idle call cannot expose a phone number")


def disconnected_projection(detail: str = "no compatible phone") -> ProjectionState:
    return ProjectionState(
        ServiceSnapshot("phone_projection", ServiceStatus.UNAVAILABLE, 0, detail),
    )
