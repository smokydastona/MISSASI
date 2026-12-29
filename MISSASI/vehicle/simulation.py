"""Deterministic in-memory vehicle controller for host and CI tests.

The simulator models the UART byte stream only. It never reads GPIO, opens a
serial device, or controls vehicle or camera power.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable

from MISSASI.vehicle.messages import TypedMessage, to_frame_message
from MISSASI.vehicle.protocol import encode_message


class SimulatedVehicle:
    """A controllable byte stream that emits framed controller messages."""

    def __init__(self) -> None:
        self._inbox: asyncio.Queue[bytes] = asyncio.Queue()
        self.writes: list[bytes] = []
        self.closed = False
        self._sequence = 0

    async def read(self) -> bytes:
        if self.closed and self._inbox.empty():
            return b""
        return await self._inbox.get()

    def write(self, data: bytes) -> None:
        if self.closed:
            raise RuntimeError("simulated vehicle is closed")
        self.writes.append(data)

    def close(self) -> None:
        self.closed = True
        self._inbox.put_nowait(b"")

    def emit(self, message: TypedMessage, *, sequence: int | None = None) -> None:
        """Queue one complete controller frame."""
        if sequence is None:
            self._sequence = (self._sequence + 1) & 0xFFFF
            sequence = self._sequence
        self._inbox.put_nowait(encode_message(to_frame_message(message, sequence)))

    def emit_chunks(
        self,
        message: TypedMessage,
        splits: Iterable[int],
        *,
        sequence: int | None = None,
    ) -> None:
        """Queue one frame as deterministic partial reads."""
        if sequence is None:
            self._sequence = (self._sequence + 1) & 0xFFFF
            sequence = self._sequence
        frame = encode_message(to_frame_message(message, sequence))
        start = 0
        for end in splits:
            if not start < end <= len(frame):
                raise ValueError("splits must increase within the frame")
            self._inbox.put_nowait(frame[start:end])
            start = end
        if start != len(frame):
            self._inbox.put_nowait(frame[start:])
