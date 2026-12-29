"""Media source contracts, track records, and playback state."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol


class SourceKind(str, Enum):
    LOCAL = "local"
    SPOTIFY = "spotify"
    YOUTUBE_MUSIC = "youtube_music"
    BLUETOOTH = "bluetooth"
    USB = "usb"
    RADIO = "radio"


class PlaybackState(str, Enum):
    IDLE = "idle"
    PLAYING = "playing"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


class SearchUnavailable(RuntimeError):
    """The configured source cannot answer a search right now."""


@dataclass(frozen=True, slots=True)
class Track:
    source: str
    track_id: str
    title: str
    artist: str | None = None
    album: str | None = None
    duration_seconds: float | None = None
    uri: str | None = None
    artwork_url: str | None = None
    local_path: str | None = None

    def describe(self) -> dict[str, object]:
        return {
            "source": self.source,
            "id": self.track_id,
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "duration_seconds": self.duration_seconds,
            "uri": self.uri,
            "artwork_url": self.artwork_url,
        }


@dataclass(frozen=True, slots=True)
class SearchResult:
    query: str
    source: str
    tracks: tuple[Track, ...]
    available: bool = True
    reason: str | None = None

    def describe(self) -> dict[str, object]:
        return {
            "query": self.query,
            "source": self.source,
            "available": self.available,
            "reason": self.reason,
            "tracks": [track.describe() for track in self.tracks],
        }


@dataclass(slots=True)
class PlaybackStatus:
    state: PlaybackState = PlaybackState.IDLE
    source: str | None = None
    track: Track | None = None
    position_seconds: float = 0.0
    duration_seconds: float | None = None
    volume_percent: int = 50
    error: str | None = None
    updated_at: float = field(default_factory=lambda: 0.0)

    def describe(self) -> dict[str, object]:
        return {
            "state": self.state.value,
            "source": self.source,
            "track": self.track.describe() if self.track else None,
            "position_seconds": round(self.position_seconds, 3),
            "duration_seconds": self.duration_seconds,
            "volume_percent": self.volume_percent,
            "error": self.error,
            "updated_at": self.updated_at,
        }


class MediaSource(Protocol):
    kind: SourceKind

    async def search(self, query: str, limit: int) -> SearchResult: ...

    async def play(self, track: Track) -> None: ...

    async def pause(self) -> None: ...

    async def resume(self) -> None: ...

    async def stop(self) -> None: ...

    async def next(self) -> Track | None: ...

    async def previous(self) -> Track | None: ...

    async def seek(self, position_seconds: float) -> None: ...

    async def set_volume(self, percent: int) -> None: ...
