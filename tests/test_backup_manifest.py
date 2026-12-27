import hashlib
import io
import json
import tarfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from MISSASI.recovery.backup import Manifest, verify_archive

DIGEST = hashlib.sha256(b"hello").hexdigest()


def _manifest(components, checksums, *, includes_media=False):
    return {
        "format": "MISSASI-backup",
        "format_version": 1,
        "MISSASI_version": "0.1.0",
        "created_at": "2026-01-01T00:00:00Z",
        "components": components,
        "checksums": checksums,
        "includes_media": includes_media,
        "machine": "test",
    }


def _write_archive(path: Path, manifest: dict) -> None:
    with tarfile.open(path, "w:gz") as tar:
        data = json.dumps(manifest).encode()
        info = tarfile.TarInfo("manifest.json")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
        payload = b"hello"
        info = tarfile.TarInfo("payload/x/file.txt")
        info.size = len(payload)
        tar.addfile(info, io.BytesIO(payload))


class BackupManifestTests(unittest.TestCase):
    def test_valid_manifest_parses(self) -> None:
        raw = _manifest(
            {"x": {"files": 1, "bytes": 5}},
            {"payload/x/file.txt": DIGEST},
        )
        manifest = Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(manifest.components["x"]["files"], 1)
        self.assertEqual(manifest.checksums["payload/x/file.txt"], DIGEST)

    def test_empty_component_is_rejected(self) -> None:
        raw = _manifest({"x": {}}, {"payload/x/file.txt": DIGEST})
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_negative_component_counters_are_rejected(self) -> None:
        raw = _manifest(
            {"x": {"files": -1, "bytes": 5}},
            {"payload/x/file.txt": DIGEST},
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_non_integer_component_counters_are_rejected(self) -> None:
        raw = _manifest(
            {"x": {"files": "1", "bytes": 5}},
            {"payload/x/file.txt": DIGEST},
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_checksum_for_unknown_component_is_rejected(self) -> None:
        raw = _manifest(
            {"x": {"files": 1, "bytes": 5}},
            {"payload/y/file.txt": DIGEST},
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_checksum_with_parent_path_is_rejected(self) -> None:
        raw = _manifest(
            {"x": {"files": 1, "bytes": 5}},
            {"payload/x/../etc/passwd": DIGEST},
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_non_hex_checksum_is_rejected(self) -> None:
        raw = _manifest(
            {"x": {"files": 1, "bytes": 5}},
            {"payload/x/file.txt": "z" * 64},
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(json.dumps(raw).encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_duplicate_keys_are_rejected(self) -> None:
        text = (
            '{"format":"MISSASI-backup","format_version":1,'
            '"MISSASI_version":"0.1.0","created_at":"t",'
            '"components":{"x":{"files":1,"bytes":5},'
            '"x":{"files":0,"bytes":0}},'
            '"checksums":{"payload/x/file.txt":"' + DIGEST + '"},'
            '"includes_media":false,"machine":"test"}'
        )
        with self.assertRaises(Exception) as ctx:
            Manifest.parse(text.encode())
        self.assertEqual(type(ctx.exception).__name__, "BackupError")

    def test_restore_rejects_malformed_manifest(self) -> None:
        with TemporaryDirectory() as tmp:
            archive = Path(tmp) / "bad.kbk"
            _write_archive(
                archive,
                _manifest({"x": {}}, {"payload/x/file.txt": DIGEST}),
            )
            with self.assertRaises(Exception) as ctx:
                verify_archive(archive)
            self.assertEqual(type(ctx.exception).__name__, "BackupError")


if __name__ == "__main__":
    unittest.main()
