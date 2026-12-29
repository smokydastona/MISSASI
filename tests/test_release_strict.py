import hashlib
import json
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from MISSASI.tools import release


def _make_bundle(tmp: Path, version: str = "0.2.1", commit: str = "abc") -> Path:
    for component in release.COMPONENTS:
        (tmp / "a" / component).mkdir(parents=True)
        (tmp / "a" / component / "file.bin").write_bytes(component.encode())
    path = tmp / "out.zip"
    release.assemble(tmp / "a", path, version, commit)
    return path


def _rewrite_zip(source: Path, dest: Path, transform) -> None:
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(dest, "w") as target:
        for item in src.infolist():
            target.writestr(item, src.read(item.filename))
    transform(dest)


class ReleaseStrictTests(unittest.TestCase):
    def test_valid_bundle_verifies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            bundle = _make_bundle(Path(tmp))
            manifest = release.verify_bundle(bundle, "abc")
            self.assertEqual(manifest["version"], "0.2.1")
            self.assertEqual(manifest["commit"], "abc")

    def test_extra_untracked_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "extra.zip"

            def transform(dest: Path) -> None:
                with zipfile.ZipFile(dest, "a") as target:
                    target.writestr("injected/file.txt", b"tamper")

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_duplicate_member_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "dup.zip"

            def transform(dest: Path) -> None:
                with zipfile.ZipFile(dest, "a") as target:
                    target.writestr(zipfile.ZipInfo("python/file.bin"), b"dup")

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_symlink_member_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "link.zip"

            def transform(dest: Path) -> None:
                with zipfile.ZipFile(dest, "a") as target:
                    info = zipfile.ZipInfo("evil/link")
                    info.external_attr = (stat.S_ISLNK(0o777) << 16) | 0o777
                    target.writestr(info, b"/etc/passwd")

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_missing_manifest_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "missing.zip"

            def transform(dest: Path) -> None:
                with (
                    zipfile.ZipFile(source) as src,
                    zipfile.ZipFile(dest, "w") as target,
                ):
                    for item in src.infolist():
                        if item.filename == "firmware/file.bin":
                            continue
                        target.writestr(item, src.read(item.filename))

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_sha256sums_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "sums.zip"

            def transform(dest: Path) -> None:
                with (
                    zipfile.ZipFile(source) as src,
                    zipfile.ZipFile(dest, "w") as target,
                ):
                    for item in src.infolist():
                        data = src.read(item.filename)
                        if item.filename == "python/file.bin":
                            data = b"tampered"
                        target.writestr(item, data)

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_manifest_with_unknown_status_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "bad.zip"

            def transform(dest: Path) -> None:
                with (
                    zipfile.ZipFile(source) as src,
                    zipfile.ZipFile(dest, "w") as target,
                ):
                    manifest = json.loads(src.read("manifest.json"))
                    manifest["components"]["python"]["status"] = "compromised"
                    for item in src.infolist():
                        data = src.read(item.filename)
                        if item.filename == "manifest.json":
                            data = (
                                json.dumps(manifest, indent=2, sort_keys=True) + "\n"
                            ).encode()
                        target.writestr(item, data)

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)

    def test_manifest_with_unsafe_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = _make_bundle(Path(tmp))
            dest = tmp / "unsafe.zip"

            def transform(dest: Path) -> None:
                with (
                    zipfile.ZipFile(source) as src,
                    zipfile.ZipFile(dest, "w") as target,
                ):
                    manifest = json.loads(src.read("manifest.json"))
                    manifest["components"]["python"]["files"][0]["path"] = (
                        "../../etc/passwd"
                    )
                    for item in src.infolist():
                        data = src.read(item.filename)
                        if item.filename == "manifest.json":
                            data = (
                                json.dumps(manifest, indent=2, sort_keys=True) + "\n"
                            ).encode()
                        target.writestr(item, data)

            _rewrite_zip(source, dest, transform)
            with self.assertRaises(ValueError):
                release.verify_bundle(dest)


if __name__ == "__main__":
    unittest.main()
