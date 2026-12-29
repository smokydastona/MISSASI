"""Diagnostic Centre command-line interface with truthful unavailable states."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

from MISSASI.diagnostics.recorder import DiagnosticFlightRecorder, validate_bundle
from MISSASI.diagnostics.system import collect_network
from MISSASI.services.health import collect_host_health


def _json(data: Any) -> None:
    print(json.dumps(data, sort_keys=True, indent=2, default=str))


def _health(_: argparse.Namespace) -> dict[str, Any]:
    return collect_host_health()


def _network(_: argparse.Namespace) -> dict[str, Any]:
    return collect_network()


def _unavailable(name: str) -> Callable[[argparse.Namespace], dict[str, Any]]:
    def command(_: argparse.Namespace) -> dict[str, Any]:
        return {
            "available": False,
            "state": "unavailable",
            "reason": f"{name} adapter is not configured",
        }

    return command


def _status(_: argparse.Namespace) -> dict[str, Any]:
    return {
        "service": "MISSASI",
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
        return {
            "available": False,
            "reason": "log file is unavailable",
            "path": str(path),
        }
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()[
        -arguments.limit :
    ]
    return {"available": True, "path": str(path), "lines": lines}


def _export(arguments: argparse.Namespace) -> dict[str, Any]:
    destination = Path(arguments.output)
    recorder = DiagnosticFlightRecorder(destination.parent / ".flight-recorder")
    recorder.record(
        {"component": "diagnostics-cli", "kind": "archive_export_requested"}
    )
    output = recorder.export_bundle(
        destination,
        system_info={"health": collect_host_health(), "network": collect_network()},
    )
    files = sorted(
        str(path.relative_to(output)) for path in output.rglob("*") if path.is_file()
    )
    return {"available": True, "output": str(output), "files": files}


def _delete_bundle(arguments: argparse.Namespace) -> dict[str, Any]:
    if not arguments.confirm:
        raise ValueError("deletion requires --confirm")
    path = Path(arguments.path)
    if not path.is_dir():
        raise ValueError("diagnostic bundle directory does not exist")
    import shutil

    shutil.rmtree(path)
    return {"deleted": True, "path": str(path)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="missasi", description="MISSASI Diagnostic Centre"
    )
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
            command.add_argument("--path", default="/var/log/MISSASI/MISSASI.jsonl")
            command.add_argument("--limit", type=int, default=100)
    export = sub.add_parser("diagnostics")
    export_sub = export.add_subparsers(dest="diagnostics_command", required=True)
    export_parser = export_sub.add_parser("export")
    export_parser.add_argument("--output", required=True)
    export_parser.set_defaults(handler=_export)
    validate_parser = export_sub.add_parser("validate")
    validate_parser.add_argument("bundle")
    validate_parser.set_defaults(
        handler=lambda args: validate_bundle(Path(args.bundle))
    )
    inspect_parser = export_sub.add_parser("inspect")
    inspect_parser.add_argument("bundle")
    inspect_parser.set_defaults(
        handler=lambda args: {
            "manifest": json.loads(
                (Path(args.bundle) / "manifest.json").read_text(encoding="utf-8")
            ),
            "files": sorted(
                str(path.relative_to(Path(args.bundle)))
                for path in Path(args.bundle).rglob("*")
                if path.is_file()
            ),
        }
    )
    delete_parser = export_sub.add_parser("delete")
    delete_parser.add_argument("path")
    delete_parser.add_argument("--confirm", action="store_true")
    delete_parser.set_defaults(handler=lambda args: _delete_bundle(args))
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    try:
        payload = arguments.handler(arguments)
    except (OSError, ValueError) as error:
        print(
            json.dumps({"error": type(error).__name__, "message": str(error)}),
            file=sys.stderr,
        )
        return 2
    _json(payload)
    return 0 if payload.get("available", True) is not False else 3


if __name__ == "__main__":
    raise SystemExit(main())
