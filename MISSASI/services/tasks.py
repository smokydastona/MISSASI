"""Bounded asynchronous task execution for optional MISSASI services.

The supervisor owns a fixed worker set and a bounded queue. Callers submit a
factory instead of a coroutine so a rejected submission cannot leak an already
created coroutine. Every accepted operation has a result future, an optional
per-operation timeout, and explicit cancellation semantics.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, TypeVar

T = TypeVar("T")
Operation = Callable[[], Awaitable[T]]


class TaskSupervisorError(RuntimeError):
    """Base class for supervisor lifecycle and capacity errors."""


class TaskSupervisorClosed(TaskSupervisorError):
    """Raised when work is submitted after shutdown begins."""


class TaskQueueFull(TaskSupervisorError):
    """Raised when bounded backpressure rejects new work."""


@dataclass(slots=True)
class _WorkItem:
    name: str
    operation: Operation[Any]
    future: asyncio.Future[Any]
    timeout: float | None


class TaskSupervisor:
    """Run bounded asynchronous operations with observable outcomes."""

    def __init__(
        self,
        *,
        workers: int = 1,
        queue_size: int = 32,
        default_timeout: float | None = 10.0,
    ) -> None:
        if workers < 1:
            raise ValueError("workers must be positive")
        if queue_size < 1:
            raise ValueError("queue_size must be positive")
        if default_timeout is not None and default_timeout <= 0:
            raise ValueError("default_timeout must be positive or None")
        self._workers_count = workers
        self._queue: asyncio.Queue[_WorkItem | None] = asyncio.Queue(queue_size)
        self._default_timeout = default_timeout
        self._workers: list[asyncio.Task[None]] = []
        self._closed = True
        self._in_flight = 0
        self._stats = {
            "submitted": 0,
            "completed": 0,
            "failed": 0,
            "timed_out": 0,
            "cancelled": 0,
            "rejected": 0,
        }

    async def start(self) -> None:
        if not self._closed:
            raise RuntimeError("task supervisor is already started")
        self._closed = False
        self._workers = [
            asyncio.create_task(self._worker(index), name=f"MISSASI-task-{index}")
            for index in range(self._workers_count)
        ]

    def submit(
        self,
        name: str,
        operation: Operation[T],
        *,
        timeout: float | None = None,
    ) -> asyncio.Future[T]:
        """Queue one operation without waiting; reject when backpressure applies."""
        if not name:
            raise ValueError("task name must not be empty")
        if self._closed:
            raise TaskSupervisorClosed("task supervisor is not running")
        effective_timeout = self._default_timeout if timeout is None else timeout
        if effective_timeout is not None and effective_timeout <= 0:
            raise ValueError("timeout must be positive or None")
        loop = asyncio.get_running_loop()
        future: asyncio.Future[T] = loop.create_future()
        item = _WorkItem(name, operation, future, effective_timeout)
        try:
            self._queue.put_nowait(item)
        except asyncio.QueueFull as exc:
            self._stats["rejected"] += 1
            raise TaskQueueFull(f"task queue is full; rejected {name}") from exc
        self._stats["submitted"] += 1
        return future

    async def _worker(self, index: int) -> None:
        del index
        while True:
            item = await self._queue.get()
            try:
                if item is None:
                    return
                if item.future.cancelled():
                    self._stats["cancelled"] += 1
                    continue
                self._in_flight += 1
                try:
                    result = (
                        await asyncio.wait_for(item.operation(), item.timeout)
                        if item.timeout is not None
                        else await item.operation()
                    )
                except asyncio.TimeoutError as exc:
                    self._stats["timed_out"] += 1
                    if not item.future.done():
                        item.future.set_exception(
                            TimeoutError(f"task timed out: {item.name}")
                        )
                    del exc
                except asyncio.CancelledError:
                    self._stats["cancelled"] += 1
                    if not item.future.done():
                        item.future.cancel()
                    raise
                except Exception as exc:
                    self._stats["failed"] += 1
                    if not item.future.done():
                        item.future.set_exception(exc)
                else:
                    self._stats["completed"] += 1
                    if not item.future.done():
                        item.future.set_result(result)
                finally:
                    self._in_flight -= 1
            finally:
                self._queue.task_done()

    async def close(self) -> None:
        """Stop workers and cancel queued work; running work is allowed to finish."""
        if self._closed:
            return
        self._closed = True
        while True:
            try:
                item = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            if item is not None and not item.future.done():
                item.future.cancel()
                self._stats["cancelled"] += 1
            self._queue.task_done()
        for _ in self._workers:
            self._queue.put_nowait(None)
        await asyncio.gather(*self._workers, return_exceptions=True)
        self._workers.clear()

    def describe(self) -> dict[str, int | bool]:
        return {
            "running": not self._closed,
            "workers": self._workers_count,
            "queued": self._queue.qsize(),
            "in_flight": self._in_flight,
            **self._stats,
        }
