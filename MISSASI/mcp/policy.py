"""Security policy helpers for the MISSASI MCP server."""

from __future__ import annotations

import re
from pathlib import Path

# Paths that MCP tools are allowed to read. Anything outside is refused.
ALLOWED_ROOTS = (Path(".").resolve(),)

SECRET_PATTERNS = (re.compile(r"(?i)token|secret|password|private[-_ ]?key|refresh"),)


def redact(value: object) -> object:
    """Best-effort redaction of secrets in a result payload."""
    if isinstance(value, dict):
        return {
            k: (
                "[redacted]" if any(p.search(k) for p in SECRET_PATTERNS) else redact(v)
            )
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str) and any(p.search(value) for p in SECRET_PATTERNS):
        return "[redacted]"
    return value


def safe_path(path: str) -> Path:
    candidate = Path(path).resolve()
    for root in ALLOWED_ROOTS:
        if candidate == root or root in candidate.parents:
            return candidate
    raise ValueError("path is outside the allowed roots")
