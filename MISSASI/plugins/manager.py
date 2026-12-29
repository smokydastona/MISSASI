"""Safe plugin discovery and lifecycle management.

Plugins are metadata-only until an explicitly registered host adapter exists.
The manager never imports arbitrary plugin code and never grants vehicle-write
permissions. This keeps discovery useful without exposing an unsafe execution
surface.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

API_VERSION = "1.0"
PLUGIN_ID = re.compile(r"^[a-z][a-z0-9_.-]{1,63}$")
FORBIDDEN_PERMISSIONS = frozenset(
    {"vehicle.write", "shell.exec", "power.control", "firmware.flash"}
)


class PluginState(str, Enum):
    DISCOVERED = "discovered"
    ENABLED = "enabled"
    DISABLED = "disabled"
    INCOMPATIBLE = "incompatible"
    INVALID = "invalid"


@dataclass(frozen=True, slots=True)
class PluginManifest:
    plugin_id: str
    name: str
    version: str
    api_version: str
    permissions: tuple[str, ...]
    entrypoint: str | None = None

    @classmethod
    def parse(cls, data: dict[str, Any]) -> "PluginManifest":
        required = ("id", "name", "version", "api_version", "permissions")
        if any(key not in data for key in required):
            raise ValueError("plugin manifest is missing required fields")
        plugin_id = data["id"]
        if not isinstance(plugin_id, str) or not PLUGIN_ID.fullmatch(plugin_id):
            raise ValueError("plugin id has an invalid format")
        permissions = data["permissions"]
        if not isinstance(permissions, list) or not all(
            isinstance(item, str) for item in permissions
        ):
            raise ValueError("plugin permissions must be a list of strings")
        forbidden = FORBIDDEN_PERMISSIONS.intersection(permissions)
        if forbidden:
            raise ValueError(
                f"forbidden plugin permissions: {', '.join(sorted(forbidden))}"
            )
        return cls(
            plugin_id,
            str(data["name"]),
            str(data["version"]),
            str(data["api_version"]),
            tuple(sorted(set(permissions))),
            str(data["entrypoint"]) if data.get("entrypoint") else None,
        )

    def describe(self) -> dict[str, Any]:
        return {
            "id": self.plugin_id,
            "name": self.name,
            "version": self.version,
            "api_version": self.api_version,
            "permissions": list(self.permissions),
            "entrypoint": self.entrypoint,
        }


class PluginManager:
    def __init__(self, directory: Path, state_path: Path | None = None) -> None:
        self.directory = directory
        self.state_path = state_path or directory / "enabled.json"
        self._manifests: dict[str, PluginManifest] = {}
        self._states: dict[str, PluginState] = {}

    def discover(self) -> dict[str, PluginState]:
        self._manifests.clear()
        self._states.clear()
        for manifest_path in sorted(self.directory.glob("*/plugin.json")):
            plugin_id = manifest_path.parent.name
            try:
                data = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest = PluginManifest.parse(data)
                if (
                    manifest.plugin_id != plugin_id
                    or manifest.api_version != API_VERSION
                ):
                    self._states[plugin_id] = PluginState.INCOMPATIBLE
                    continue
            except (OSError, ValueError, json.JSONDecodeError):
                self._states[plugin_id] = PluginState.INVALID
                continue
            self._manifests[plugin_id] = manifest
            self._states[plugin_id] = PluginState.DISCOVERED
        enabled = self._read_enabled()
        for plugin_id in enabled:
            if plugin_id in self._manifests:
                self._states[plugin_id] = PluginState.ENABLED
        return dict(self._states)

    def _read_enabled(self) -> set[str]:
        try:
            value = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            return set()
        return (
            set(value)
            if isinstance(value, list) and all(isinstance(x, str) for x in value)
            else set()
        )

    def set_enabled(self, plugin_id: str, enabled: bool) -> None:
        if plugin_id not in self._manifests:
            raise ValueError("plugin must be discovered and compatible before enabling")
        enabled_ids = self._read_enabled()
        if enabled:
            enabled_ids.add(plugin_id)
        else:
            enabled_ids.discard(plugin_id)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.state_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(sorted(enabled_ids)) + "\n", encoding="utf-8")
        temporary.chmod(0o600)
        temporary.replace(self.state_path)
        self._states[plugin_id] = (
            PluginState.ENABLED if enabled else PluginState.DISABLED
        )

    def describe(self) -> list[dict[str, Any]]:
        return [
            {
                **self._manifests[plugin_id].describe(),
                "state": self._states[plugin_id].value,
            }
            for plugin_id in sorted(self._manifests)
        ]
