"""Strict TOML theme loader and CSS token generator for the MISSASI dashboard."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any

THEME_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
COLOR = re.compile(r"#[0-9a-fA-F]{3,4}$|#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?$")
SAFE_FONTS = {
    "system-ui, sans-serif",
    "Arial, sans-serif",
    "Verdana, sans-serif",
    "monospace",
}
COLOR_KEYS = (
    "surface",
    "surface_raised",
    "surface_active",
    "text",
    "text_muted",
    "border",
    "accent",
    "warning",
    "attention",
    "success",
    "link",
    "focus",
)
DEFAULTS: dict[str, object] = {
    "surface": "#101820",
    "surface_raised": "#16202a",
    "surface_active": "#253542",
    "text": "#eef4f7",
    "text_muted": "#b7c8d1",
    "border": "#536775",
    "accent": "#9bd5ff",
    "warning": "#ffbf69",
    "attention": "#ffd166",
    "success": "#8ee3a1",
    "link": "#9bd5ff",
    "focus": "#9bd5ff",
    "font_family": "system-ui, sans-serif",
    "base_size_px": 18,
    "line_height": 1.5,
    "radius_rem": 0.75,
    "border_width_px": 1,
    "page_rem": 1,
    "gap_rem": 0.75,
    "card_padding_rem": 1,
    "surface_glass": "#242940cc",
    "accent_soft": "#ff86c544",
    "glow_opacity": 0.28,
    "blur_px": 18,
    "shadow_opacity": 0.24,
    "motion_scale": 1.0,
}


class ThemeError(ValueError):
    """Raised when a user theme is invalid."""


def _color_scheme(hex_color: str) -> str:
    """Choose a browser color scheme from the validated base surface."""
    value = hex_color.removeprefix("#")
    if len(value) in (3, 4):
        value = "".join(char * 2 for char in value)
    red, green, blue = (int(value[index : index + 2], 16) for index in (0, 2, 4))
    luminance = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
    return "light" if luminance > 0.55 else "dark"


def validate_theme_id(value: str) -> str:
    if not isinstance(value, str) or not THEME_ID.fullmatch(value):
        raise ThemeError("theme id must be a lowercase ASCII slug")
    return value


def _number(table: dict[str, Any], key: str, low: float, high: float) -> float:
    value = table.get(key, DEFAULTS[key])
    if type(value) not in (int, float) or not low <= value <= high:
        raise ThemeError(f"{key} is outside its allowed range")
    return value


def _table(root: dict[str, Any], name: str) -> dict[str, Any]:
    value = root.get(name, {})
    if not isinstance(value, dict):
        raise ThemeError(f"{name} must be a table")
    return value


@dataclass(frozen=True, slots=True)
class Theme:
    id: str
    name: str
    version: str
    source: str
    tokens: dict[str, object]
    valid: bool = True

    def css(self) -> str:
        t = self.tokens
        return (
            """/* Generated from a validated MISSASI theme pack. */
:root {
  color-scheme: %(color_scheme)s;
  --MISSASI-color-scheme: %(color_scheme)s;
  --MISSASI-color-surface: %(surface)s;
  --MISSASI-color-surface-raised: %(surface_raised)s;
  --MISSASI-color-surface-active: %(surface_active)s;
  --MISSASI-color-text: %(text)s;
  --MISSASI-color-text-muted: %(text_muted)s;
  --MISSASI-color-border: %(border)s;
  --MISSASI-color-accent: %(accent)s;
  --MISSASI-color-warning: %(warning)s;
  --MISSASI-color-attention: %(attention)s;
  --MISSASI-color-success: %(success)s;
  --MISSASI-color-link: %(link)s;
  --MISSASI-color-focus: %(focus)s;
  --MISSASI-surface-glass: %(surface_glass)s;
  --MISSASI-accent-soft: %(accent_soft)s;
  --MISSASI-glow-opacity: %(glow_opacity)s;
  --MISSASI-blur: %(blur_px)spx;
  --MISSASI-shadow-opacity: %(shadow_opacity)s;
  --MISSASI-motion-scale: %(motion_scale)s;
  --MISSASI-font-family: %(font_family)s;
  --MISSASI-font-size: %(base_size_px)spx;
  --MISSASI-line-height: %(line_height)s;
  --MISSASI-radius: %(radius_rem)srem;
  --MISSASI-border-width: %(border_width_px)spx;
  --MISSASI-page-padding: %(page_rem)srem;
  --MISSASI-grid-gap: %(gap_rem)srem;
  --MISSASI-card-padding: %(card_padding_rem)srem;
}
"""
            % t
        )

    def describe(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "source": self.source,
            "valid": self.valid,
        }


def _parse(path: Path, source: str) -> Theme:
    try:
        root = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
        raise ThemeError("theme manifest cannot be read") from exc
    if set(root) - {
        "schema_version",
        "id",
        "name",
        "version",
        "author",
        "colors",
        "typography",
        "shape",
        "spacing",
        "effects",
    }:
        raise ThemeError("theme manifest contains unknown sections")
    if root.get("schema_version") != 1:
        raise ThemeError("unsupported theme schema version")
    theme_id = validate_theme_id(root.get("id", ""))
    if not all(
        isinstance(root.get(key), str) and root[key].strip()
        for key in ("name", "version")
    ):
        raise ThemeError("theme name and version are required")
    colors = _table(root, "colors")
    if set(colors) - set(COLOR_KEYS):
        raise ThemeError("theme contains an unknown color token")
    tokens: dict[str, object] = {}
    for key in COLOR_KEYS:
        value = colors.get(key, DEFAULTS[key])
        if not isinstance(value, str) or not COLOR.fullmatch(value):
            raise ThemeError(f"invalid color token: {key}")
        tokens[key] = value
    typography = _table(root, "typography")
    font = typography.get("font_family", DEFAULTS["font_family"])
    if font not in SAFE_FONTS:
        raise ThemeError("font_family is not an allowed local font stack")
    tokens["font_family"] = font
    tokens["color_scheme"] = _color_scheme(tokens["surface"])
    tokens["base_size_px"] = _number(typography, "base_size_px", 12, 32)
    tokens["line_height"] = _number(typography, "line_height", 1.0, 2.5)
    shape = _table(root, "shape")
    tokens["radius_rem"] = _number(shape, "radius_rem", 0, 4)
    tokens["border_width_px"] = _number(shape, "border_width_px", 0, 8)
    spacing = _table(root, "spacing")
    for key in ("page_rem", "gap_rem", "card_padding_rem"):
        tokens[key] = _number(spacing, key, 0, 8)
    effects = _table(root, "effects")
    for key in ("surface_glass", "accent_soft"):
        value = effects.get(key, DEFAULTS[key])
        if not isinstance(value, str) or not COLOR.fullmatch(value):
            raise ThemeError(f"{key} must be a hexadecimal color")
        tokens[key] = value
    tokens["glow_opacity"] = _number(effects, "glow_opacity", 0, 1)
    tokens["blur_px"] = _number(effects, "blur_px", 0, 64)
    tokens["shadow_opacity"] = _number(effects, "shadow_opacity", 0, 1)
    tokens["motion_scale"] = _number(effects, "motion_scale", 0, 2)
    return Theme(theme_id, root["name"], root["version"], source, tokens)


def _default_theme() -> Theme:
    resource = files("MISSASI.ui.themes.default").joinpath("theme.toml")
    return _parse(Path(str(resource)), "packaged-default")


def _packaged_theme(theme_id: str) -> Theme | None:
    if theme_id == "default":
        return _default_theme()
    resource = files("MISSASI.ui.themes").joinpath("builtin", f"{theme_id}.toml")
    path = Path(str(resource))
    if not path.is_file() or path.is_symlink():
        return None
    return _parse(path, "packaged")


def load_theme(theme_id: str, theme_directory: str) -> Theme:
    """Load a user theme, then a packaged theme, with a safe default fallback."""
    try:
        validate_theme_id(theme_id)
        root = Path(theme_directory)
        if not root.is_absolute() or ".." in root.parts:
            raise ThemeError("theme directory must be an absolute safe path")
        candidate = root / theme_id / "theme.toml"
        root_resolved = root.resolve()
        candidate_resolved = candidate.resolve()
        if not candidate_resolved.is_relative_to(root_resolved):
            raise ThemeError("theme path escapes theme directory")
        if candidate.is_symlink():
            raise ThemeError("theme manifest is a symlink")
        if candidate.is_file():
            return _parse(candidate, "user")
        packaged = _packaged_theme(theme_id)
        if packaged is not None:
            return packaged
    except (ThemeError, OSError):
        pass
    return _default_theme()
