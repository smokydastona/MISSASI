"""Development-focused MCP tools (bounded, read-only execution)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from MISSASI.mcp.policy import redact


def _run(argv: list[str], timeout: int = 120) -> dict:
    try:
        done = subprocess.run(
            argv, capture_output=True, text=True, timeout=timeout, cwd=str(Path.cwd())
        )
    except subprocess.TimeoutExpired:
        return {"exit_code": 124, "stdout": "", "stderr": "timed out"}
    return {
        "exit_code": done.returncode,
        "stdout": done.stdout[-4000:],
        "stderr": done.stderr[-4000:],
    }


def register(server) -> None:
    server.tool(
        "run_compile_check",
        "Compile MISSASI and tests with python -m compileall.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(
            _run([sys.executable, "-m", "compileall", "-q", "MISSASI", "tests"])
        ),
    )
    server.tool(
        "run_targeted_tests",
        "Run a unittest module or test name.",
        {
            "type": "object",
            "properties": {"target": {"type": "string"}},
            "required": ["target"],
            "additionalProperties": False,
        },
        lambda target: redact(
            _run([sys.executable, "-m", "unittest", target, "-v"], timeout=300)
        ),
        read_only=False,
    )
    server.tool(
        "run_python_lint",
        "Run ruff check on MISSASI and tests.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(_run(["ruff", "check", "MISSASI", "tests"])),
    )
    server.tool(
        "run_dependency_audit",
        "Run the MISSASI dependency audit in strict mode.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(
            _run(
                [
                    sys.executable,
                    "-m",
                    "MISSASI.tools.audit",
                    "--strict",
                    "--output",
                    "validation",
                ]
            )
        ),
        read_only=False,
    )
    server.tool(
        "generate_sbom",
        "Generate the CycloneDX SBOM.",
        {"type": "object", "properties": {}, "additionalProperties": False},
        lambda: redact(
            _run([sys.executable, "-m", "MISSASI.tools.sbom", "--output", "validation"])
        ),
        read_only=False,
    )
