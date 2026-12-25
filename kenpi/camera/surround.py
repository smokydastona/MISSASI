"""Contracts for synchronized, calibrated surround-view cameras."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CameraCalibration:
    camera_id: str
    matrix: tuple[float, ...]
    distortion: tuple[float, ...]

    def __post_init__(self) -> None:
        if not self.camera_id.strip():
            raise ValueError("camera ID must be non-empty")
        if len(self.matrix) != 9:
            raise ValueError("camera matrix must contain nine values")
        if not self.distortion:
            raise ValueError("distortion coefficients are required")


@dataclass(frozen=True, slots=True)
class SynchronizedFrame:
    camera_id: str
    timestamp: float
    frame_number: int

    def __post_init__(self) -> None:
        if not self.camera_id.strip() or self.timestamp < 0 or self.frame_number < 0:
            raise ValueError("invalid synchronized frame metadata")


class SurroundViewValidator:
    """Validate calibration and frame synchronization before stitching."""

    def __init__(self, max_skew_seconds: float = 0.02) -> None:
        if max_skew_seconds <= 0:
            raise ValueError("max_skew_seconds must be positive")
        self._max_skew = max_skew_seconds
        self._calibration: dict[str, CameraCalibration] = {}

    def add_calibration(self, calibration: CameraCalibration) -> None:
        self._calibration[calibration.camera_id] = calibration

    def validate(self, frames: tuple[SynchronizedFrame, ...]) -> tuple[bool, str]:
        if len(frames) != 4:
            return False, "surround view requires exactly four camera frames"
        ids = {frame.camera_id for frame in frames}
        if len(ids) != 4 or ids != set(self._calibration):
            return False, "calibration is missing for one or more camera frames"
        timestamps = [frame.timestamp for frame in frames]
        if max(timestamps) - min(timestamps) > self._max_skew:
            return False, "camera frames exceed synchronization skew"
        return True, "four calibrated frames are synchronized"
