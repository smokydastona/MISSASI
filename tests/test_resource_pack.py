import asyncio
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.request import urlopen

from MISSASI.api.app import MISSASIApiService
from MISSASI.tools.resource_pack import ANIMATIONS, ELEMENTS, build

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class ResourcePackTests(unittest.TestCase):
    def test_default_pack_contains_every_element_and_animation_frame(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "missasi-default.zip"
            build(archive_path)
            with zipfile.ZipFile(archive_path) as archive:
                names = set(archive.namelist())
                manifest = archive.read("manifest.toml")
                self.assertIn(b'id = "missasi-default"', manifest)
                for name in ELEMENTS:
                    asset = f"elements/{name}.png"
                    self.assertIn(asset, names)
                    self.assertTrue(archive.read(asset).startswith(PNG_SIGNATURE))
                for name, (count, _, _) in ANIMATIONS.items():
                    for frame in range(count):
                        asset = f"animations/{name}/frame-{frame:02d}.png"
                        self.assertIn(asset, names)
                        self.assertTrue(archive.read(asset).startswith(PNG_SIGNATURE))


class ResourcePackApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_shipped_zip_is_downloadable(self) -> None:
        service = MISSASIApiService(port=0)
        await service.start()
        try:
            payload = await asyncio.to_thread(
                lambda: urlopen(
                    f"http://127.0.0.1:{service.bound_port}/static/missasi-default.zip"
                ).read()
            )
        finally:
            await service.stop()
        self.assertTrue(payload.startswith(b"PK"))
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            self.assertIn("manifest.toml", archive.namelist())
