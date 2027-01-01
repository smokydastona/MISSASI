#!/usr/bin/env python3
"""Fail-closed validation for canonical MISSASI animation manifests and assets."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / "MISSASI" / "assets" / "manifests"
GENERATED = ROOT / "simulator" / "public" / "generated" / "assets" / "animations"


def _resolve_asset(path: str, root: Path) -> Path | None:
    """Resolve repository-relative paths without allowing traversal outside root."""
    candidate = Path(path)
    if candidate.is_absolute():
        return None
    for base in (root, root / "simulator" / "public"):
        resolved = (base / candidate).resolve()
        if resolved == root.resolve() or root.resolve() in resolved.parents:
            if resolved.is_file():
                return resolved
    return None


def _valid_png(path: Path) -> tuple[bool, tuple[int, int] | None]:
    """Check PNG chunk CRCs and ensure compressed image data can be decoded."""
    import struct
    import zlib

    try:
        content = path.read_bytes()
        if not content.startswith(b"\x89PNG\r\n\x1a\n"):
            return False, None
        offset = 8
        dimensions: tuple[int, int] | None = None
        compressed = bytearray()
        saw_end = False
        while offset < len(content):
            if offset + 12 > len(content):
                return False, None
            length = struct.unpack(">I", content[offset : offset + 4])[0]
            kind = content[offset + 4 : offset + 8]
            end = offset + 12 + length
            if end > len(content):
                return False, None
            data = content[offset + 8 : offset + 8 + length]
            expected_crc = struct.unpack(">I", content[offset + 8 + length : end])[0]
            if zlib.crc32(kind + data) & 0xFFFFFFFF != expected_crc:
                return False, None
            if kind == b"IHDR":
                if length != 13:
                    return False, None
                width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
                    ">IIBBBBB", data
                )
                if (
                    width <= 0
                    or height <= 0
                    or width > 16384
                    or height > 16384
                    or width * height > 100_000_000
                    or bit_depth != 8
                    or color_type not in (0, 2, 4, 6)
                    or compression != 0
                    or filtering != 0
                    or interlace != 0
                ):
                    return False, None
                dimensions = (width, height)
            elif kind == b"IDAT":
                compressed.extend(data)
            elif kind == b"IEND":
                saw_end = True
                break
            offset = end
        if not saw_end or dimensions is None or not compressed:
            return False, None
        channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
        expected_size = (dimensions[0] * channels + 1) * dimensions[1]
        decoded = zlib.decompress(bytes(compressed))
        if len(decoded) != expected_size:
            return False, None
        return True, dimensions
    except (OSError, ValueError, struct.error, zlib.error):
        return False, None


def _manifest_errors(
    manifest: dict[str, Any],
    root: Path,
    known_scene_ids: set[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    scene_id = manifest.get("scene_id", "unknown")
    if not isinstance(scene_id, str) or not scene_id:
        return ["manifest: scene_id must be a non-empty string"]

    required = ("character_id", "costume_id", "screen", "event", "frame_count", "timing", "loop")
    for field in required:
        if field not in manifest:
            errors.append(f"{scene_id}: missing required field '{field}'")

    frame_count = manifest.get("frame_count")
    if not isinstance(frame_count, int) or isinstance(frame_count, bool) or frame_count <= 0:
        errors.append(f"{scene_id}: frame_count must be a positive integer")
        frame_count = 0

    timing = manifest.get("timing")
    if not isinstance(timing, dict):
        errors.append(f"{scene_id}: timing must be an object")
    else:
        fps = timing.get("fps")
        duration_ms = timing.get("duration_ms")
        if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not math.isfinite(fps) or fps <= 0:
            errors.append(f"{scene_id}: timing.fps must be a positive finite number")
        if not isinstance(duration_ms, (int, float)) or isinstance(duration_ms, bool) or not math.isfinite(duration_ms) or duration_ms <= 0:
            errors.append(f"{scene_id}: timing.duration_ms must be a positive finite number")
        if (
            isinstance(fps, (int, float))
            and not isinstance(fps, bool)
            and isinstance(duration_ms, (int, float))
            and not isinstance(duration_ms, bool)
            and frame_count > 0
            and abs(duration_ms - frame_count * 1000 / fps) > 1
        ):
            errors.append(f"{scene_id}: declared duration does not match frame_count and fps")

    frames = manifest.get("frame_paths")
    rig_reference = manifest.get("rig_reference")
    if "frame_paths" in manifest and frames is not None and not isinstance(frames, list):
        errors.append(f"{scene_id}: frame_paths must be an array")
    has_frames = isinstance(frames, list) and bool(frames)
    has_rig = isinstance(rig_reference, str) and bool(rig_reference)
    if has_frames == has_rig:
        errors.append(f"{scene_id}: provide exactly one non-empty frame_paths list or rig_reference")
    if has_frames:
        if len(frames) != frame_count:
            errors.append(f"{scene_id}: frame_paths has {len(frames)} entries, expected {frame_count}")
        dimensions = manifest.get("dimensions")
        expected_dimensions = (
            (dimensions.get("w"), dimensions.get("h"))
            if isinstance(dimensions, dict)
            else None
        )
        for index, frame_path in enumerate(frames):
            if not isinstance(frame_path, str) or not frame_path:
                errors.append(f"{scene_id}: frame {index} path must be a non-empty string")
                continue
            asset = _resolve_asset(frame_path, root)
            if asset is None:
                errors.append(f"{scene_id}: missing frame asset '{frame_path}'")
                continue
            valid, actual_dimensions = _valid_png(asset)
            if not valid:
                errors.append(f"{scene_id}: frame asset is not a valid decodable PNG '{frame_path}'")
            elif expected_dimensions != actual_dimensions:
                errors.append(
                    f"{scene_id}: frame '{frame_path}' dimensions {actual_dimensions} "
                    f"do not match manifest {expected_dimensions}"
                )

    if has_rig:
        rig_path = _resolve_asset(rig_reference, root)
        if rig_path is None:
            errors.append(f"{scene_id}: missing rig reference '{rig_reference}'")
        else:
            try:
                rig = json.loads(rig_path.read_text(encoding="utf-8"))
                if not isinstance(rig, dict) or not rig:
                    errors.append(f"{scene_id}: rig must be a non-empty JSON object")
                elif not isinstance(rig.get("bones"), list) or not rig["bones"]:
                    errors.append(f"{scene_id}: rig must define a non-empty bones list")
                elif not isinstance(rig.get("animations"), dict) or not rig["animations"]:
                    errors.append(f"{scene_id}: rig must define non-empty animations")
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"{scene_id}: invalid rig JSON: {exc}")

    costume_id = manifest.get("costume_id")
    if isinstance(costume_id, str) and costume_id:
        costume_directory = root / "MISSASI" / "assets" / "master" / "costumes" / costume_id
        artwork = (
            candidate
            for candidate in costume_directory.rglob("*")
            if candidate.is_file()
            and candidate.suffix.lower() in {".png", ".webp", ".svg", ".kra", ".ora", ".ase", ".psd"}
            and candidate.stat().st_size > 0
        ) if costume_directory.is_dir() else iter(())
        if next(artwork, None) is None:
            errors.append(f"{scene_id}: no master artwork exists for costume '{costume_id}'")

    if manifest.get("approval_status") not in {"draft", "approved", "rejected"}:
        errors.append(f"{scene_id}: approval_status must be draft, approved, or rejected")
    if not isinstance(manifest.get("source_provenance"), str) or not manifest["source_provenance"]:
        errors.append(f"{scene_id}: missing source_provenance")
    if not isinstance(manifest.get("licensing"), str) or not manifest["licensing"]:
        errors.append(f"{scene_id}: missing licensing")

    alternative = manifest.get("reduced_motion_alternative")
    if alternative is not None and (
        not isinstance(alternative, str)
        or (known_scene_ids is not None and alternative not in known_scene_ids)
    ):
        errors.append(f"{scene_id}: reduced-motion alternative does not resolve: {alternative!r}")
    return errors


def check_manifest(manifest: dict[str, Any], root: Path = ROOT) -> list[str]:
    """Validate one manifest and the files it claims to provide."""
    return _manifest_errors(manifest, root)


def check_generated_frames(scene_id: str, frame_count: int) -> list[str]:
    """Validate generated frame assets if a generated sequence is explicitly requested."""
    errors: list[str] = []
    if not isinstance(scene_id, str) or not scene_id or Path(scene_id).name != scene_id:
        return ["invalid generated scene identifier"]
    directory = GENERATED / scene_id
    for index in range(frame_count):
        path = directory / f"frame-{index:02d}.png"
        if not path.is_file():
            errors.append(f"{scene_id}: missing generated frame {index:02d}")
        else:
            valid, _ = _valid_png(path)
            if not valid:
                errors.append(f"{scene_id}: generated frame {index:02d} is not a valid PNG")
    return errors


def validate_all(
    manifests_dir: Path = MANIFESTS,
    root: Path = ROOT,
) -> list[str]:
    errors: list[str] = []
    if not manifests_dir.is_dir():
        return [f"Manifests directory not found: {manifests_dir}"]

    manifest_paths = sorted(
        path for path in manifests_dir.glob("*.json") if path.name != "ANIMATION_INDEX.json"
    )
    if not manifest_paths:
        return [f"No animation manifests found in {manifests_dir}"]

    parsed: list[tuple[Path, dict[str, Any]]] = []
    seen: set[str] = set()
    for path in manifest_paths:
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"{path.name}: failed to parse: {exc}")
            continue
        if not isinstance(manifest, dict):
            errors.append(f"{path.name}: manifest must be a JSON object")
            continue
        scene_id = manifest.get("scene_id")
        if isinstance(scene_id, str) and scene_id:
            if scene_id in seen:
                errors.append(f"{path.name}: duplicate scene_id '{scene_id}'")
            seen.add(scene_id)
        parsed.append((path, manifest))

    for _, manifest in parsed:
        errors.extend(_manifest_errors(manifest, root, seen))

    index_path = manifests_dir / "ANIMATION_INDEX.json"
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
        indexed_ids = index.get("scenes") if isinstance(index, dict) else None
        if not isinstance(indexed_ids, list) or not all(isinstance(item, str) for item in indexed_ids):
            errors.append("ANIMATION_INDEX.json: scenes must be an array of scene IDs")
        else:
            manifest_ids = {
                manifest["scene_id"]
                for _, manifest in parsed
                if isinstance(manifest.get("scene_id"), str)
            }
            if len(indexed_ids) != len(set(indexed_ids)):
                errors.append("ANIMATION_INDEX.json: duplicate scene IDs")
            if set(indexed_ids) != manifest_ids or index.get("total_scenes") != len(indexed_ids):
                errors.append(
                    "ANIMATION_INDEX.json: scene IDs or total_scenes are stale "
                    f"(index={len(indexed_ids)}, manifests={len(manifest_ids)})"
                )
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"ANIMATION_INDEX.json: failed to parse: {exc}")

    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        print(f"ANIMATION VALIDATION FAILED — {len(errors)} issue(s):")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("ANIMATION VALIDATION PASSED — every manifest resolves to validated assets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
