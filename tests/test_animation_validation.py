import json
import hashlib
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from MISSASI.tools.validate_animations import (
    check_manifest,
    load_contract,
    validate_all,
    validate_runtime_provenance,
)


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


def write_contract_fixture(root: Path) -> None:
    contract = json.loads(
        (Path("MISSASI/assets/master/character/CHARACTER_CONTRACT.json")).read_text()
    )
    contract["costume_artwork"] = {
        "costume-signature-headphones": {
            "source_artwork": ["MISSASI/assets/master/costumes/costume-signature-headphones/source.png"],
            "runtime_derivatives": [
                "simulator/public/generated/assets/character/miss-sassy/master.png",
                "simulator/public/generated/assets/character/miss-sassy/runtime.png",
            ],
        }
    }
    target = root / "MISSASI/assets/master/character/CHARACTER_CONTRACT.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(contract))


def write_rig_fixture(root: Path) -> None:
    rig_path = root / "MISSASI/assets/master/rigging/test.rig.json"
    rig_path.parent.mkdir(parents=True, exist_ok=True)
    contract = json.loads(
        (Path("MISSASI/assets/master/character/CHARACTER_CONTRACT.json")).read_text()
    )
    rig_path.write_text(json.dumps({
        "bones": contract["required_rig_hierarchy"],
        "animations": {"idle": {"frames": 1}},
        "attachment_anchors": contract["required_attachment_anchors"],
    }))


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
        "rig_reference": "MISSASI/assets/master/rigging/test.rig.json",
        "canonical_reference": {
            "character_id": "miss-sassy",
            "reference_version": "approved-1",
            "reference_sha256": "9a78379b96f11c20b630d811db1b22e0bec888309b63a607dc1ebc77434f7a77",
        },
        "anatomical_landmarks": [
            "snout_tip", "left_eye", "right_eye", "left_ear_base", "right_ear_base", "neck", "chest", "pelvis",
            "front_left_shoulder", "front_left_hoof", "front_right_shoulder", "front_right_hoof",
            "rear_left_hip", "rear_left_hoof", "rear_right_hip", "rear_right_hoof", "tail_root", "tail_tip",
        ],
        "attachment_anchors": [
            "front_left_hoof", "front_right_hoof", "rear_left_hoof", "rear_right_hoof", "headphones",
            "prop_primary", "prop_secondary", "costume_body", "costume_head",
        ],
        "coverage": {"pose": ["neutral"], "movement": ["idle"], "reduced_motion": ["static"]},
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
    def test_vertical_slice_candidate_frames_are_decoded_and_unique(self) -> None:
        root = Path(".")
        scene_ids = (
            "lifecycle-idle",
            "lifecycle-breathing",
            "lifecycle-blinking",
            "screen-media-dj",
            "boot-warm-short",
            "boot-reduced-motion",
        )
        seen: set[str] = set()
        for scene_id in scene_ids:
            manifest = json.loads(
                (root / "MISSASI/assets/manifests" / f"{scene_id}.json").read_text()
            )
            frame_paths = manifest.get("frame_paths") or []
            self.assertEqual(len(frame_paths), manifest["frame_count"])
            for frame_path in frame_paths:
                path = root / frame_path
                self.assertTrue(path.is_file())
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                if scene_id != "boot-reduced-motion":
                    self.assertNotIn(digest, seen)
                seen.add(digest)
        master = root / "simulator/public/generated/assets/character/miss-sassy/miss-sassy-headphones-master.png"
        runtime = root / "simulator/public/generated/assets/character/miss-sassy/miss-sassy-headphones-512.png"
        self.assertTrue(master.is_file())
        self.assertTrue(runtime.is_file())
        self.assertGreater(master.stat().st_size, 0)
        self.assertGreater(runtime.stat().st_size, 0)
        package = json.loads(
            (
                root
                / "simulator/public/generated/assets/character/miss-sassy/reference-package.json"
            ).read_text()
        )
        self.assertEqual(package["approval_status"], "owner-approved")
        self.assertTrue(package["human_approved"])

    def test_empty_frames_and_missing_rig_fail_closed(self) -> None:
        manifest = valid_manifest()
        manifest["frame_paths"] = []
        manifest["rig_reference"] = "missing.rig.json"
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("missing rig reference" in error for error in errors))
        manifest["rig_reference"] = None
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("rig reference is missing" in error for error in errors))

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
            write_contract_fixture(root)
            write_rig_fixture(root)
            for runtime_path in (
                "simulator/public/generated/assets/character/miss-sassy/master.png",
                "simulator/public/generated/assets/character/miss-sassy/runtime.png",
            ):
                target = root / runtime_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(png_pixel(255, 192, 221))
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

    def test_contract_rejects_wrong_reference_hash(self) -> None:
        contract = load_contract(Path("."))
        self.assertEqual(contract["character_id"], "miss-sassy")
        manifest = valid_manifest()
        manifest["canonical_reference"] = {
            "character_id": "miss-sassy",
            "reference_version": contract["reference_version"],
            "reference_sha256": "0" * 64,
        }
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("canonical reference hash" in error for error in errors))

    def test_contract_rejects_humanoid_anatomy_metadata(self) -> None:
        manifest = valid_manifest()
        manifest["anatomy"] = {"hands": ["front-left"]}
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("prohibited humanoid anatomy" in error for error in errors))

    def test_contract_rejects_unregistered_costume_and_missing_coverage(self) -> None:
        manifest = valid_manifest()
        manifest["costume_id"] = "costume-not-registered"
        manifest["coverage"] = {"pose": [], "movement": [], "reduced_motion": []}
        errors = check_manifest(manifest, Path("/tmp/missasi-test-root"))
        self.assertTrue(any("costume is not registered" in error for error in errors))
        self.assertTrue(any("pose coverage" in error for error in errors))
        self.assertTrue(any("movement coverage" in error for error in errors))
        self.assertTrue(any("reduced-motion coverage" in error for error in errors))

    def test_runtime_provenance_requires_all_surfaces_to_match(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "MISSASI/assets/manifests").mkdir(parents=True)
            (root / "MISSASI/assets/manifests/RUNTIME_PROVENANCE.json").write_text(
                json.dumps({
                    "package": {"character_id": "miss-sassy", "reference_version": "approved-1", "sha256": "a" * 64},
                    "surfaces": {"simulator": {"sha256": "b" * 64}},
                })
            )
            errors = validate_runtime_provenance(root)
            self.assertTrue(any("runtime provenance" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
