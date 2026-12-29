"""Generate a CycloneDX SBOM from the installed runtime and declared dependencies.

    python -m MISSASI.tools.sbom [--output validation]

Components are derived from package metadata (importlib.metadata), the same
source the dependency-licence audit uses. Native libraries bundled inside
binary wheels (OpenSSL and Rust artifacts for the ``cryptography`` wheel) are
recorded as components with a note; their exact version is baked into the
wheel and must be captured from the wheel build or a supported host build
environment. An SBOM describes what is installed, it does not clear any
licence; review remains required.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from importlib import metadata

from MISSASI.tools import register
from MISSASI.tools.audit import _classify, python_dependencies
from MISSASI.tools.report import provenance, write

ROOT = register.ROOT

NATIVE_NOTE = (
    "Native libraries (OpenSSL, Rust crates) are statically linked into binary "
    "wheels. Their exact version comes from the wheel build environment; it is "
    "not visible from importlib.metadata and must be captured from the build."
)


def _purl(name: str, version: str) -> str:
    return f"pkg:pypi/{name.lower().replace('_', '-')}@{version}"


def _components() -> list[dict]:
    components: list[dict] = []
    for dep in python_dependencies():
        name = dep["name"]
        if not dep.get("version"):
            # Not installed in this environment: keep the declared dependency
            # so the SBOM reflects the production requirement.
            components.append(
                {
                    "type": "library",
                    "name": name,
                    "version": "unknown",
                    "purl": None,
                    "license": {"expression": "unknown"},
                    "description": "Declared dependency not installed in this environment",
                }
            )
            continue
        components.append(
            {
                "type": "library",
                "name": dep["name"],
                "version": dep["version"],
                "purl": _purl(dep["name"], dep["version"]),
                "license": {
                    "expression": dep["license"],
                }
                if dep.get("license")
                else None,
                "review": _classify(dep.get("license", "")),
            }
        )
    # Native libraries bundled inside the cryptography wheel. Not resolvable
    # from metadata; recorded explicitly so the SBOM does not imply the wheel
    # is pure Python.
    components.append(
        {
            "type": "library",
            "name": "openssl (native, bundled in cryptography wheel)",
            "version": "unknown",
            "purl": None,
            "description": NATIVE_NOTE,
        }
    )
    components.append(
        {
            "type": "library",
            "name": "rust (native, bundled in cryptography wheel)",
            "version": "unknown",
            "purl": None,
            "description": NATIVE_NOTE,
        }
    )
    return components


def sbom() -> dict:
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": "urn:uuid:repo-local",
        "version": 1,
        "metadata": {
            "timestamp": provenance()["generated_at"],
            "tools": [{"tool": {"name": "MISSASI.tools.sbom"}}],
            "component": {
                "type": "application",
                "name": "MISSASI",
                "version": provenance().get("commit") or "unknown",
            },
        },
        "components": _components(),
        "dependencies": [
            {"ref": _purl(d["name"], d["version"]), "dependsOn": []}
            for d in python_dependencies()
            if d.get("version")
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=ROOT / "validation")
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "sbom.json", sbom())
    print(f"SBOM components: {len(sbom()['components'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
