"""TrailCurrent integration boundaries for the headless MISSASI service."""

from MISSASI.trailcurrent.bus import TrailCurrentBus, TrailCurrentUnavailable
from MISSASI.trailcurrent.can import CanFrame, CanTrailCurrentAdapter
from MISSASI.trailcurrent.events import TrailCurrentEvent
from MISSASI.trailcurrent.mqtt import MqttTrailCurrentAdapter
from MISSASI.trailcurrent.signals import Signal, SignalName

__all__ = [
    "CanFrame",
    "CanTrailCurrentAdapter",
    "MqttTrailCurrentAdapter",
    "Signal",
    "SignalName",
    "TrailCurrentBus",
    "TrailCurrentEvent",
    "TrailCurrentUnavailable",
]
