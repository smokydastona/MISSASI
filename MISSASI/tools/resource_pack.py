"""Build the deterministic default MISSASI PNG resource pack."""

from __future__ import annotations

import argparse
import math
import struct
import tempfile
import zlib
from itertools import pairwise
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

WIDTH = 64
HEIGHT = 64
BG = (16, 24, 32, 255)
SURFACE = (22, 32, 42, 255)
ACTIVE = (37, 53, 66, 255)
BORDER = (83, 103, 117, 255)
ACCENT = (155, 213, 255, 255)
WARNING = (255, 191, 105, 255)
ATTENTION = (255, 209, 102, 255)
SUCCESS = (142, 227, 161, 255)
TEXT = (238, 244, 247, 255)

ELEMENTS: dict[str, tuple[int, int, str]] = {
    "brand-mark": (256, 96, "brand"),
    "header": (960, 128, "header"),
    "footer": (960, 72, "footer"),
    "status-banner": (960, 80, "status"),
    "screen-main": (960, 540, "screen"),
    "screen-camera": (960, 540, "screen"),
    "screen-media": (960, 540, "screen"),
    "screen-system": (960, 540, "screen"),
    "screen-vehicle": (960, 540, "screen"),
    "screen-assistant": (960, 540, "screen"),
    "screen-diagnostics": (960, 540, "screen"),
    "capability-card": (320, 180, "card"),
    "preview-frame": (640, 360, "preview"),
    "navigation-bar": (960, 96, "nav"),
    "tab": (160, 96, "tab"),
    "tab-active": (160, 96, "tab-active"),
    "tab-focus": (160, 96, "tab-focus"),
    "button": (192, 64, "button"),
    "link": (192, 48, "link"),
    "panel": (640, 360, "panel"),
    "divider": (640, 8, "divider"),
    "state-blocked": (256, 64, "blocked"),
    "state-unsupported": (256, 64, "blocked"),
    "state-not-verified": (256, 64, "attention"),
    "state-available": (256, 64, "success"),
    "icon-main": (64, 64, "icon-main"),
    "icon-camera": (64, 64, "icon-camera"),
    "icon-media": (64, 64, "icon-media"),
    "icon-system": (64, 64, "icon-system"),
    "icon-vehicle": (64, 64, "icon-vehicle"),
    "icon-assistant": (64, 64, "icon-assistant"),
    "icon-diagnostics": (64, 64, "icon-diagnostics"),
}
ANIMATIONS: dict[str, tuple[int, bool, int]] = {
    "status-pulse": (6, True, 8),
    "loading-spinner": (12, True, 12),
    "stale-pulse": (6, True, 8),
    "tab-glow": (6, True, 8),
}


def _chunk(kind: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def png(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    raw = b"".join(
        b"\x00"
        + b"".join(bytes(pixel) for pixel in pixels[row * width : (row + 1) * width])
        for row in range(height)
    )
    header = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        header
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(raw, 9))
        + _chunk(b"IEND", b"")
    )


def canvas(
    width: int, height: int, color: tuple[int, int, int, int] = BG
) -> list[tuple[int, int, int, int]]:
    return [color] * (width * height)


def rect(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    height: int,
    x: int,
    y: int,
    w: int,
    h: int,
    color: tuple[int, int, int, int],
) -> None:
    for yy in range(max(0, y), min(height, y + h)):
        start = yy * width + max(0, x)
        end = yy * width + min(width, x + w)
        pixels[start:end] = [color] * max(0, end - start)


def circle(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    color: tuple[int, int, int, int],
) -> None:
    r2 = radius * radius
    for y in range(max(0, cy - radius), min(height, cy + radius + 1)):
        for x in range(max(0, cx - radius), min(width, cx + radius + 1)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                pixels[y * width + x] = color


def ring(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    height: int,
    cx: int,
    cy: int,
    radius: int,
    thickness: int,
    color: tuple[int, int, int, int],
) -> None:
    outer = radius * radius
    inner = max(0, radius - thickness) ** 2
    for y in range(max(0, cy - radius), min(height, cy + radius + 1)):
        for x in range(max(0, cx - radius), min(width, cx + radius + 1)):
            distance = (x - cx) ** 2 + (y - cy) ** 2
            if inner <= distance <= outer:
                pixels[y * width + x] = color


def piglet(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    height: int,
    cx: int,
    cy: int,
    frame: int,
    mood: str,
) -> None:
    """Draw the shared Miss Sassy silhouette with scene-specific acting."""
    bob = round(math.sin(frame * math.tau / 12) * 2)
    if mood == "loading":
        bob = round(math.sin(frame * math.tau / 12) * 3)
    elif mood == "stale":
        bob = 1
    elif mood == "tab":
        bob = -round(abs(math.sin(frame * math.tau / 12)) * 3)
    elif mood == "status":
        bob = round(math.sin(frame * math.tau / 6) * 2)
    head_y = cy + bob
    body_y = head_y + 17
    skin = (255, 182, 213, 255)
    cheek = (255, 134, 197, 255)
    headphone = (53, 19, 47, 255)
    glow = (146, 113, 232, 255)
    dark = (16, 18, 34, 255)
    circle(pixels, width, height, cx, body_y, 11, skin)
    circle(pixels, width, height, cx, head_y, 16, skin)
    ear_shift = 1 if mood in {"status", "tab"} and frame % 3 == 1 else 0
    circle(pixels, width, height, cx - 14 - ear_shift, head_y - 8, 6, skin)
    circle(pixels, width, height, cx + 14 + ear_shift, head_y - 8, 6, skin)
    ring(pixels, width, height, cx, head_y - 1, 20, 3, headphone)
    ring(pixels, width, height, cx - 17, head_y + 1, 7, 2, glow)
    ring(pixels, width, height, cx + 17, head_y + 1, 7, 2, glow)
    eye_y = head_y - 4
    eye_shift = 1 if mood == "loading" and frame % 4 < 2 else 0
    blink = mood in {"status", "tab"} and frame % 6 == 4
    if not blink:
        circle(pixels, width, height, cx - 6 + eye_shift, eye_y, 2, dark)
        circle(pixels, width, height, cx + 6 + eye_shift, eye_y, 2, dark)
    circle(pixels, width, height, cx - 7, head_y + 4, 3, cheek)
    circle(pixels, width, height, cx + 7, head_y + 4, 3, cheek)
    circle(pixels, width, height, cx, head_y + 5, 5, cheek)
    circle(pixels, width, height, cx - 2, head_y + 5, 1, dark)
    circle(pixels, width, height, cx + 2, head_y + 5, 1, dark)
    hoof_shift = 3 if mood == "loading" and frame % 6 < 3 else -3
    circle(pixels, width, height, cx - 10 + hoof_shift, body_y + 8, 4, skin)
    circle(pixels, width, height, cx + 10 - hoof_shift, body_y + 8, 4, skin)


def validate_decoded_animation(
    frames: list[tuple[int, int, bytes]],
    *,
    min_changed_pixels: int = 1,
    character_region: tuple[int, int, int, int] | None = None,
) -> None:
    """Validate decoded RGBA frames, not compressed-file identity."""
    if len(frames) < 2:
        raise ValueError("animation must contain at least two frames")
    dimensions = {(width, height) for width, height, _ in frames}
    if len(dimensions) != 1:
        raise ValueError("animation frames must have identical dimensions")
    width, height = frames[0][0], frames[0][1]
    expected_size = width * height * 4
    if any(len(payload) != expected_size for _, _, payload in frames):
        raise ValueError("animation frames must be RGBA8 pixel buffers")
    if any(previous == current for previous, current in pairwise(frames)):
        raise ValueError("animation contains an exact duplicate consecutive frame")
    x0, y0, x1, y1 = character_region or (0, 0, width, height)
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError("character region is outside the frame")
    changed = []
    for (_, _, previous), (_, _, current) in pairwise(frames):
        count = 0
        for y in range(y0, y1):
            row = y * width * 4
            for x in range(x0, x1):
                offset = row + x * 4
                if previous[offset : offset + 4] != current[offset : offset + 4]:
                    count += 1
        changed.append(count)
    if min(changed) < min_changed_pixels:
        raise ValueError("animation has a consecutive frame without meaningful motion")


def draw(width: int, height: int, kind: str, frame: int = 0) -> bytes:
    pixels = canvas(width, height)
    if kind in {"header", "footer", "nav", "panel", "screen"}:
        rect(pixels, width, height, 0, 0, width, height, SURFACE)
        rect(pixels, width, height, 0, 0, width, max(2, height // 32), BORDER)
    elif kind in {"card", "preview", "button", "tab", "tab-active", "tab-focus"}:
        rect(pixels, width, height, 0, 0, width, height, SURFACE)
        rect(
            pixels, width, height, 0, 0, width, 3, ACCENT if kind != "card" else BORDER
        )
        rect(pixels, width, height, 0, height - 3, width, 3, BORDER)
    elif kind in {"status", "status-pulse"}:
        rect(pixels, width, height, 0, 0, width, height, ACTIVE)
        ring(pixels, width, height, 24, height // 2, 16, 4, WARNING)
        ring(pixels, width, height, 24, height // 2, 18 + frame % 3, 2, WARNING)
        piglet(pixels, width, height, width - 24, height // 2 - 7, frame, "status")
    elif kind == "loading-spinner":
        rect(pixels, width, height, 0, 0, width, height, ACTIVE)
        cx, cy = width // 2, height // 2
        ring(pixels, width, height, cx, cy, 18, 4, ACCENT)
        angle = (frame / 12) * math.tau
        circle(
            pixels,
            width,
            height,
            round(cx + math.cos(angle) * 18),
            round(cy + math.sin(angle) * 18),
            5,
            TEXT,
        )
        piglet(pixels, width, height, cx, height // 2 + 3, frame, "loading")
    elif kind == "stale-pulse":
        rect(pixels, width, height, 0, 0, width, height, ACTIVE)
        radius = 14 + (frame % 3) * 4
        ring(pixels, width, height, width // 2, height // 2, radius, 3, ATTENTION)
        if frame % 2 == 0:
            circle(pixels, width, height, width // 2, height // 2, 5, ATTENTION)
        piglet(pixels, width, height, width // 2, height // 2 - 9, frame, "stale")
    elif kind == "tab-glow":
        rect(pixels, width, height, 0, 0, width, height, SURFACE)
        glow = 2 + frame % 4
        rect(pixels, width, height, 0, 0, width, glow, ACCENT)
        rect(pixels, width, height, 0, height - 3, width, 3, BORDER)
        piglet(pixels, width, height, width // 2, height // 2 - 7, frame, "tab")
    elif kind == "divider":
        rect(pixels, width, height, 0, 0, width, height, BORDER)
    elif kind == "brand":
        rect(pixels, width, height, 0, 0, width, height, BG)
        ring(pixels, width, height, height // 2, height // 2, height // 3, 5, ACCENT)
        circle(pixels, width, height, height // 2, height // 2, height // 8, SUCCESS)
    elif kind in {"blocked", "attention", "success"}:
        color = (
            WARNING
            if kind == "blocked"
            else ATTENTION
            if kind == "attention"
            else SUCCESS
        )
        rect(pixels, width, height, 0, 0, width, height, color)
        rect(pixels, width, height, 4, 4, width - 8, height - 8, BG)
        circle(pixels, width, height, 24, height // 2, 12, color)
    elif kind == "link":
        rect(pixels, width, height, 0, height - 5, width, 3, ACCENT)
    elif kind.startswith("icon-"):
        circle(pixels, width, height, width // 2, height // 2, 24, ACCENT)
        if kind == "icon-camera":
            rect(pixels, width, height, 18, 24, 28, 18, BG)
            circle(pixels, width, height, 32, 33, 7, ACCENT)
        elif kind == "icon-media":
            rect(pixels, width, height, 19, 20, 26, 25, BG)
            circle(pixels, width, height, 32, 32, 8, ACCENT)
        elif kind == "icon-system":
            ring(pixels, width, height, 32, 32, 12, 4, BG)
        elif kind == "icon-vehicle":
            rect(pixels, width, height, 16, 30, 32, 12, BG)
            circle(pixels, width, height, 22, 44, 5, BG)
            circle(pixels, width, height, 42, 44, 5, BG)
        elif kind == "icon-assistant":
            circle(pixels, width, height, 32, 32, 10, BG)
            ring(pixels, width, height, 32, 32, 20, 3, BG)
        elif kind == "icon-diagnostics":
            rect(pixels, width, height, 16, 14, 32, 36, BG)
            rect(pixels, width, height, 24, 22, 16, 4, ACCENT)
            rect(pixels, width, height, 24, 30, 16, 4, ACCENT)
            rect(pixels, width, height, 24, 38, 16, 4, ACCENT)
        else:
            rect(pixels, width, height, 20, 20, 24, 24, BG)
    else:
        rect(pixels, width, height, 0, 0, width, height, SURFACE)
    return png(width, height, pixels)


def manifest() -> str:
    lines = [
        "schema_version = 1",
        'id = "missasi-default"',
        'name = "MISSASI Default PNG Resource Pack"',
        'version = "1.0.0"',
        'author = "MISSASI"',
        'license = "MIT"',
        "",
        "[pack]",
        'description = "Complete visual dashboard skin with PNG elements and animation frames."',
        'text_policy = "Semantic labels remain HTML for accessibility; visual surfaces are replaceable PNG assets."',
        "",
    ]
    for name, (width, height, _) in ELEMENTS.items():
        lines.extend(
            [
                f'[elements."{name}"]',
                f'path = "elements/{name}.png"',
                f"width = {width}",
                f"height = {height}",
                'format = "png"',
                "",
            ]
        )
    for name, (count, loop, fps) in ANIMATIONS.items():
        lines.extend(
            [
                f'[animations."{name}"]',
                f"loop = {str(loop).lower()}",
                f"fps = {fps}",
                f"width = {WIDTH}",
                f"height = {HEIGHT}",
                "subject_region = [8, 8, 56, 60]",
                'motion_policy = "subject-aware-foundation"',
                'format = "png-sequence"',
                "frames = [",
                *[
                    f'  "animations/{name}/frame-{index:02d}.png",'
                    for index in range(count)
                ],
                "]",
                "",
            ]
        )
    return "\n".join(lines)


def build(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / "elements").mkdir()
        for name, (width, height, kind) in ELEMENTS.items():
            (root / "elements" / f"{name}.png").write_bytes(draw(width, height, kind))
        for name, (count, _, _) in ANIMATIONS.items():
            directory = root / "animations" / name
            directory.mkdir(parents=True)
            for frame in range(count):
                directory.joinpath(f"frame-{frame:02d}.png").write_bytes(
                    draw(WIDTH, HEIGHT, name, frame)
                )
        (root / "manifest.toml").write_text(manifest(), encoding="utf-8")
        (root / "README.md").write_text(
            "# MISSASI Default PNG Resource Pack\n\n"
            "Replace any PNG while preserving the manifest path and dimensions.\n"
            "Animation frames are ordered lexically and played at the manifest FPS.\n"
            "Keep semantic text in the dashboard HTML for accessibility.\n",
            encoding="utf-8",
        )
        with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    info = ZipInfo(
                        path.relative_to(root).as_posix(),
                        date_time=(1980, 1, 1, 0, 0, 0),
                    )
                    info.compress_type = ZIP_DEFLATED
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    archive.writestr(
                        info,
                        path.read_bytes(),
                        compress_type=ZIP_DEFLATED,
                        compresslevel=9,
                    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build(args.output)


if __name__ == "__main__":
    main()
