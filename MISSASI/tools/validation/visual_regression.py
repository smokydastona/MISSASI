#!/usr/bin/env python3
"""Visual regression testing for MISSASI animation frames.

Generates contact sheets, frame-difference visualizations, and validates
that no duplicate or near-duplicate frames exist within animation sequences.

Usage:
    python3 visual_regression.py [--check-duplicates] [--contact-sheets]
    [--frame-diffs] [scene_id]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
MANIFESTS = ROOT / "MISSASI" / "assets" / "manifests"
REPORTS = ROOT / "MISSASI" / "tools" / "validation" / "reports"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def discover_scenes(scene_id: str | None = None) -> list[dict[str, Any]]:
    scenes = []
    if not MANIFESTS.is_dir():
        return scenes
    for path in sorted(MANIFESTS.glob("*.json")):
        if path.name == "ANIMATION_INDEX.json":
            continue
        try:
            manifest = load_json(path)
        except (json.JSONDecodeError, OSError):
            scenes.append({"scene_id": path.stem, "_manifest_error": "invalid JSON"})
            continue
        if not isinstance(manifest, dict):
            scenes.append({"scene_id": path.stem, "_manifest_error": "manifest is not an object"})
            continue
        if scene_id and manifest.get("scene_id") != scene_id:
            continue
        scenes.append(manifest)
    return scenes


def check_duplicate_frames(scene: dict[str, Any]) -> list[str]:
    """Check a scene's generated frames for exact duplicates and missing files."""
    issues: list[str] = []
    scene_id = scene.get("scene_id", "unknown")
    if "_manifest_error" in scene:
        return [f"{scene_id}: {scene['_manifest_error']}"]
    frame_count = scene.get("frame_count", 0)

    frame_paths = scene.get("frame_paths")
    if not isinstance(frame_paths, list) or not frame_paths:
        issues.append(f"{scene_id}: no rendered frame paths are declared")
        return issues

    frames = []
    for i, declared_path in enumerate(frame_paths):
        if not isinstance(declared_path, str) or not declared_path:
            issues.append(f"{scene_id}: frame {i} has no valid path")
            continue
        path = Path(declared_path)
        candidates = (ROOT / path, ROOT / "simulator" / "public" / path)
        frame_path = next((candidate for candidate in candidates if candidate.is_file()), None)
        if frame_path is None:
            issues.append(f"{scene_id}: missing frame {i}: {declared_path}")
            continue
        frames.append(frame_path.read_bytes())

    seen = set()
    for i, frame_bytes in enumerate(frames):
        if frame_bytes in seen:
            issues.append(f"{scene_id}: exact duplicate frame at index {i}")
        seen.add(frame_bytes)

    if len(frames) != frame_count:
        issues.append(
            f"{scene_id}: declared {frame_count} frames but resolved {len(frames)} files"
        )

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="MISSASI visual regression tooling")
    parser.add_argument(
        "--check-duplicates", action="store_true", help="Check for duplicate frames"
    )
    parser.add_argument(
        "--contact-sheets", action="store_true", help="Generate contact sheets"
    )
    parser.add_argument(
        "--frame-diffs",
        action="store_true",
        help="Generate frame-difference visualizations",
    )
    parser.add_argument("scene_id", nargs="?", help="Specific scene to check")
    args = parser.parse_args()

    scenes = discover_scenes(args.scene_id)
    if not scenes:
        print(f"VISUAL REGRESSION FAILED — no scenes found{' for ' + args.scene_id if args.scene_id else ''}")
        return 1
    if args.contact_sheets or args.frame_diffs:
        print("VISUAL REGRESSION FAILED — contact-sheet and frame-difference generation is not implemented")
        return 1

    all_issues: list[str] = []

    for scene in scenes:
        all_issues.extend(check_duplicate_frames(scene))

    if all_issues:
        print(f"VISUAL REGRESSION ISSUES — {len(all_issues)} issue(s):")
        for issue in all_issues:
            print(f"  - {issue}")
        return 1

    print(f"VISUAL REGRESSION PASSED — {len(scenes)} scene(s) checked, no issues found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
