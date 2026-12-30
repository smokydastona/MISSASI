"""Version stamping and release-bundle assembly.

The version is ``<VERSION file>.<commit count>`` so every commit on a branch
gets a higher, reproducible number with no manual edits. The bundle is a single
zip holding every build output plus a manifest and SHA-256 checksums. Missing
components are recorded in the manifest rather than silently skipped.
"""

from __future__ import annotations

import hashlib
import json
import re
import stat
import sys
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BASE_RE = re.compile(r"^\d+\.\d+$")

# component -> (artifact directory name, description)
COMPONENTS = {
    "python": "Python wheel (MISSASI gateway)",
    "firmware": "ESP32-S3 auxiliary controller firmware",
    "android": "Android companion APK (debug-signed)",
    "os-image": "Raspberry Pi OS image (xz-compressed)",
    "deploy": "Installation scripts, systemd unit and example configuration",
    "godwit": "Vendored TrailCurrent Godwit foundation snapshot",
}


def read_base(root: Path = ROOT) -> str:
    base = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not BASE_RE.match(base):
        raise ValueError(f"VERSION must look like MAJOR.MINOR, got {base!r}")
    return base


def compute_version(base: str, commit_count: int) -> str:
    if not BASE_RE.match(base):
        raise ValueError("base version must be MAJOR.MINOR")
    if commit_count < 1:
        raise ValueError("commit count must be positive")
    return f"{base}.{commit_count}"


def stamp(root: Path, version: str) -> None:
    """Rewrite the Python version fields in a (CI) working tree."""
    pyproject = root / "pyproject.toml"
    text, n = re.subn(
        r'(?m)^version = "[^"]*"',
        f'version = "{version}"',
        pyproject.read_text(encoding="utf-8"),
        1,
    )
    if n != 1:
        raise ValueError("pyproject.toml version line not found")
    pyproject.write_text(text, encoding="utf-8")
    init = root / "MISSASI" / "__init__.py"
    text, n = re.subn(
        r'(?m)^__version__ = "[^"]*"',
        f'__version__ = "{version}"',
        init.read_text(encoding="utf-8"),
        1,
    )
    if n != 1:
        raise ValueError("MISSASI/__init__.py __version__ line not found")
    init.write_text(text, encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assemble(artifacts: Path, out_zip: Path, version: str, commit: str) -> dict:
    """Zip ``artifacts/<component>/...`` into one bundle. Returns the manifest."""
    manifest: dict = {
        "name": "MISSASI",
        "version": version,
        "commit": commit,
        "components": {},
        "notice": (
            "Build outputs only. Nothing here is hardware-verified; see "
            "docs/evidence-and-validation.md. Not production ready."
        ),
    }
    members: list[tuple[Path, str]] = []
    for component, description in COMPONENTS.items():
        directory = artifacts / component
        files = (
            sorted(p for p in directory.rglob("*") if p.is_file())
            if directory.is_dir()
            else []
        )
        entries = []
        for path in files:
            arcname = f"{component}/{path.relative_to(directory).as_posix()}"
            members.append((path, arcname))
            entries.append(
                {"path": arcname, "sha256": sha256(path), "bytes": path.stat().st_size}
            )
        manifest["components"][component] = {
            "description": description,
            "status": "present" if entries else "missing",
            "files": entries,
        }
    sums = "".join(
        f"{e['sha256']}  {e['path']}\n"
        for c in manifest["components"].values()
        for e in c["files"]
    )
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_STORED) as bundle:
        for path, arcname in members:
            bundle.write(path, arcname)
        bundle.writestr(
            "manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        )
        bundle.writestr("SHA256SUMS", sums)
    return manifest


def missing(manifest: dict) -> list[str]:
    return [
        name for name, c in manifest["components"].items() if c["status"] != "present"
    ]


_HEX = frozenset("0123456789abcdef")


def _manifest_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("manifest contains a duplicate key")
        result[key] = value
    return result


def _validate_manifest_file(entry: object, component: str) -> str:
    if not isinstance(entry, dict):
        raise ValueError(f"component {component} file entry must be an object")
    path = entry.get("path")
    digest = entry.get("sha256")
    size = entry.get("bytes")
    if not isinstance(path, str) or not path:
        raise ValueError(f"component {component} file has no path")
    if Path(path).is_absolute() or ".." in Path(path).parts:
        raise ValueError(f"component {component} path is unsafe: {path}")
    if (
        not isinstance(digest, str)
        or len(digest) != 64
        or any(c not in _HEX for c in digest)
    ):
        raise ValueError(f"component {component} file has an invalid checksum: {path}")
    if type(size) is not int or size < 0:
        raise ValueError(f"component {component} file has an invalid size: {path}")
    return path


def _validate_manifest(manifest: object) -> dict[str, str]:
    if not isinstance(manifest, dict):
        raise ValueError("bundle manifest must be an object")
    for key in ("name", "version", "commit", "components"):
        if key not in manifest:
            raise ValueError(f"bundle manifest is missing {key}")
    if not isinstance(manifest["name"], str) or not manifest["name"]:
        raise ValueError("bundle manifest name is invalid")
    if not isinstance(manifest["version"], str) or not manifest["version"]:
        raise ValueError("bundle manifest version is invalid")
    if not isinstance(manifest["commit"], str) or not manifest["commit"]:
        raise ValueError("bundle manifest commit is invalid")
    components = manifest["components"]
    if not isinstance(components, dict) or not components:
        raise ValueError("bundle manifest has no components")
    files: dict[str, str] = {}
    for component, entry in components.items():
        if not isinstance(component, str) or not component:
            raise ValueError("bundle manifest component name is invalid")
        if not isinstance(entry, dict):
            raise ValueError(f"component {component} is not an object")
        if entry.get("status") not in ("present", "missing"):
            raise ValueError(f"component {component} has an invalid status")
        if not isinstance(entry.get("description"), str):
            raise ValueError(f"component {component} has no description")
        component_files = entry.get("files")
        if not isinstance(component_files, list):
            raise ValueError(f"component {component} has no file list")
        if entry["status"] == "missing" and component_files:
            raise ValueError(f"missing component {component} still lists files")
        for item in component_files:
            path = _validate_manifest_file(item, component)
            if path in files:
                raise ValueError(f"manifest lists {path} twice")
            files[path] = item["sha256"]
    return files


def _parse_sums(text: str) -> dict[str, str]:
    sums: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            raise ValueError("SHA256SUMS contains a malformed line")
        digest, path = parts
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(c not in _HEX for c in digest)
        ):
            raise ValueError("SHA256SUMS contains an invalid checksum")
        if path in sums:
            raise ValueError(f"SHA256SUMS lists {path} twice")
        sums[path] = digest
    return sums


def _zip_members(bundle: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    members: list[zipfile.ZipInfo] = []
    seen: set[str] = set()
    for info in bundle.infolist():
        if info.filename in seen:
            raise ValueError(f"bundle contains a duplicate member: {info.filename}")
        seen.add(info.filename)
        members.append(info)
        if stat.S_ISLNK(info.external_attr >> 16):
            raise ValueError(f"bundle contains a symlink member: {info.filename}")
    return members


def verify_bundle(
    bundle_path: Path, expected_commit: str | None = None
) -> dict[str, Any]:
    """Verify bundle paths, manifest hashes, member completeness, and an optional commit.

    The bundle must contain exactly the manifest-listed files plus
    manifest.json and SHA256SUMS. Extra members, duplicate members, symlinks,
    unsafe paths, or checksum mismatches are rejected.
    """
    with zipfile.ZipFile(bundle_path) as bundle:
        _zip_members(bundle)
        names = set(bundle.namelist())
        if "manifest.json" not in names or "SHA256SUMS" not in names:
            raise ValueError("bundle is missing manifest.json or SHA256SUMS")
        manifest = json.loads(
            bundle.read("manifest.json"),
            object_pairs_hook=_manifest_pairs,  # type: ignore[arg-type]
        )
        if expected_commit is not None and manifest.get("commit") != expected_commit:
            raise ValueError("bundle commit does not match expected commit")
        files = _validate_manifest(manifest)
        required = set(files) | {"manifest.json", "SHA256SUMS"}
        missing = required - names
        extra = names - required
        if missing:
            raise ValueError(
                f"bundle is missing manifest-listed files: {sorted(missing)}"
            )
        if extra:
            raise ValueError(f"bundle contains untracked files: {sorted(extra)}")
        sums = _parse_sums(bundle.read("SHA256SUMS").decode("utf-8"))
        if sums != files:
            raise ValueError("SHA256SUMS does not match the bundle manifest")
        for name, expected_hash in files.items():
            actual_hash = hashlib.sha256(bundle.read(name)).hexdigest()
            if actual_hash != expected_hash:
                raise ValueError(f"checksum mismatch: {name}")
        return manifest


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "version":
        print(compute_version(read_base(), int(argv[1])))
        return 0
    if len(argv) == 2 and argv[0] == "stamp":
        stamp(ROOT, argv[1])
        return 0
    if len(argv) == 5 and argv[0] == "assemble":
        manifest = assemble(Path(argv[1]), Path(argv[2]), argv[3], argv[4])
        gaps = missing(manifest)
        if gaps:
            print(f"bundle incomplete, missing: {', '.join(gaps)}", file=sys.stderr)
            return 1
        return 0
    if len(argv) in {2, 3} and argv[0] == "verify":
        verify_bundle(Path(argv[1]), argv[2] if len(argv) == 3 else None)
        print("bundle verified")
        return 0
    print(
        "usage: release version <count> | stamp <version> | "
        "assemble <artifacts> <zip> <version> <commit> | verify <zip> [commit]",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
