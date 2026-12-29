"""Persistent, bounded diagnostic flight recorder and archive writer."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import socket
import tempfile
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any, Callable, Mapping


def validate_bundle(bundle: Path) -> dict[str, Any]:
    """Validate a bundle manifest and every recorded checksum."""
    manifest_path = bundle / "manifest.json"
    checksum_path = bundle / "SHA256SUMS"
    if not manifest_path.is_file() or not checksum_path.is_file():
        raise ValueError("diagnostic bundle is missing manifest.json or SHA256SUMS")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("format") != "missasi-diagnostic-bundle":
        raise ValueError("unsupported diagnostic bundle format")
    checked = 0
    for line in checksum_path.read_text(encoding="utf-8").splitlines():
        digest, separator, relative = line.partition("  ")
        if not separator or len(digest) != 64:
            raise ValueError("invalid checksum entry")
        target = (bundle / relative).resolve()
        if bundle.resolve() not in target.parents or not target.is_file():
            raise ValueError("checksum references a file outside the bundle")
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"checksum mismatch: {relative}")
        checked += 1
    return {
        "valid": True,
        "format": manifest["format"],
        "files_checked": checked,
        "manifest": manifest,
    }


class DiagnosticFlightRecorder:
    """Record observed events and preserve a bounded pre/post-failure window."""

    def __init__(
        self,
        state_directory: Path,
        *,
        pre_failure_events: int = 200,
        post_failure_events: int = 100,
        max_event_bytes: int = 1_048_576,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if pre_failure_events < 1 or post_failure_events < 1 or max_event_bytes < 1024:
            raise ValueError("recorder limits must be positive")
        self._state_directory = state_directory
        self._events_path = state_directory / "event-timeline.jsonl"
        self._pre_failure_events = pre_failure_events
        self._post_failure_events = post_failure_events
        self._max_event_bytes = max_event_bytes
        self._clock = clock
        self._events: deque[dict[str, Any]] = deque(maxlen=pre_failure_events)
        self._active_capture: dict[str, Any] | None = None
        self._persistence_error: str | None = None
        self._lock = threading.RLock()
        self._load()

    def _load(self) -> None:
        try:
            lines = self._events_path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return
        for line in lines[-self._pre_failure_events :]:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict):
                self._events.append(event)

    def record(self, event: Mapping[str, Any]) -> dict[str, Any]:
        """Persist one observed event and return the bounded normalized record."""
        normalized = dict(event)
        normalized.setdefault("timestamp", self._clock())
        normalized.setdefault(
            "event_id",
            hashlib.sha256(
                json.dumps(normalized, sort_keys=True, default=str).encode("utf-8")
            ).hexdigest()[:24],
        )
        encoded = json.dumps(
            normalized, sort_keys=True, separators=(",", ":"), default=str
        )
        if len(encoded.encode("utf-8")) > self._max_event_bytes:
            raise ValueError("diagnostic event exceeds configured size limit")
        with self._lock:
            self._events.append(normalized)
            try:
                self._state_directory.mkdir(parents=True, exist_ok=True)
                temporary = self._events_path.with_suffix(".tmp")
                temporary.write_text(
                    "".join(
                        json.dumps(
                            item, sort_keys=True, separators=(",", ":"), default=str
                        )
                        + "\n"
                        for item in self._events
                    ),
                    encoding="utf-8",
                )
                temporary.chmod(0o600)
                temporary.replace(self._events_path)
                self._persistence_error = None
            except OSError as error:
                self._persistence_error = type(error).__name__
            capture = self._active_capture
            if capture is not None:
                capture["post_events"].append(normalized)
                if len(capture["post_events"]) >= self._post_failure_events:
                    capture["completed"] = True
        return normalized

    def trigger(self, reason: str, *, component: str = "unknown") -> str:
        """Start a post-failure capture containing the current pre-failure ring."""
        with self._lock:
            capture_id = hashlib.sha256(
                f"{reason}:{component}:{self._clock()}".encode("utf-8")
            ).hexdigest()[:24]
            self._active_capture = {
                "capture_id": capture_id,
                "reason": reason,
                "component": component,
                "triggered_at": self._clock(),
                "pre_events": list(self._events),
                "post_events": [],
                "completed": False,
            }
            return capture_id

    def capture(self) -> dict[str, Any] | None:
        with self._lock:
            return (
                json.loads(json.dumps(self._active_capture, default=str))
                if self._active_capture
                else None
            )

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "persistent": self._persistence_error is None,
                "persistence_error": self._persistence_error,
                "event_count": len(self._events),
                "capture_active": self._active_capture is not None,
            }

    def recent(self, limit: int = 100) -> list[dict[str, Any]]:
        if limit < 1:
            raise ValueError("limit must be positive")
        with self._lock:
            return list(self._events)[-limit:]

    def clear(self) -> None:
        with self._lock:
            self._events.clear()
            self._active_capture = None
            try:
                self._events_path.unlink(missing_ok=True)
            except OSError as error:
                self._persistence_error = type(error).__name__

    def export_bundle(
        self,
        destination: Path,
        *,
        system_info: Mapping[str, Any] | None = None,
        configuration: Mapping[str, Any] | None = None,
        service_status: Mapping[str, Any] | None = None,
    ) -> Path:
        """Write a redacted, checksummed diagnostic archive atomically."""
        with self._lock:
            events = list(self._events)
            capture = self.capture()
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = Path(
            tempfile.mkdtemp(prefix="missasi-bundle-", dir=str(destination.parent))
        )
        try:
            root = temporary / "missasi-diagnostic-bundle"
            (root / "crash-reports").mkdir(parents=True)
            (root / "traces").mkdir()
            files: dict[str, Any] = {
                "system-info.json": dict(
                    system_info
                    or {
                        "hostname": socket.gethostname(),
                        "platform": platform.platform(),
                        "python": platform.python_version(),
                    }
                ),
                "hardware-inventory.json": {
                    "available": False,
                    "reason": "inventory adapter not configured",
                },
                "configuration-redacted.json": dict(configuration or {}),
                "service-status.json": dict(service_status or {}),
                "camera-health.json": {
                    "available": False,
                    "reason": "camera adapter not configured",
                },
                "audio-health.json": {
                    "available": False,
                    "reason": "audio adapter not configured",
                },
                "vehicle-bus-summary.json": {
                    "available": False,
                    "reason": "vehicle adapter not configured",
                },
                "firmware-health.json": {
                    "available": False,
                    "reason": "firmware adapter not configured",
                },
            }
            for relative, payload in files.items():
                path = root / relative
                path.write_text(
                    json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
                    encoding="utf-8",
                )
            (root / "event-timeline.jsonl").write_text(
                "".join(
                    json.dumps(item, sort_keys=True, default=str) + "\n"
                    for item in events
                ),
                encoding="utf-8",
            )
            (root / "power-history.csv").write_text(
                "timestamp,state\n", encoding="utf-8"
            )
            (root / "performance-metrics.csv").write_text(
                "timestamp,metric,value\n", encoding="utf-8"
            )
            if capture is not None:
                (root / "crash-reports" / f"{capture['capture_id']}.json").write_text(
                    json.dumps(capture, indent=2, sort_keys=True, default=str) + "\n",
                    encoding="utf-8",
                )
            manifest = {
                "format": "missasi-diagnostic-bundle",
                "version": 1,
                "created_at": self._clock(),
                "event_count": len(events),
                "capture_id": capture.get("capture_id") if capture else None,
            }
            (root / "manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            checksums = []
            for path in sorted(root.rglob("*")):
                if path.is_file() and path.name != "SHA256SUMS":
                    checksums.append(
                        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root)}"
                    )
            (root / "SHA256SUMS").write_text(
                "\n".join(checksums) + "\n", encoding="utf-8"
            )
            if destination.exists():
                shutil.rmtree(destination)
            os.replace(root, destination)
            return destination
        finally:
            shutil.rmtree(temporary, ignore_errors=True)
