import json
import tempfile
import unittest
from pathlib import Path

from MISSASI.plugins.manager import PluginManager, PluginState, PluginManifest


class PluginTests(unittest.TestCase):
    def manifest(self, root: Path, plugin_id: str = "radio.example") -> None:
        directory = root / plugin_id
        directory.mkdir(parents=True)
        (directory / "plugin.json").write_text(
            json.dumps(
                {
                    "id": plugin_id,
                    "name": "Example radio",
                    "version": "1.0.0",
                    "api_version": "1.0",
                    "permissions": ["radio.read"],
                }
            )
        )

    def test_discovery_is_metadata_only_and_enable_is_persistent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "plugins"
            self.manifest(root)
            manager = PluginManager(root)
            self.assertEqual(
                manager.discover()["radio.example"], PluginState.DISCOVERED
            )
            manager.set_enabled("radio.example", True)
            self.assertEqual(manager.discover()["radio.example"], PluginState.ENABLED)
            self.assertEqual(manager.describe()[0]["permissions"], ["radio.read"])

    def test_forbidden_permission_is_rejected(self):
        with self.assertRaises(ValueError):
            PluginManifest.parse(
                {
                    "id": "unsafe.example",
                    "name": "Unsafe",
                    "version": "1",
                    "api_version": "1.0",
                    "permissions": ["vehicle.write"],
                }
            )

    def test_invalid_and_incompatible_plugins_are_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "plugins"
            (root / "broken").mkdir(parents=True)
            (root / "broken" / "plugin.json").write_text("not json")
            (root / "future").mkdir(parents=True)
            (root / "future" / "plugin.json").write_text(
                json.dumps(
                    {
                        "id": "future",
                        "name": "Future",
                        "version": "1",
                        "api_version": "99.0",
                        "permissions": [],
                    }
                )
            )
            states = PluginManager(root).discover()
            self.assertEqual(states["broken"], PluginState.INVALID)
            self.assertEqual(states["future"], PluginState.INCOMPATIBLE)


if __name__ == "__main__":
    unittest.main()
