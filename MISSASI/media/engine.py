"""Playback engine that coordinates local files and streaming sources."""

from __future__ import annotations

import asyncio
import json
import time
from collections import deque
from pathlib import Path
from typing import Awaitable, Callable

from MISSASI.media.local import LocalFilePlayer, LocalPlayerError
from MISSASI.media.source import (
    MediaSource,
    PlaybackState,
    PlaybackStatus,
    SearchResult,
    Track,
)


class MediaEngineError(RuntimeError):
    pass


class PlaybackEngine:
    def __init__(
        self,
        sources: dict[str, MediaSource],
        *,
        local_player: LocalFilePlayer | None = None,
        clock: Callable[[], float] = time.monotonic,
        state_path: Path | None = None,
        max_volume_percent: int = 100,
    ) -> None:
        self._sources = sources
        self._local = local_player or LocalFilePlayer()
        self._clock = clock
        self._state_path = state_path
        self._max_volume = max(1, min(100, max_volume_percent))
        self._queue: deque[Track] = deque()
        self._index = -1
        self._track: Track | None = None
        self._source: MediaSource | None = None
        self._state = PlaybackState.IDLE
        self._position = 0.0
        self._volume = 50
        self._error: str | None = None
        self._updated_at = 0.0
        self._lock = asyncio.Lock()

    @property
    def local_player(self) -> LocalFilePlayer:
        return self._local

    async def start(self) -> None:
        if self._state_path is not None:
            self._volume = self._load_volume()

    async def stop(self) -> None:
        await self._local.stop()
        self._source = None
        self._track = None
        self._queue.clear()
        self._index = -1
        self._state = PlaybackState.STOPPED
        self._position = 0.0
        self._error = None
        self._updated_at = self._clock()

    async def search(self, source: str, query: str, limit: int = 20) -> SearchResult:
        adapter = self._sources.get(source)
        if adapter is None:
            return SearchResult(
                query=query,
                source=source,
                tracks=(),
                available=False,
                reason=f"unknown media source: {source}",
            )
        try:
            return await adapter.search(query, limit)
        except Exception as exc:
            return SearchResult(
                query=query,
                source=source,
                tracks=(),
                available=False,
                reason=str(exc) or exc.__class__.__name__,
            )

    async def play_track(self, source: str, track: Track) -> PlaybackStatus:
        async with self._lock:
            adapter = self._sources.get(source)
            if adapter is None:
                raise MediaEngineError(f"unknown media source: {source}")
            if self._source is not None:
                try:
                    await self._source.stop()
                except Exception:
                    pass
            try:
                await adapter.play(track)
            except Exception as exc:
                self._error = str(exc) or exc.__class__.__name__
                self._state = PlaybackState.ERROR
                self._updated_at = self._clock()
                raise MediaEngineError(self._error) from exc
            if self._source is not None:
                try:
                    await self._source.stop()
                except Exception:
                    pass
            self._source = adapter
            self._track = track
            self._queue.clear()
            self._queue.append(track)
            self._index = 0
            self._state = PlaybackState.PLAYING
            self._position = 0.0
            self._error = None
            self._updated_at = self._clock()
            return self._status()

    async def toggle_pause(self) -> PlaybackStatus:
        async with self._lock:
            if self._state is PlaybackState.PLAYING:
                await self._pause()
            elif self._state is PlaybackState.PAUSED:
                await self._resume()
            else:
                raise MediaEngineError("nothing is playing")
            return self._status()

    async def _pause(self) -> None:
        assert self._source is not None and self._track is not None
        if self._source.kind.value == "local":
            await self._local.pause()
            self._state = PlaybackState.PAUSED
        else:
            await self._source.pause()
            self._state = PlaybackState.PAUSED
        self._updated_at = self._clock()

    async def _resume(self) -> None:
        assert self._source is not None and self._track is not None
        if self._source.kind.value == "local":
            await self._local.resume()
            self._state = PlaybackState.PLAYING
        else:
            await self._source.resume()
            self._state = PlaybackState.PLAYING
        self._updated_at = self._clock()

    async def stop(self) -> PlaybackStatus:
        async with self._lock:
            if self._source is not None:
                try:
                    await self._source.stop()
                except Exception:
                    pass
            await self._local.stop()
            self._queue.clear()
            self._index = -1
            self._track = None
            self._source = None
            self._state = PlaybackState.STOPPED
            self._position = 0.0
            self._error = None
            self._updated_at = self._clock()
            return self._status()

    async def next(self) -> PlaybackStatus:
        async with self._lock:
            if not self._queue:
                raise MediaEngineError("the queue is empty")
            self._index = (self._index + 1) % len(self._queue)
            track = self._queue[self._index]
            if self._source is not None:
                try:
                    await self._source.stop()
                except Exception:
                    pass
            if self._source is None:
                raise MediaEngineError("no active source")
            await self._source.play(track)
            self._track = track
            self._state = PlaybackState.PLAYING
            self._position = 0.0
            self._updated_at = self._clock()
            return self._status()

    async def previous(self) -> PlaybackStatus:
        async with self._lock:
            if not self._queue:
                raise MediaEngineError("the queue is empty")
            self._index = (self._index - 1) % len(self._queue)
            track = self._queue[self._index]
            if self._source is not None:
                try:
                    await self._source.stop()
                except Exception:
                    pass
            if self._source is None:
                raise MediaEngineError("no active source")
            await self._source.play(track)
            self._track = track
            self._state = PlaybackState.PLAYING
            self._position = 0.0
            self._updated_at = self._clock()
            return self._status()

    async def seek(self, position_seconds: float) -> PlaybackStatus:
        async with self._lock:
            if self._track is None or self._source is None:
                raise MediaEngineError("nothing is playing")
            if position_seconds < 0:
                raise ValueError("seek position must be non-negative")
            await self._source.seek(position_seconds)
            self._position = position_seconds
            self._updated_at = self._clock()
            return self._status()

    async def set_volume(self, percent: int) -> PlaybackStatus:
        async with self._lock:
            if not 0 <= percent <= self._max_volume:
                raise ValueError(f"volume must be between 0 and {self._max_volume}")
            self._volume = percent
            if self._source is not None:
                try:
                    await self._source.set_volume(percent)
                except Exception as exc:
                    self._error = str(exc) or exc.__class__.__name__
            await self._local.set_volume(percent)
            self._save_volume()
            self._updated_at = self._clock()
            return self._status()

    def status(self) -> PlaybackStatus:
        return self._status()

    def _status(self) -> PlaybackStatus:
        position = self._position
        if self._state is PlaybackState.PLAYING and self._track is not None:
            if self._source is not None and self._source.kind.value == "local":
                position = self._local.position_seconds
        duration = self._track.duration_seconds if self._track else None
        if duration is not None and position > duration:
            position = duration
        return PlaybackStatus(
            state=self._state,
            source=self._source.kind.value if self._source else None,
            track=self._track,
            position_seconds=position,
            duration_seconds=duration,
            volume_percent=self._volume,
            error=self._error,
            updated_at=self._updated_at,
        )

    def _local_position(self) -> float:
        if self._local.is_paused():
            return self._position
        position = self._local.position_seconds
        return min(position, self._track.duration_seconds or position)

    def _load_volume(self) -> int:
        if self._state_path is None:
            return 50
        try:
            value = json.loads(self._state_path.read_text(encoding="utf-8")).get(
                "volume"
            )
            number = int(value)
        except (OSError, ValueError, TypeError, AttributeError):
            return 50
        return max(0, min(self._max_volume, number))

    def _save_volume(self) -> None:
        if self._state_path is None:
            return
        try:
            self._state_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._state_path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"volume": self._volume}), encoding="utf-8")
            tmp.replace(self._state_path)
        except OSError:
            pass
