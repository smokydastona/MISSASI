"""Diagnostic Centre command-line interface with truthful unavailable states."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

from kenpi.diagnostics.system import collect_network
from kenpi.services.health import collect_host_health


def _json(data: Any) -> None:
    print(json.dumps(data, sort_keys=True, indent=2, default=str))


def _health(_: argparse.Namespace) -> dict[str, Any]:
    return collect_host_health()


def _network(_: argparse.Namespace) -> dict[str, Any]:
    return collect_network()


def _unavailable(name: str) -> Callable[[argparse.Namespace], dict[str, Any]]:
    def command(_: argparse.Namespace) -> dict[str, Any]:
        return {"available": False, "state": "unavailable", "reason": f"{name} adapter is not configured"}

    return command


def _status(_: argparse.Namespace) -> dict[str, Any]:
    return {
        "service": "kenpi",
        "status": "unknown",
        "status_reason": "the CLI cannot prove whether a separate service process is running",
        "measured_at": time.time(),
        "health": collect_host_health(),
    }


def _doctor(_: argparse.Namespace) -> dict[str, Any]:
    health = collect_host_health()
    return {
        "status": "pass" if not health["collection_errors"] else "degraded",
        "checks": {
            "host_health": health,
            "network": collect_network(),
        },
    }


def _logs(arguments: argparse.Namespace) -> dict[str, Any]:
    path = Path(arguments.path)
    if not path.is_file():
        return {"available": False, "reason": "log file is unavailable", "path": str(path)}
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[-arguments.limit :]
    return {"available": True, "path": str(path), "lines": lines}


def _export(arguments: argparse.Namespace) -> dict[str, Any]:
    destination = Path(arguments.output)
    destination.mkdir(parents=True, exist_ok=True)
    bundle = {
        "manifest.json": {"format": "missasi-diagnostic-bundle", "version": 1},
        "system-info.json": collect_host_health(),
        "network.json": collect_network(),
    }
    for name, payload in bundle.items():
        (destination / name).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"available": True, "output": str(destination), "files": sorted(bundle)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="missasi", description="MISSASI Diagnostic Centre")
    sub = parser.add_subparsers(dest="command", required=True)
    commands: dict[str, Callable[[argparse.Namespace], dict[str, Any]]] = {
        "doctor": _doctor,
        "status": _status,
        "health": _health,
        "logs": _logs,
        "trace": _unavailable("trace"),
        "benchmark": _unavailable("benchmark"),
        "hardware": _unavailable("hardware inventory"),
        "power": _unavailable("power"),
        "audio": _unavailable("audio"),
        "camera": _unavailable("camera"),
        "network": _network,
        "vehicle": _unavailable("vehicle"),
        "firmware": _unavailable("firmware"),
        "recovery": _unavailable("recovery"),
    }
    for name in commands:
        command = sub.add_parser(name)
        command.set_defaults(handler=commands[name])
        if name == "logs":
            command.add_argument("--path", default="/var/log/kenpi/kenpi.jsonl")
            command.add_argument("--limit", type=int, default=100)
    export = sub.add_parser("diagnostics")
    export_sub = export.add_subparsers(dest="diagnostics_command", required=True)
    export_parser = export_sub.add_parser("export")
    export_parser.add_argument("--output", required=True)
    export_parser.set_defaults(handler=_export)
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    try:
        payload = arguments.handler(arguments)
    except (OSError, ValueError) as error:
        print(json.dumps({"error": type(error).__name__, "message": str(error)}), file=sys.stderr)
        return 2
    _json(payload)
    return 0 if payload.get("available", True) is not False else 3


if __name__ == "__main__":
    raise SystemExit(main())
