import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import urlopen

from MISSASI.api.app import MISSASIApiService
from MISSASI.core.config import MISSASIConfig
from MISSASI.core.errors import ConfigurationError
from MISSASI.ui.theme import ThemeError, load_theme, validate_theme_id


THEME = """schema_version = 1
id = \"forest-night\"
name = \"Forest Night\"
version = \"1.0.0\"

[colors]
surface = \"#102018\"
accent = \"#8ee3a1\"

[typography]
font_family = \"system-ui, sans-serif\"
base_size_px = 20
line_height = 1.4

[shape]
radius_rem = 1
border_width_px = 2

[spacing]
page_rem = 1.25
gap_rem = 0.75
card_padding_rem = 1
"""


class ThemeLoaderTests(unittest.TestCase):
    def test_loads_user_theme_and_generates_css_variables(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forest-night"
            path.mkdir()
            (path / "theme.toml").write_text(THEME, encoding="utf-8")
            theme = load_theme("forest-night", directory)
        self.assertEqual(theme.id, "forest-night")
        self.assertEqual(theme.source, "user")
        self.assertIn("--MISSASI-color-surface: #102018", theme.css())
        self.assertIn("--MISSASI-font-size: 20px", theme.css())
        self.assertIn("--MISSASI-color-scheme: dark", theme.css())

    def test_invalid_theme_falls_back_to_packaged_default(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad"
            path.mkdir()
            (path / "theme.toml").write_text(
                'schema_version = 1\nid = "bad"\nname = "Bad"\nversion = "1"\n\n[colors]\nsurface = "url(x)"\n',
                encoding="utf-8",
            )
            theme = load_theme("bad", directory)
        self.assertEqual(theme.id, "default")
        self.assertEqual(theme.source, "packaged-default")

    def test_loads_all_packaged_sassyglass_themes(self) -> None:
        theme_ids = {
            "midnight-sassy",
            "pink-overdrive",
            "cotton-candy",
            "moonlight",
            "cyber-sassy",
            "rose-gold",
            "high-contrast",
        }
        for theme_id in theme_ids:
            with self.subTest(theme_id=theme_id):
                theme = load_theme(theme_id, "/var/lib/MISSASI/themes")
                self.assertEqual(theme.id, theme_id)
                self.assertEqual(theme.source, "packaged")
                self.assertIn("--MISSASI-color-accent:", theme.css())
                self.assertIn("--MISSASI-surface-glass:", theme.css())
                self.assertIn("--MISSASI-motion-scale:", theme.css())
                self.assertIn("--MISSASI-color-scheme:", theme.css())

    def test_light_theme_emits_light_color_scheme(self) -> None:
        theme = load_theme("cotton-candy", "/var/lib/MISSASI/themes")
        self.assertEqual(theme.tokens["color_scheme"], "light")
        self.assertIn("color-scheme: light", theme.css())

    def test_rejects_unsafe_theme_id(self) -> None:
        with self.assertRaises(ThemeError):
            validate_theme_id("../escape")

    def test_config_rejects_unsafe_theme_directory(self) -> None:
        with self.assertRaises(ConfigurationError):
            MISSASIConfig(theme_directory="/var/lib/MISSASI/../escape")


class ThemeApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_theme_metadata_and_css_routes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forest-night"
            path.mkdir()
            (path / "theme.toml").write_text(THEME, encoding="utf-8")
            service = MISSASIApiService(
                port=0, theme="forest-night", theme_directory=directory
            )
            await service.start()
            try:
                metadata = await asyncio.to_thread(
                    lambda: json.loads(
                        urlopen(
                            f"http://127.0.0.1:{service.bound_port}/api/v1/theme"
                        ).read()
                    )
                )
                css = await asyncio.to_thread(
                    lambda: urlopen(
                        f"http://127.0.0.1:{service.bound_port}/static/theme.css"
                    ).read()
                )
            finally:
                await service.stop()
        self.assertEqual(metadata["id"], "forest-night")
        self.assertEqual(metadata["source"], "user")
        self.assertIn(b"--MISSASI-color-surface: #102018", css)
