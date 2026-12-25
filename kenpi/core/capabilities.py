"""Capability declarations remain unavailable until evidence is recorded."""

from dataclasses import dataclass

from kenpi.core.models import CapabilityState, EvidenceLevel


@dataclass(frozen=True, slots=True)
class Capability:
    name: str
    state: CapabilityState
    evidence: EvidenceLevel
    detail: str

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.detail.strip():
            raise ValueError("capability name and detail are required")
        if self.state is CapabilityState.AVAILABLE and self.evidence < EvidenceLevel.E4:
            raise ValueError(
                "available hardware capabilities require at least E4 evidence"
            )


INITIAL_CAPABILITIES = (
    Capability(
        "camera_control",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "No A810 Lite protocol evidence",
    ),
    Capability(
        "live_preview",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "No A810 Lite stream evidence",
    ),
    Capability(
        "media_access",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "No A810 Lite file access evidence",
    ),
    Capability(
        "kenwood_touchscreen",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "Physical integration is unverified",
    ),
    Capability(
        "vehicle_power_coordination",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "No ESP32 hardware or firmware validation",
    ),
    Capability(
        "terrestrial_radio",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "No tuner hardware or reception validation",
    ),
    Capability(
        "offline_navigation",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "No GPS, renderer, routing, or offline map validation",
    ),
    Capability(
        "phone_projection",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "No phone projection transport or device validation",
    ),
    Capability(
        "parking_camera",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "No verified parking-camera input or reverse-trigger path",
    ),
    Capability(
        "surround_view",
        CapabilityState.BLOCKED,
        EvidenceLevel.E0,
        "No calibrated synchronized four-camera system",
    ),
    Capability(
        "vehicle_observation",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "Vehicle link exists but physical passive observation is unverified",
    ),
    Capability(
        "physical_controls",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "No physical rotary or steering-wheel input validation",
    ),
    Capability(
        "power_supervision",
        CapabilityState.NOT_VERIFIED,
        EvidenceLevel.E0,
        "Power state machine exists but electrical behavior is unverified",
    ),
)
