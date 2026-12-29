"""Authenticated, allow-listed automotive intents for the optional AI computer."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class AutomotiveIntent(str, Enum):
    SELECT_AUDIO_SOURCE = "select_audio_source"
    SET_VOLUME = "set_volume"
    SET_DESTINATION = "set_destination"
    SHOW_DIAGNOSTICS = "show_diagnostics"
    SET_DISPLAY_MODE = "set_display_mode"


@dataclass(frozen=True, slots=True)
class IntentRequest:
    request_id: str
    intent: AutomotiveIntent
    arguments: dict[str, Any]
    authenticated_subject: str

    def __post_init__(self) -> None:
        if not self.request_id.strip() or not self.authenticated_subject.strip():
            raise ValueError("intent identity fields are required")


@dataclass(frozen=True, slots=True)
class IntentResult:
    request_id: str
    accepted: bool
    reason: str
    effects: tuple[str, ...] = ()


class AutomotiveIntentGateway:
    """Validate intent shape and scope; execution remains with local services."""

    _required: dict[AutomotiveIntent, tuple[str, ...]] = {
        AutomotiveIntent.SELECT_AUDIO_SOURCE: ("source",),
        AutomotiveIntent.SET_VOLUME: ("volume",),
        AutomotiveIntent.SET_DESTINATION: ("destination",),
        AutomotiveIntent.SHOW_DIAGNOSTICS: (),
        AutomotiveIntent.SET_DISPLAY_MODE: ("mode",),
    }

    def validate(self, request: IntentRequest) -> IntentResult:
        required = self._required[request.intent]
        missing = [key for key in required if key not in request.arguments]
        if missing:
            return IntentResult(
                request.request_id, False, f"missing arguments: {', '.join(missing)}"
            )
        if any(
            key.startswith(("shell", "vehicle_write", "transport"))
            for key in request.arguments
        ):
            return IntentResult(
                request.request_id, False, "arbitrary transport arguments are forbidden"
            )
        if request.intent is AutomotiveIntent.SET_VOLUME:
            volume = request.arguments["volume"]
            if not isinstance(volume, int) or not 0 <= volume <= 100:
                return IntentResult(
                    request.request_id, False, "volume must be an integer from 0 to 100"
                )
        return IntentResult(
            request.request_id, True, "validated; local service approval still required"
        )
