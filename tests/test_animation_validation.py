import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from MISSASI.tools.validate_animations import check_manifest, validate_all


def png_pixel(red: int, green: int, blue: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes((0, red, green, blue))))
        + chunk(b"IEND", b"")
    )


def valid_manifest() -> dict:
    return {
        "scene_id": "test-scene",
        "character_id": "miss-sassy",
        "costume_id": "costume-signature-headphones",
        "screen": "test",
        "event": "test",
        "frame_paths": [
            "simulator/public/generated/test/frame-00.png",
            "simulator/public/generated/test/frame-01.png",
        ],
        "rig_reference": None,
        "dimensions": {"w": 1, "h": 1},
        "frame_count": 2,
        "timing": {"fps": 2, "duration_ms": 1000},
        "loop": False,
        "reduced_motion_alternative": None,
        "source_provenance": "test fixture",
        "licensing": "test",
        "approval_status": "draft",
    }


class AnimationValidationTests(unittest.TestCase):
    def test_empty_frames_and_missing_rig_fail_closed(self) -> None:
        manifest = valid_manifest()
        manifest["frame_paths"] = []
        manifest["rig_reference"] = "missing.rig.json"
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("missing rig reference" in error for error in errors))
        manifest["rig_reference"] = None
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("exactly one non-empty" in error for error in errors))

    def test_missing_and_corrupt_frames_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = valid_manifest()
            first = root / manifest["frame_paths"][0]
            first.parent.mkdir(parents=True)
            first.write_bytes(b"not a png")
            errors = check_manifest(manifest, root)
            self.assertTrue(any("not a valid decodable PNG" in error for error in errors))
            self.assertTrue(any("missing frame asset" in error for error in errors))

    def test_valid_decodable_frames_pass_manifest_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = valid_manifest()
            for path, color in zip(manifest["frame_paths"], ((255, 0, 0), (0, 0, 255))):
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(png_pixel(*color))
            costume_art = (
                root
                / "MISSASI/assets/master/costumes/costume-signature-headphones/source.png"
            )
            costume_art.parent.mkdir(parents=True)
            costume_art.write_bytes(png_pixel(255, 192, 221))
            self.assertEqual(check_manifest(manifest, root), [])

    def test_missing_costume_artwork_is_rejected(self) -> None:
        manifest = valid_manifest()
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("no master artwork exists for costume" in error for error in errors))

    def test_stale_animation_index_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifests = root / "manifests"
            manifests.mkdir()
            manifest = valid_manifest()
            manifest["frame_paths"] = []
            manifest["rig_reference"] = "missing.rig.json"
            (manifests / "test-scene.json").write_text(json.dumps(manifest))
            (manifests / "ANIMATION_INDEX.json").write_text(
                json.dumps({"scenes": [], "total_scenes": 0})
            )
            errors = validate_all(manifests, root)
            self.assertTrue(any("index" in error.lower() and "stale" in error.lower() for error in errors))


if __name__ == "__main__":
    unittest.main()
