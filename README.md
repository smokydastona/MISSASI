# MISSASI

[Open the MISSASI GitHub Pages simulator](https://smokydastona.github.io/MISSASI/)

**A safety-first automotive operating system foundation with the MISSASI service.**

MISSASI is the complete custom TrailCurrent Raspberry Pi OS head unit. It vendors
the TrailCurrent Godwit foundation under [`missasi/godwit/`](missasi/godwit/) for
the Linux/Automotive Grade Linux OS, deployment, HMI, board layers, dial firmware,
radio tools, CAD, and image integration. MISSASI remains the Python backend,
package, CLI, and systemd service name integrated into the MISSASI image.

## Product boundary

MISSASI/Godwit provides an operating-system, deployment, HMI, board, dial, radio,
voice, and navigation foundation. MISSASI is a separate headless service integrated
into that foundation. MISSASI-owned code stays outside the vendored
`missasi/godwit/` tree.

The shipped dashboard and resource pack provide visual/UI assets only. They do not
establish compatibility with a camera, vehicle, display, touch panel, GPIO,
UART, or any other hardware.

The optional Android application is **MISSASI Remote**, a secure remote companion
and recovery client for the authenticated gateway. It is not a second head unit;
the Raspberry Pi owns the complete in-vehicle experience.

## MISSASI Interactive Simulator

A browser-based interactive simulation of the MISSASI head unit and MISSASI Remote
companion is published from `main` via GitHub Pages:

- https://smokydastona.github.io/MISSASI/

The simulator opens directly into the consumer-facing SassyGlass MISSASI OS. A small Developer control reveals MISSASI Remote, Design Studio, Miss Sassy Animation Laboratory and Engineering Laboratory. It is a development, demonstration, design-validation and testing environment only; it does not verify hardware or promote any capability evidence level. Source lives under `simulator/`.

## Current status

The repository contains a Python service foundation, loopback-only read-only
status API, dashboard, safety policies, optional gateway and assistant features,
and host-independent tests. The default service does not control a camera or
vehicle. Camera protocol behavior, preview, media access, physical display
delivery, vehicle hardware, and Raspberry Pi deployment remain unverified.

The project is **NOT PRODUCTION READY**. Tests, mocks, builds, open ports,
packaged artifacts, and documentation do not count as physical hardware
acceptance.

## Safety invariants

- **Independent recording:** Camera recording must continue if MISSASI crashes,
  loses power, reboots, disconnects, or becomes unavailable.
- **No invented protocol:** No endpoint, port, command, authentication flow, or
  stream format is supported until observed and reproduced on the target camera.
- **No hardware activation by installation:** Installation does not enable GPIO,
  UART, camera access, camera power control, or vehicle transports.
- **Default-off optional features:** Gateway, pairing, remote access, backups,
  assistant, diagnostics, camera transports, and vehicle transports require
  explicit configuration or remain unavailable.
- **Evidence-backed status:** Camera, display, vehicle, and deployment claims
  require independent evidence from the actual hardware.
- **Secret hygiene:** Never commit credentials, private keys, packet captures,
  private media, or unredacted logs.

## MISSASI default PNG resource pack

The shipped visual pack is
[`MISSASI/ui/resource-packs/missasi-default.zip`](MISSASI/ui/resource-packs/missasi-default.zip).
It is a UI-only archive with 30 PNG elements, 30 animation frames, and
`manifest.toml`. It is packaged in the wheel and served at
`/static/missasi-default.zip`. It does not implement any hardware path.

## Development

Requires Python 3.11 or newer. Install and run the host-only checks:

```sh
python -m pip install -e '.[dev]'
ruff format --check MISSASI tests
ruff check MISSASI tests
python -m compileall -q MISSASI tests
python -m unittest discover -v
```

Run the local status dashboard with:

```sh
MISSASI --config config/MISSASI.example.toml
```

The Android remote client is in [`android/`](android/). See
[Android companion](docs/android-companion.md). It should remain a focused
secure remote and recovery client, not a full dashboard. The optional voice/AI assistant
and diagnostics engine can be enabled with
`MISSASI-features enable assistant`; see [Assistant](docs/assistant.md).

The independent auxiliary controller firmware is in [`firmware/`](firmware/).
It has no default GPIO assignments; see [`firmware/README.md`](firmware/README.md).

## Documentation

- [MISSASI integration and resource packs](docs/missasi-integration.md)
- [Architecture](docs/architecture.md)
- [API](docs/api.md)
- [Deployment](docs/deployment.md)
- [Evidence and validation](docs/evidence-and-validation.md)
- [Security](docs/security.md)
- [Android companion](docs/android-companion.md)
- [Testing](docs/testing.md)
- [Full system audit](docs/audit/FULL_SYSTEM_AUDIT.md)
- [Feature matrix](docs/audit/FEATURE_MATRIX.md)
- [Hardware validation](docs/audit/HARDWARE_VALIDATION.md)

## CI and evidence

CI runs Python checks, builds the wheel, verifies package contents including the
resource pack, checks deployment files, runs firmware host tests, and runs the
Android JVM/gateway-interoperability checks where configured. These jobs do not
build or run against real camera, Raspberry Pi, vehicle, or ESP32 hardware.
Physical acceptance gates remain unverified.

## Project principle

**MISSASI is the head unit. MISSASI adds headless backend services inside MISSASI.
The camera records independently.**
