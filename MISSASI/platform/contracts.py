"""Deterministic contracts shared by MISSASI platform service adapters.

These models describe observable state only. They do not open transports, issue
vehicle commands, or claim that a physical device is present.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol


class ServiceStatus(str, Enum):
    UNAVAILABLE = "unavailable"
    STARTING = "starting"
    READY = "ready"
    DEGRADED = "degraded"
    FAILED = "failed"
    STOPPING = "stopping"


@dataclass(frozen=True, slots=True)
class ServiceSnapshot:
    """Point-in-time service state with explicit failure and freshness data."""

    name: str
    status: ServiceStatus
    observed_at: float
    detail: str = ""
    stale: bool = False
    metadata: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("service name must be non-empty")
        if self.observed_at < 0:
            raise ValueError("observed_at must be non-negative")
        if (
            self.status in (ServiceStatus.DEGRADED, ServiceStatus.FAILED)
            and not self.detail.strip()
        ):
            raise ValueError("degraded or failed services require detail")
        if self.stale and self.status is ServiceStatus.READY:
            raise ValueError("stale state cannot be reported as ready")


class PlatformService(Protocol):
    """Lifecycle and state contract for a deterministic platform adapter."""

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    def snapshot(self) -> ServiceSnapshot: ...


class AudioRoute(str, Enum):
    MEDIA = "media"
    NAVIGATION = "navigation"
    PHONE = "phone"
    AI = "ai"
    ALERT = "alert"


@dataclass(frozen=True, slots=True)
class AudioState:
    snapshot: ServiceSnapshot
    active_route: AudioRoute | None = None
    media_volume: int = 0
    navigation_volume: int = 0
    phone_volume: int = 0
    ai_volume: int = 0
    ducked: bool = False

    def __post_init__(self) -> None:
        for value in (
            self.media_volume,
            self.navigation_volume,
            self.phone_volume,
            self.ai_volume,
        ):
            if not 0 <= value <= 100:
                raise ValueError("audio volumes must be between 0 and 100")


class RadioBand(str, Enum):
    AM = "am"
    FM = "fm"


@dataclass(frozen=True, slots=True)
class RadioState:
    snapshot: ServiceSnapshot
    band: RadioBand | None = None
    frequency_khz: int | None = None
    stereo: bool | None = None
    signal_strength: int | None = None
    rds_text: str = ""

    def __post_init__(self) -> None:
        if self.frequency_khz is not None and self.frequency_khz <= 0:
            raise ValueError("radio frequency must be positive")
        if self.signal_strength is not None and not 0 <= self.signal_strength <= 100:
            raise ValueError("signal strength must be between 0 and 100")


class NavigationFix(str, Enum):
    NO_FIX = "no_fix"
    VALID = "valid"
    STALE = "stale"


@dataclass(frozen=True, slots=True)
class NavigationState:
    snapshot: ServiceSnapshot
    fix: NavigationFix = NavigationFix.NO_FIX
    latitude: float | None = None
    longitude: float | None = None
    route_active: bool = False

    def __post_init__(self) -> None:
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be supplied together")
        if self.latitude is not None and not -90 <= self.latitude <= 90:
            raise ValueError("latitude out of range")
        if self.longitude is not None and not -180 <= self.longitude <= 180:
            raise ValueError("longitude out of range")
        if self.fix is NavigationFix.VALID and self.latitude is None:
            raise ValueError("valid navigation fix requires coordinates")


@dataclass(frozen=True, slots=True)
class CameraState:
    snapshot: ServiceSnapshot
    live: bool = False
    frame_age_seconds: float | None = None
    source: str = ""

    def __post_init__(self) -> None:
        if self.frame_age_seconds is not None and self.frame_age_seconds < 0:
            raise ValueError("frame age must be non-negative")
        if self.live and (not self.source or self.frame_age_seconds is None):
            raise ValueError("live camera state requires source and frame age")
        if self.live and self.snapshot.stale:
            raise ValueError("stale camera state cannot be live")


@dataclass(frozen=True, slots=True)
class VehicleState:
    snapshot: ServiceSnapshot
    ignition: bool | None = None
    reverse: bool | None = None
    speed_kph: float | None = None
    battery_voltage: float | None = None

    def __post_init__(self) -> None:
        if self.speed_kph is not None and self.speed_kph < 0:
            raise ValueError("vehicle speed must be non-negative")
        if self.battery_voltage is not None and self.battery_voltage < 0:
            raise ValueError("battery voltage must be non-negative")


class PowerState(str, Enum):
    OFF = "off"
    IGNITION = "ignition"
    STARTING = "starting"
    RUNNING = "running"
    SHUTDOWN_PENDING = "shutdown_pending"
    FAULT = "fault"


@dataclass(frozen=True, slots=True)
class PowerSnapshot:
    snapshot: ServiceSnapshot
    state: PowerState
    shutdown_requested: bool = False
    shutdown_acknowledged: bool = False

    def __post_init__(self) -> None:
        if self.shutdown_acknowledged and not self.shutdown_requested:
            raise ValueError("shutdown acknowledgement requires a request")
