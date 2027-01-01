#!/usr/bin/env python3
"""Generate browser manifests from canonical MISSASI sources."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "simulator" / "public" / "generated"
ASSET_OUT = OUT / "assets"
THEME_ROOT = ROOT / "MISSASI" / "ui" / "themes" / "builtin"
PACK = ROOT / "MISSASI" / "ui" / "resource-packs" / "missasi-default.zip"
REGISTER = ROOT / "validation" / "register.toml"
DEMO_DATA = ROOT / "missasi" / "godwit" / "hmi" / "qml" / "DemoData.js"
QML_APPS = ROOT / "missasi" / "godwit" / "hmi" / "qml" / "apps"
MANIFESTS = ROOT / "MISSASI" / "assets" / "manifests"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(name: str, value: object) -> None:
    target = OUT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def parse_themes() -> None:
    themes = []
    for path in sorted(THEME_ROOT.glob("*.toml")):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        root = data.get("theme", data)
        effects = data.get("effects", {})
        tokens = {
            key: value for key, value in root.items() if key not in {"name", "version"}
        }
        for section in ("colors", "shape", "spacing", "typography"):
            values = tokens.pop(section, {})
            if isinstance(values, dict):
                tokens.update(values)
        tokens.update(effects)
        themes.append(
            {
                "id": path.stem,
                "name": root.get("name", path.stem),
                "version": root.get("version", 1),
                "source": path.relative_to(ROOT).as_posix(),
                "sha256": sha256(path),
                "tokens": tokens,
            }
        )
    write_json(
        "themes.json",
        {"schemaVersion": 1, "source": "MISSASI/ui/themes/builtin", "themes": themes},
    )


def parse_evidence() -> None:
    data = tomllib.loads(REGISTER.read_text(encoding="utf-8"))
    capabilities = []
    for capability in data.get("capability", []):
        capabilities.append(
            {
                "id": capability["id"],
                "implementation": capability["implementation"],
                "hardware": bool(capability.get("hardware", False)),
                "evidence": capability["evidence"],
                "tests": capability.get("tests", []),
                "missing": capability.get("missing", ""),
                "source": REGISTER.relative_to(ROOT).as_posix(),
            }
        )
    write_json(
        "evidence.json",
        {
            "schemaVersion": 1,
            "classification": "NOT PRODUCTION READY",
            "capabilities": capabilities,
        },
    )


def parse_resources() -> None:
    if not PACK.is_file():
        raise FileNotFoundError(PACK)
    ASSET_OUT.mkdir(parents=True, exist_ok=True)
    animations: dict[str, list[str]] = defaultdict(list)
    entries = []
    with ZipFile(PACK) as archive:
        for info in sorted(archive.infolist(), key=lambda item: item.filename):
            name = Path(info.filename)
            if (
                name.parts
                and name.parts[0] in {"elements", "animations"}
                and name.suffix.lower() == ".png"
            ):
                destination = ASSET_OUT / info.filename
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(archive.read(info))
            entries.append(
                {
                    "path": info.filename,
                    "size": info.file_size,
                    "sha256": hashlib.sha256(archive.read(info)).hexdigest(),
                }
            )
            if (
                len(name.parts) >= 3
                and name.parts[0] == "animations"
                and name.suffix.lower() == ".png"
            ):
                animations[name.parts[1]].append(info.filename)
    write_json(
        "resource-manifest.json",
        {
            "schemaVersion": 1,
            "source": PACK.relative_to(ROOT).as_posix(),
            "sha256": sha256(PACK),
            "entryCount": len(entries),
            "entries": entries,
            "animations": [
                {
                    "id": key,
                    "frames": len(value),
                    "paths": value,
                    "provenance": PACK.relative_to(ROOT).as_posix(),
                }
                for key, value in sorted(animations.items())
            ],
        },
    )


def parse_screens() -> None:
    text = DEMO_DATA.read_text(encoding="utf-8")
    apps = [
        {
            "id": match.group(1),
            "name": match.group(2),
            "icon": match.group(3),
            "source": DEMO_DATA.relative_to(ROOT).as_posix(),
        }
        for match in re.finditer(
            r'\{ id: "([^"]+)", name: "([^"]+)", icon: "([^"]+)" \}', text
        )
    ]
    qml_apps = sorted(path.name for path in QML_APPS.iterdir() if path.is_dir())
    write_json(
        "screen-inventory.json",
        {
            "schemaVersion": 1,
            "sources": [
                DEMO_DATA.relative_to(ROOT).as_posix(),
                QML_APPS.relative_to(ROOT).as_posix(),
            ],
            "applications": apps,
            "qmlDirectories": qml_apps,
            "androidTabs": [
                "status",
                "health",
                "assistant",
                "diagnostics",
                "recovery",
                "more",
            ],
        },
    )


def parse_animation_manifests() -> None:
    """Scan MISSASI/assets/manifests/ and produce an auto-discovered animation index."""
    scenes = []
    if MANIFESTS.is_dir():
        for path in sorted(MANIFESTS.glob("*.json")):
            if path.name == "ANIMATION_INDEX.json":
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                scenes.append(
                    {
                        "scene_id": data.get("scene_id"),
                        "character_id": data.get("character_id"),
                        "costume_id": data.get("costume_id"),
                        "screen": data.get("screen"),
                        "event": data.get("event"),
                        "frame_count": data.get("frame_count"),
                        "timing": data.get("timing"),
                        "loop": data.get("loop"),
                        "dimensions": data.get("dimensions"),
                        "reduced_motion_alternative": data.get(
                            "reduced_motion_alternative"
                        ),
                        "approval_status": data.get("approval_status"),
                        "source_provenance": data.get("source_provenance"),
                        "licensing": data.get("licensing"),
                        "resource_version": data.get("resource_version"),
                    }
                )
            except (json.JSONDecodeError, OSError):
                continue
    write_json(
        "animation-index.json",
        {
            "schema_version": 1,
            "source": MANIFESTS.relative_to(ROOT).as_posix(),
            "auto_discovery": True,
            "total_scenes": len(scenes),
            "scenes": scenes,
        },
    )


def build_manifest() -> None:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        commit, branch = "unavailable", "unavailable"
    simulator_version = json.loads(
        (ROOT / "simulator" / "package.json").read_text(encoding="utf-8")
    )["version"]
    try:
        build_timestamp = subprocess.check_output(
            ["git", "show", "-s", "--format=%cI", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        build_timestamp = "unavailable"
    write_json(
        "build-manifest.json",
        {
            "schemaVersion": 1,
            "repository": "smokydastona/MISSASI",
            "commit": commit,
            "branch": branch,
            "simulatorVersion": simulator_version,
            "buildTimestamp": build_timestamp,
            "resourcePackHash": sha256(PACK),
            "themeSchemaVersion": 1,
            "evidenceRegisterHash": sha256(REGISTER),
            "sources": [
                "MISSASI/ui/themes/builtin",
                "MISSASI/ui/resource-packs/missasi-default.zip",
                "validation/register.toml",
                "missasi/godwit/hmi/qml/DemoData.js",
            ],
        },
    )


def main() -> int:
    character_pipeline = ROOT / "MISSASI" / "tools" / "character_asset_pipeline.py"
    if character_pipeline.is_file():
        subprocess.run(
            [sys.executable, str(character_pipeline)],
            cwd=ROOT,
            check=True,
        )
    parse_themes()
    parse_evidence()
    parse_resources()
    parse_screens()
    parse_animation_manifests()
    build_manifest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
