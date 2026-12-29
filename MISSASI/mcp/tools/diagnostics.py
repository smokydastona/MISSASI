"""Diagnostics and release-blocker MCP tools (read-only)."""

from __future__ import annotations

from pathlib import Path

from MISSASI.mcp.policy import redact, safe_path


def register(server) -> None:
    server.tool(
        "read_validation_report",
        "Read a validation report JSON file.",
        {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
            "additionalProperties": False,
        },
        lambda name: redact(_read_report(name)),
    )
    server.tool(
        "inspect_release_blockers",
        "Return the release blockers document.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: {
            "text": Path("docs/audit/RELEASE_BLOCKERS.md").read_text(encoding="utf-8")
        },
    )
    server.tool(
        "get_dependency_licences",
        "Return the dependency licence report.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(_load_json("validation/dependency-licences.json")),
    )
    server.tool(
        "get_sbom",
        "Return the CycloneDX SBOM if present.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(_load_json("validation/sbom.json")),
    )


def _load_json(path: str) -> dict:
    p = safe_path(path)
    if not p.is_file():
        return {"error": "not found"}
    import json

    return json.loads(p.read_text(encoding="utf-8"))


def _read_report(name: str) -> dict:
    if "/" in name or ".." in name:
        return {"error": "invalid name"}
    return _load_json(f"validation/{name}")
