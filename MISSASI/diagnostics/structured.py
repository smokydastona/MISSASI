"""Structured, bounded diagnostic logging for MISSASI services."""

from __future__ import annotations

import contextvars
import json
import logging
import re
import time
import uuid
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Mapping

_CORRELATION_ID: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "MISSASI_correlation_id", default=None
)
_TRACE_ID: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "MISSASI_trace_id", default=None
)
_SECRET = re.compile(
    r"(?i)(token|password|secret|api[_-]?key|authorization)([=:]\s*)([^,\s]+)"
)


def set_context(
    *, correlation_id: str | None = None, trace_id: str | None = None
) -> tuple[object, object]:
    """Set request context and return tokens suitable for reset."""
    return (
        _CORRELATION_ID.set(correlation_id or str(uuid.uuid4())),
        _TRACE_ID.set(trace_id or str(uuid.uuid4())),
    )


def reset_context(tokens: tuple[object, object]) -> None:
    _CORRELATION_ID.reset(tokens[0])
    _TRACE_ID.reset(tokens[1])


def redact(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): redact(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    if isinstance(value, str):
        return _SECRET.sub(r"\1\2[REDACTED]", value)
    return value


class JsonFormatter(logging.Formatter):
    """Emit one redacted JSON object per log record."""

    def format(self, record: logging.LogRecord) -> str:
        event: dict[str, Any] = {
            "severity": record.levelname,
            "logger": record.name,
            "component": getattr(record, "component", record.name),
            "monotonic_ns": time.monotonic_ns(),
            "wall_time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "message": record.getMessage(),
            "correlation_id": _CORRELATION_ID.get(),
            "trace_id": _TRACE_ID.get(),
        }
        for key in ("error_code", "recovery_outcome", "subsystem"):
            if hasattr(record, key):
                event[key] = getattr(record, key)
        if record.exc_info:
            event["exception"] = self.formatException(record.exc_info)
        return json.dumps(redact(event), sort_keys=True, ensure_ascii=False)


def configure_logging(
    *,
    level: int = logging.INFO,
    log_path: Path | None = None,
    max_bytes: int = 5 * 1024 * 1024,
    backups: int = 3,
) -> logging.Logger:
    """Configure the root logger without adding duplicate handlers."""
    root = logging.getLogger()
    root.setLevel(level)
    if not any(isinstance(handler, JsonFormatterHandler) for handler in root.handlers):
        root.addHandler(JsonFormatterHandler())
    if log_path is not None and not any(
        isinstance(handler, RotatingFileHandler)
        and Path(handler.baseFilename) == log_path
        for handler in root.handlers
    ):
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            log_path, maxBytes=max_bytes, backupCount=backups, encoding="utf-8"
        )
        handler.setFormatter(JsonFormatter())
        root.addHandler(handler)
    return root


class JsonFormatterHandler(logging.StreamHandler):
    def __init__(self) -> None:
        super().__init__()
        self.setFormatter(JsonFormatter())
