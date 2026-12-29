"""Local media source backed by LocalFilePlayer and a file list."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from MISSASI.media.local import LocalFilePlayer, LocalPlayerError
from MISSASI.media.source import (
    MediaSource,
    PlaybackState,
    SearchResult,
    SourceKind,
    Track,
)

_EXTENSIONS = {
    ".mp3",
    ".flac",
    ".wav",
    ".m4a",
    ".ogg",
    ".opus",
    ".aac",
    ".mp4",
    ".mkv",
    ".webm",
}


class LocalSource(MediaSource):
    kind = SourceKind.LOCAL

    def __init__(
        self,
        root: Path,
        player: LocalFilePlayer | None = None,
        *,
        extensions: Iterable[str] = _EXTENSIONS,
    ) -> None:
        self._root = root
        self._player = player or LocalFilePlayer()
        self._extensions = frozenset(extensions)
        self._files: list[Track] = []
        self._index = -1
        self._state = PlaybackState.IDLE
        self._error: str | None = None

    async def discover(self) -> list[Track]:
        root = self._root.expanduser()
        if not root.is_dir():
            self._files = []
            return self._files
        files = sorted(
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in self._extensions
        )
        self._files = [
            Track(
                source="local",
                track_id=str(path),
                title=path.stem,
                artist=path.parent.name,
                local_path=str(path),
            )
            for path in files
        ]
        return self._files

    def tracks(self) -> list[Track]:
        return list(self._files)

    async def search(self, query: str, limit: int = 20) -> SearchResult:
        if not query.strip():
            raise ValueError("search query must not be empty")
        needle = query.casefold()
        matches = [
            track
            for track in self._files
            if needle in track.title.casefold()
            or needle in (track.artist or "").casefold()
        ]
        return SearchResult(query=query, source="local", tracks=tuple(matches[:limit]))

    async def play(self, track: Track) -> None:
        # Resolve the track through the trusted local registry. Client payloads
        # never carry a local_path; it is resolved server-side from discovered files.
        local_path = track.local_path
        if local_path is None:
            for known in self._files:
                if known.track_id == track.track_id and known.source == track.source:
                    local_path = known.local_path
                    break
        if local_path is None:
            raise LocalPlayerError("track not found in local media registry")
        self._validate_playback_path(local_path)
        await self._player.start(local_path)
        self._state = PlaybackState.PLAYING
        self._error = None

    def _validate_playback_path(self, local_path: str) -> None:
        """Resolve and contain a playback path under the media root.

        Rejects symlink escapes, paths outside the root, and unsupported extensions.
        """
        root = self._root.expanduser().resolve()
        requested = Path(local_path).expanduser()
        if requested.is_symlink():
            raise LocalPlayerError("symbolic links are not served")
        resolved = requested.resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            raise LocalPlayerError("media path outside the approved root")
        if resolved.suffix.lower() not in self._extensions:
            raise LocalPlayerError(f"unsupported media type: {resolved.suffix}")
        if not resolved.is_file():
            raise LocalPlayerError(f"media file does not exist: {resolved}")

    async def pause(self) -> None:
        await self._player.pause()
        self._state = PlaybackState.PAUSED

    async def resume(self) -> None:
        await self._player.resume()
        self._state = PlaybackState.PLAYING

    async def stop(self) -> None:
        await self._player.stop()
        self._state = PlaybackState.STOPPED

    async def next(self) -> Track | None:
        if not self._files:
            return None
        self._index = (self._index + 1) % len(self._files)
        await self.play(self._files[self._index])
        return self._files[self._index]

    async def previous(self) -> Track | None:
        if not self._files:
            return None
        self._index = (self._index - 1) % len(self._files)
        await self.play(self._files[self._index])
        return self._files[self._index]

    async def seek(self, position_seconds: float) -> None:
        await self._player.seek(position_seconds)

    async def set_volume(self, percent: int) -> None:
        await self._player.set_volume(percent)

    async def is_playing(self) -> bool:
        return self._state is PlaybackState.PLAYING
