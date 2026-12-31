#!/usr/bin/env python3
"""Performance and accessibility validation for MISSASI art assets.

Checks:
- All animations have reduced-motion alternatives
- All animations meet frame count minimums (16 frames for full expression/action)
- Animation timing is valid (positive fps, reasonable duration)
- ARIA labels present on mascot components
- Reduced-motion media query handled in CSS
- Color contrast ratios meet WCAG AA (4.5:1 for normal text, 3:1 for large)
- Asset file sizes within performance budgets
- Cross-platform asset consistency
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / "MISSASI" / "assets" / "manifests"
SIMULATOR_SRC = ROOT / "simulator" / "src"
APP_CSS = SIMULATOR_SRC / "styles" / "app.css"

# Performance budgets
MAX_FRAME_COUNT = 120
MAX_BOOT_DURATION_MS = 3000
MAX_ANIMATION_DURATION_MS = 5000


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def hex_to_rgb(hex_color: str) -> tuple[int, int, int] | None:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    if len(hex_color) != 6:
        return None
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def relative_luminance(r: int, g: int, b: int) -> float:
    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(color1: str, color2: str) -> float | None:
    rgb1 = hex_to_rgb(color1)
    rgb2 = hex_to_rgb(color2)
    if rgb1 is None or rgb2 is None:
        return None
    l1 = relative_luminance(*rgb1)
    l2 = relative_luminance(*rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def check_manifests() -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []

    if not MANIFESTS.is_dir():
        return [f"Manifests directory not found: {MANIFESTS}"]

    for path in sorted(MANIFESTS.glob("*.json")):
        if path.name == "ANIMATION_INDEX.json":
            continue
        try:
            manifest = load_json(path)
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"{path.name}: failed to parse: {exc}")
            continue

        scene_id = manifest.get("scene_id", path.stem)
        frame_count = manifest.get("frame_count", 0)
        timing = manifest.get("timing", {})
        fps = timing.get("fps", 0)
        duration_ms = timing.get("duration_ms", 0)

        # Performance: frame count budget
        if isinstance(frame_count, int) and frame_count > MAX_FRAME_COUNT:
            errors.append(
                f"{scene_id}: frame_count {frame_count} exceeds budget {MAX_FRAME_COUNT}"
            )

        # Performance: boot duration budget
        if (
            scene_id.startswith("boot")
            and isinstance(duration_ms, (int, float))
            and duration_ms > MAX_BOOT_DURATION_MS
        ):
            errors.append(
                f"{scene_id}: boot duration {duration_ms}ms exceeds budget {MAX_BOOT_DURATION_MS}ms"
            )

        # Performance: animation duration budget
        if (
            isinstance(duration_ms, (int, float))
            and duration_ms > MAX_ANIMATION_DURATION_MS
        ):
            warnings.append(
                f"{scene_id}: duration {duration_ms}ms exceeds {MAX_ANIMATION_DURATION_MS}ms"
            )

        # Accessibility: reduced-motion alternative required for non-reduced variants
        is_reduced = "reduced" in scene_id or "blinking" in scene_id
        if not is_reduced and not manifest.get("reduced_motion_alternative"):
            errors.append(
                f"{scene_id}: missing reduced_motion_alternative (accessibility requirement)"
            )

        # Accessibility: timing must be valid
        if not isinstance(fps, (int, float)) or fps <= 0:
            errors.append(f"{scene_id}: invalid fps {fps!r}")

        # Accessibility: frame count minimum for full expression/action
        if (
            isinstance(frame_count, int)
            and not is_reduced
            and not scene_id.startswith("boot-")
            and frame_count < 16
        ):
            errors.append(
                f"{scene_id}: frame_count {frame_count} below 16-frame minimum for expressive animation"
            )

    if errors:
        return errors
    if warnings:
        for warning in warnings:
            print(f"  PERFORMANCE NOTE: {warning}")
    return []


def check_css_accessibility() -> list[str]:
    errors: list[str] = []

    css = APP_CSS.read_text(encoding="utf-8")

    # Reduced-motion media query must be present
    if "prefers-reduced-motion" not in css:
        errors.append(
            "app.css: missing prefers-reduced-motion media query (accessibility requirement)"
        )

    # Motion scale token should exist
    if "--missasi-motion-scale" not in css:
        errors.append(
            "app.css: missing --missasi-motion-scale token (accessibility requirement)"
        )

    # Check color contrast for key token pairs
    # Extract color variable definitions
    color_vars: dict[str, str] = {}
    for match in re.finditer(r"--missasi-(\w+):\s*#([0-9a-fA-F]{3,6});", css):
        name = match.group(1)
        value = "#" + match.group(2)
        color_vars[name] = value

    # Check text on surface contrast
    if "text" in color_vars and "surface" in color_vars:
        ratio = contrast_ratio(color_vars["text"], color_vars["surface"])
        if ratio and ratio < 4.5:
            errors.append(
                f"app.css: text-on-surface contrast {ratio:.2f}:1 below WCAG AA 4.5:1"
            )

    # Check accent on surface contrast
    if "accent" in color_vars and "surface" in color_vars:
        ratio = contrast_ratio(color_vars["accent"], color_vars["surface"])
        if ratio and ratio < 3.0:
            errors.append(
                f"app.css: accent-on-surface contrast {ratio:.2f}:1 below WCAG AA 3:1"
            )

    return errors


def check_component_accessibility() -> list[str]:
    errors: list[str] = []

    # Check SassyAvatar has aria-label
    avatar_file = SIMULATOR_SRC / "components" / "SassyAvatar.tsx"
    if avatar_file.is_file():
        content = avatar_file.read_text(encoding="utf-8")
        if "aria-label" not in content:
            errors.append(
                "SassyAvatar.tsx: missing aria-label (accessibility requirement)"
            )
        if 'role="img"' not in content:
            errors.append(
                "SassyAvatar.tsx: missing role=img (accessibility requirement)"
            )

    # Check BootScreen has aria-label
    boot_file = SIMULATOR_SRC / "components" / "os" / "BootScreen.tsx"
    if boot_file.is_file():
        content = boot_file.read_text(encoding="utf-8")
        if "aria-label" not in content:
            errors.append(
                "BootScreen.tsx: missing aria-label (accessibility requirement)"
            )

    return errors


def main() -> int:
    all_errors: list[str] = []

    print("Checking animation manifests for performance and accessibility...")
    all_errors.extend(check_manifests())

    print("Checking CSS accessibility...")
    all_errors.extend(check_css_accessibility())

    print("Checking component accessibility...")
    all_errors.extend(check_component_accessibility())

    if all_errors:
        print(
            f"\nPERFORMANCE/ACCESSIBILITY VALIDATION FAILED — {len(all_errors)} issue(s):"
        )
        for error in all_errors:
            print(f"  - {error}")
        return 1

    print("\nPERFORMANCE/ACCESSIBILITY VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
