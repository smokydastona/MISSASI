import asyncio
import hashlib
import io
import struct
import tempfile
import tomllib
import unittest
import zipfile
import zlib
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from MISSASI.api.app import MISSASIApiService
from MISSASI.tools.resource_pack import (
    ANIMATIONS,
    ELEMENTS,
    HEIGHT,
    WIDTH,
    build,
    validate_decoded_animation,
)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def decode_png(payload: bytes) -> tuple[int, int, bytes]:
    """Decode the generator's non-interlaced RGBA PNGs for pixel-level checks."""
    assert payload.startswith(PNG_SIGNATURE)
    offset = len(PNG_SIGNATURE)
    width = height = None
    compressed = bytearray()
    while offset < len(payload):
        length = struct.unpack(">I", payload[offset : offset + 4])[0]
        kind = payload[offset + 4 : offset + 8]
        data = payload[offset + 8 : offset + 8 + length]
        offset += 12 + length
        if kind == b"IHDR":
            width, height, depth, color_type, compression, filter_method, interlace = (
                struct.unpack(">IIBBBBB", data)
            )
            if (depth, color_type, compression, filter_method, interlace) != (
                8,
                6,
                0,
                0,
                0,
            ):
                raise AssertionError("unsupported PNG format")
        elif kind == b"IDAT":
            compressed.extend(data)
        elif kind == b"IEND":
            break
    if width is None or height is None:
        raise AssertionError("PNG has no dimensions")
    raw = zlib.decompress(compressed)
    row_size = width * 4
    rows = []
    for row in range(height):
        filter_byte = raw[row * (row_size + 1)]
        if filter_byte != 0:
            raise AssertionError("unsupported PNG filter")
        start = row * (row_size + 1) + 1
        rows.append(raw[start : start + row_size])
    return width, height, b"".join(rows)


class ResourcePackTests(unittest.TestCase):
    def test_default_pack_contains_every_element_and_animation_frame(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "missasi-default.zip"
            build(archive_path)
            with zipfile.ZipFile(archive_path) as archive:
                names = set(archive.namelist())
                manifest = tomllib.loads(archive.read("manifest.toml").decode())
                self.assertEqual(manifest["id"], "missasi-default")
                self.assertEqual(manifest["schema_version"], 1)
                self.assertTrue(manifest["pack"]["text_policy"].startswith("Semantic"))
                for name in ELEMENTS:
                    asset = f"elements/{name}.png"
                    self.assertIn(asset, names)
                    self.assertTrue(archive.read(asset).startswith(PNG_SIGNATURE))
                for name, (count, _, fps) in ANIMATIONS.items():
                    animation = manifest["animations"][name]
                    self.assertEqual(animation["width"], WIDTH)
                    self.assertEqual(animation["height"], HEIGHT)
                    self.assertEqual(animation["fps"], fps)
                    self.assertEqual(len(animation["frames"]), count)
                    self.assertEqual(animation["subject_region"], [8, 8, 56, 60])
                    for frame in range(count):
                        asset = f"animations/{name}/frame-{frame:02d}.png"
                        self.assertIn(asset, names)
                        self.assertIn(asset, animation["frames"])
                        self.assertTrue(archive.read(asset).startswith(PNG_SIGNATURE))

    def test_animation_frames_have_meaningful_pixel_changes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive_path = Path(directory) / "missasi-default.zip"
            build(archive_path)
            with zipfile.ZipFile(archive_path) as archive:
                for name, (count, _, _) in ANIMATIONS.items():
                    frames = [
                        decode_png(
                            archive.read(f"animations/{name}/frame-{index:02d}.png")
                        )
                        for index in range(count)
                    ]
                    self.assertGreater(
                        len({hashlib.sha256(frame[2]).digest() for frame in frames}),
                        1,
                        name,
                    )
                    self.assertEqual(len({(frame[0], frame[1]) for frame in frames}), 1)
                    validate_decoded_animation(frames, min_changed_pixels=1)

    def test_decoded_validator_rejects_duplicate_frames(self) -> None:
        frame = (2, 2, bytes([0, 0, 0, 255] * 4))
        with self.assertRaises(ValueError):
            validate_decoded_animation([frame, frame])

    def test_build_is_byte_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.zip"
            second = Path(directory) / "second.zip"
            build(first)
            build(second)
            self.assertEqual(
                hashlib.sha256(first.read_bytes()).digest(),
                hashlib.sha256(second.read_bytes()).digest(),
            )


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

    async def test_packaged_animation_frame_is_served(self) -> None:
        service = MISSASIApiService(port=0)
        await service.start()
        try:
            response = await asyncio.to_thread(
                lambda: urlopen(
                    f"http://127.0.0.1:{service.bound_port}"
                    "/static/animations/status-pulse/frame-00.png"
                )
            )
            payload = await asyncio.to_thread(response.read)
        finally:
            await service.stop()
        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers.get_content_type(), "image/png")
        self.assertTrue(payload.startswith(PNG_SIGNATURE))

    async def test_packaged_animation_path_is_bounded(self) -> None:
        service = MISSASIApiService(port=0)
        await service.start()
        try:
            try:
                await asyncio.to_thread(
                    lambda: urlopen(
                        f"http://127.0.0.1:{service.bound_port}"
                        "/static/animations/../../pyproject.toml"
                    )
                )
            except HTTPError as error:
                self.assertEqual(error.code, 404)
                error.close()
            else:
                self.fail("path traversal unexpectedly returned a response")
        finally:
            await service.stop()
