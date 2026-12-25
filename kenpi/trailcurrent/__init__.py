"""TrailCurrent integration boundaries for the headless Kenpi service."""

from kenpi.trailcurrent.bus import TrailCurrentBus, TrailCurrentUnavailable
from kenpi.trailcurrent.can import CanFrame, CanTrailCurrentAdapter
from kenpi.trailcurrent.events import TrailCurrentEvent
from kenpi.trailcurrent.mqtt import MqttTrailCurrentAdapter
from kenpi.trailcurrent.signals import Signal, SignalName

__all__ = [
    "CanFrame",
    "CanTrailCurrentAdapter",
    "MqttTrailCurrentAdapter",
    "Signal",
    "TrailCurrentBus",
    "TrailCurrentEvent",
    "TrailCurrentUnavailable",
]
