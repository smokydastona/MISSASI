"""Local file playback using a real OS media player.

The player is selected once per instance: mpv, then ffplay, then vlc. When no
player exists, playback raises LocalPlayerError; the service never claims a
file is playing without a live process.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import signal
import time
from dataclasses import dataclass
from pathlib import Path


class LocalPlayerError(RuntimeError):
    pass


@dataclass(slots=True)
class PlayerProcess:
    path: str
    process: asyncio.subprocess.Process
    started_at: float
    paused: bool = False


class LocalFilePlayer:
    def __init__(
        self,
        *,
        player: str | None = None,
        clock=time.monotonic,
        video: bool = False,
    ) -> None:
        self._clock = clock
        self._video = video
        self._player = player or self._detect_player()
        self._process: PlayerProcess | None = None

    @staticmethod
    def _detect_player() -> str | None:
        for name in ("mpv", "ffplay", "vlc"):
            if shutil.which(name):
                return name
        return None

    @property
    def available(self) -> bool:
        return self._player is not None

    async def start(self, path: str, position_seconds: float = 0.0) -> None:
        if not self.available:
            raise LocalPlayerError("no local media player is installed")
        if self._process is not None:
            raise LocalPlayerError("a local track is already running")
        resolved = Path(path).expanduser()
        if resolved.is_symlink():
            raise LocalPlayerError("symbolic links are not served")
        if not resolved.is_file():
            raise LocalPlayerError(f"media file does not exist: {resolved}")
        process = await asyncio.create_subprocess_exec(
            *self._command(resolved, position_seconds),
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        self._process = PlayerProcess(
            str(resolved), process, self._clock(), False
        )

    def _command(self, path: Path, position_seconds: float) -> list[str]:
        offset = max(0.0, position_seconds)
        if self._player == "mpv":
            command = ["mpv", "--really-quiet", "--no-terminal"]
            if self._video:
                command.append("--force-window=yes")
            if offset:
                command.extend(["--start", f"{offset:.3f}"])
            command.append(str(path))
            return command
        if self._player == "ffplay":
            command = ["ffplay", "-nodisp", "-autoexit"]
            if offset:
                command.extend(["-ss", f"{offset:.3f}"])
            command.append(str(path))
            return command
        return ["vlc", "--intf", "dummy", "--play-and-exit", str(path)]

    def _require_process(self) -> PlayerProcess:
        if self._process is None:
            raise LocalPlayerError("no local track is playing")
        return self._process

    def is_paused(self) -> bool:
        process = self._process
        return bool(process and process.paused)

    @property
    def position_seconds(self) -> float:
        process = self._process
        if process is None or process.paused:
            return 0.0
        return max(0.0, self._clock() - process.started_at)

    async def pause(self) -> None:
        process = self._require_process()
        if process.paused:
            return
        os.kill(process.process.pid, signal.SIGSTOP)
        process.paused = True

    async def resume(self) -> None:
        process = self._require_process()
        if not process.paused:
            return
        os.kill(process.process.pid, signal.SIGCONT)
        process.paused = False
        process.started_at = self._clock()

    async def stop(self) -> None:
        process = self._process
        if process is None:
            return
        self._process = None
        if process.paused:
            try:
                os.kill(process.process.pid, signal.SIGCONT)
            except ProcessLookupError:
                pass
        process.process.terminate()
        try:
            await asyncio.wait_for(process.process.wait(), timeout=3.0)
        except (asyncio.TimeoutError, ProcessLookupError):
            process.process.kill()
            await process.process.wait()

    async def seek(self, position_seconds: float) -> None:
        process = self._require_process()
        target = max(0.0, position_seconds)
        path = process.path
        was_paused = process.paused
        await self.stop()
        await self.start(path, target)
        if was_paused:
            await self.pause()

    async def set_volume(self, percent: int) -> None:
        if not 0 <= percent <= 100:
            raise ValueError("volume must be between 0 and 100")
        if self._process is None:
            return
        raise LocalPlayerError(
            f"live volume control is unavailable for {self._player}"
        )

    async def close(self) -> None:
        await self.stop()
