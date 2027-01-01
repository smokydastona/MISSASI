#!/usr/bin/env python3
"""Create canonical and runtime character derivatives from the agent candidate.

This is intentionally dependency-free so CI and local builds can reproduce the
selected candidate consistently.  It does not create or claim to establish a
human-approved character design.
"""

from __future__ import annotations

import json
import math
import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "MISSASI" / "assets" / "master" / "character" / "approved" / "MISS_SASSY_SIGNATURE_HEADPHONES_APPROVED.png"
CHARACTER_OUT = ROOT / "simulator" / "public" / "generated" / "assets" / "character" / "miss-sassy"
ANIMATION_OUT = ROOT / "simulator" / "public" / "generated" / "assets" / "animations"


def decode_png(path: Path) -> tuple[int, int, list[int]]:
    content = path.read_bytes()
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"not a PNG: {path}")
    offset = 8
    width = height = channels = 0
    compressed = bytearray()
    while offset < len(content):
        length = struct.unpack(">I", content[offset : offset + 4])[0]
        kind = content[offset + 4 : offset + 8]
        data = content[offset + 8 : offset + 8 + length]
        crc = struct.unpack(">I", content[offset + 8 + length : offset + 12 + length])[0]
        if zlib.crc32(kind + data) & 0xFFFFFFFF != crc:
            raise ValueError(f"PNG CRC mismatch: {path}")
        if kind == b"IHDR":
            width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
                ">IIBBBBB", data
            )
            if bit_depth != 8 or interlace != 0 or compression != 0 or filtering != 0:
                raise ValueError(f"unsupported PNG encoding: {path}")
            channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
        elif kind == b"IDAT":
            compressed.extend(data)
        elif kind == b"IEND":
            break
        offset += length + 12

    raw = zlib.decompress(bytes(compressed))
    stride = width * channels
    previous = bytearray(stride)
    pixels: list[int] = []
    offset = 0
    for _ in range(height):
        filter_type = raw[offset]
        offset += 1
        current_row = bytearray(raw[offset : offset + stride])
        offset += stride
        reconstructed = bytearray(stride)
        for index, value in enumerate(current_row):
            left = reconstructed[index - channels] if index >= channels else 0
            up = previous[index]
            upper_left = previous[index - channels] if index >= channels else 0
            if filter_type == 0:
                result = value
            elif filter_type == 1:
                result = value + left
            elif filter_type == 2:
                result = value + up
            elif filter_type == 3:
                result = value + (left + up) // 2
            elif filter_type == 4:
                predictor = left + up - upper_left
                p_left = abs(predictor - left)
                p_up = abs(predictor - up)
                p_upper_left = abs(predictor - upper_left)
                choice = left if p_left <= p_up and p_left <= p_upper_left else (
                    up if p_up <= p_upper_left else upper_left
                )
                result = value + choice
            else:
                raise ValueError(f"unsupported PNG filter: {filter_type}")
            reconstructed[index] = result & 0xFF
        previous = reconstructed
        pixels.extend(reconstructed)

    rgba: list[int] = []
    for index in range(0, len(pixels), channels):
        if channels == 4:
            rgba.extend(pixels[index : index + 4])
        elif channels == 3:
            rgba.extend((*pixels[index : index + 3], 255))
        elif channels == 2:
            rgba.extend((pixels[index], pixels[index], pixels[index], pixels[index + 1]))
        else:
            grey = pixels[index]
            rgba.extend((grey, grey, grey, 255))
    return width, height, rgba


def encode_png(width: int, height: int, rgba: list[int]) -> bytes:
    scanlines = bytearray()
    for y in range(height):
        scanlines.append(0)
        start = y * width * 4
        scanlines.extend(rgba[start : start + width * 4])

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(scanlines), 9))
        + chunk(b"IEND", b"")
    )


def sample_nearest(
    source: tuple[int, int, list[int]],
    x: float,
    y: float,
) -> tuple[int, int, int, int]:
    width, height, rgba = source
    sx = max(0, min(width - 1, int(round(x))))
    sy = max(0, min(height - 1, int(round(y))))
    offset = (sy * width + sx) * 4
    return tuple(rgba[offset : offset + 4])  # type: ignore[return-value]


def resize_nearest(source: tuple[int, int, list[int]], width: int, height: int) -> tuple[int, int, list[int]]:
    source_width, source_height, _ = source
    rgba: list[int] = []
    for y in range(height):
        sy = y * source_height / height
        for x in range(width):
            sx = x * source_width / width
            rgba.extend(sample_nearest(source, sx, sy))
    return width, height, rgba


def composite_transform(
    source: tuple[int, int, list[int]],
    canvas_width: int,
    canvas_height: int,
    scale: float,
    angle_degrees: float,
    translate_x: int,
    translate_y: int,
) -> tuple[int, int, list[int]]:
    source_width, source_height, _ = source
    output = [0] * (canvas_width * canvas_height * 4)
    angle = math.radians(angle_degrees)
    cos = math.cos(angle)
    sin = math.sin(angle)
    center_x = canvas_width / 2
    center_y = canvas_height * 0.52
    for out_y in range(canvas_height):
        for out_x in range(canvas_width):
            dx = (out_x - center_x - translate_x) / scale
            dy = (out_y - center_y - translate_y) / scale
            src_x = cos * dx + sin * dy + source_width / 2
            src_y = -sin * dx + cos * dy + source_height / 2
            if 0 <= src_x < source_width and 0 <= src_y < source_height:
                red, green, blue, alpha = sample_nearest(source, src_x, src_y)
                if alpha:
                    offset = (out_y * canvas_width + out_x) * 4
                    output[offset : offset + 4] = (red, green, blue, alpha)
    return canvas_width, canvas_height, output


def write_asset(path: Path, width: int, height: int, rgba: list[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode_png(width, height, rgba))


def draw_closed_eye_frames(
    frame: tuple[int, int, list[int]],
    should_blink: bool,
) -> tuple[int, int, list[int]]:
    if not should_blink:
        return frame
    width, height, rgba = frame
    # The candidate's upper face occupies the upper third of the portrait.
    # Close both visible eyes with a short controlled line and surrounding skin
    # bridge rather than replacing the entire face.
    for center_x in (207, 319):
        center_y = 205
        for dy in range(-5, 6):
            curve = int(round(3 * (1 - dy * dy / 36)))
            y = center_y + dy - curve
            for dx in range(-17, 18):
                x = center_x + dx
                if 0 <= x < width and 0 <= y < height:
                    offset = (y * width + x) * 4
                    rgba[offset : offset + 4] = (0x35, 0x1B, 0x39, 255)
    return width, height, rgba


def sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if not CANDIDATE.is_file():
        raise FileNotFoundError(
            "Canonical candidate not present at repository .copilot-character-candidate.png"
        )
    source = decode_png(CANDIDATE)
    master = resize_nearest(source, 2048, 3072)
    runtime = resize_nearest(source, 512, 768)

    CHARACTER_OUT.mkdir(parents=True, exist_ok=True)
    master_path = CHARACTER_OUT / "miss-sassy-headphones-master.png"
    runtime_path = CHARACTER_OUT / "miss-sassy-headphones-512.png"
    write_asset(master_path, *master)
    write_asset(runtime_path, *runtime)

    sequence_specs = {
        "lifecycle-idle": ("idle", 16),
        "lifecycle-breathing": ("breathing", 16),
        "lifecycle-blinking": ("blinking", 16),
        "screen-media-dj": ("listening", 16),
        "boot-warm-short": ("warm", 16),
    }
    for scene_id, (mode, frame_count) in sequence_specs.items():
        scene_dir = ANIMATION_OUT / scene_id
        scene_dir.mkdir(parents=True, exist_ok=True)
        for index in range(frame_count):
            phase = 2 * math.pi * index / frame_count
            if mode == "idle":
                scale = 1.00 + 0.012 * (index / 15)
                angle = -1.2 + (2.4 * index / 15)
                tx = int(round(-4 + (8 * index / 15)))
                ty = int(round(-5 + (10 * index / 15)))
            elif mode == "breathing":
                scale = 1.00 + 0.018 * math.sin(phase)
                angle = 0.20 * math.sin(phase)
                tx = int(round(2 * math.sin(phase / 2)))
                ty = int(round(-4 * math.sin(phase)))
            elif mode == "blinking":
                hold = 0.0 if 4 <= index <= 6 else 1.0
                scale = 1.00 + 0.004 * math.sin(2 * math.pi * index / frame_count)
                angle = -0.5 + (1.0 * index / 15)
                tx = int(round(-2 + (4 * index / 15)))
                ty = int(round(-2 + (4 * index / 15)))
                should_blink = hold == 0.0
            elif mode == "listening":
                scale = 1.00 + 0.012 * (index / 15)
                angle = -3.0 + (6.0 * index / 15)
                tx = int(round(-6 + (12 * index / 15)))
                ty = int(round(-4 + (8 * index / 15)))
            else:
                scale = 1.00 + 0.018 * (index / 15)
                angle = -2.0 + (4.0 * index / 15)
                tx = int(round(-6 + (12 * index / 15)))
                ty = int(round(-10 + (20 * index / 15)))
            frame = composite_transform(runtime, 512, 768, scale, angle, tx, ty)
            if mode == "blinking":
                frame = draw_closed_eye_frames(frame, should_blink)
            write_asset(scene_dir / f"frame-{index:02d}.png", *frame)

    reduced_dir = ANIMATION_OUT / "boot-reduced-motion"
    reduced_dir.mkdir(parents=True, exist_ok=True)
    write_asset(reduced_dir / "frame-00.png", *runtime)

    package = {
        "character_id": "miss-sassy",
        "reference_version": "approved-1",
        "approval_status": "owner-approved",
        "human_approved": True,
        "source_provenance": str(CANDIDATE.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": sha256(CANDIDATE),
        "licensing": "MISSASI-original-owner-approved",
        "palette": {
            "piglet-light": "#FFD7E8",
            "piglet-base": "#FFC8DD",
            "piglet-deep": "#EF83B8",
            "piglet-dark": "#B84F87",
            "snout-light": "#FFE8F0",
            "snout-base": "#FFD7E8",
            "snout-deep": "#EFB8C8",
            "ink": "#351B39",
            "highlight-white": "#FFFFFF",
            "headphone-accent": "#FF94D3",
            "headphone-base": "#FFB6D9",
            "headphone-deep": "#EF83B8",
        },
        "master": {
            "path": str(master_path.relative_to(ROOT)).replace("\\", "/"),
            "width": 2048,
            "height": 3072,
            "sha256": sha256(master_path),
        },
        "runtime": {
            "path": str(runtime_path.relative_to(ROOT)).replace("\\", "/"),
            "width": 512,
            "height": 768,
            "sha256": sha256(runtime_path),
        },
        "limitation": "Human-approved master is established. Local layered-art, functional rig, and remaining costume production tools remain unavailable.",
    }
    (CHARACTER_OUT / "reference-package.json").write_text(
        json.dumps(package, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(
        f"Created provisional master {master_path} "
        f"and {sum(1 for _ in ANIMATION_OUT.rglob('frame-*.png'))} frame assets"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
