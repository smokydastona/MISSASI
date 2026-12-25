# MISSASI

**A safety-first automotive operating system foundation with the Kenpi service.**

MISSASI vendors the Godwit Linux/Automotive Grade Linux foundation under
[`missasi/godwit/`](missasi/godwit/). Kenpi remains the Python backend, package,
CLI, and systemd service name for compatibility. MISSASI does not change the
Kenpi service boundary: the default service is headless, loopback-only, and
read-only for status.

## Product boundary

MISSASI/Godwit provides an optional operating-system, deployment, HMI, board,
dial, radio, voice, and navigation foundation. Kenpi is a separate headless
service integrated into that foundation. Kenpi-owned code stays outside the
vendored `missasi/godwit/` tree.

The shipped dashboard and resource pack provide visual/UI assets only. They do
not establish compatibility with a camera, vehicle, display, touch panel, GPIO,
UART, or any other hardware.

The optional Android application is a diagnostic and control companion for the
authenticated gateway. It is not a Kenwood display adapter and does not create
a physical display or touch path.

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

- **Independent recording:** Camera recording must continue if Kenpi crashes,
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
[`kenpi/ui/resource-packs/missasi-default.zip`](kenpi/ui/resource-packs/missasi-default.zip).
It contains 60 PNG files: 30 visual dashboard elements and 30 animation frames,
plus `manifest.toml` and replacement guidance. The manifest defines safe asset
paths, declared dimensions, element names, and animation frame metadata.

The pack is packaged in the Python wheel and is served by the local API at
`/static/missasi-default.zip`. Replacement assets must preserve the manifest
paths and dimensions. Semantic and accessibility text remains HTML; the PNG
pack controls the visual skin, icons, panels, states, and animation frames.
This is a visual/UI-only contract, not a hardware compatibility claim. See
[`docs/missasi-integration.md`](docs/missasi-integration.md).

## Development

Requires Python 3.11 or newer. Install and run the host-only checks:

```sh
python -m pip install -e '.[dev]'
ruff format --check kenpi tests
ruff check kenpi tests
python -m compileall -q kenpi tests
python -m unittest discover -v
```

Run the local status dashboard with:

```sh
kenpi --config config/kenpi.example.toml
```

The read-only Android companion is in [`android/`](android/). See
[Android companion](docs/android-companion.md). The optional voice/AI assistant
and diagnostics engine can be enabled with
`kenpi-features enable assistant`; see [Assistant](docs/assistant.md).

The independent auxiliary controller firmware is in [`firmware/`](firmware/).
It has no default GPIO assignments; see [`firmware/README.md`](firmware/README.md).

## Documentation

- [MISSASI integration and resource packs](docs/missasi-integration.md)
- [Architecture](docs/architecture.md)
- [API](docs/api.md)
- [Deployment](docs/deployment.md)
- [Evidence and validation](docs/evidence-and-validation.md)
- [Testing](docs/testing.md)
- [Security](docs/security.md)
- [Head-unit profiles](docs/head-units.md)
- [Android companion](docs/android-companion.md)

## CI and evidence

CI runs Python checks, builds the wheel, verifies package contents including the
resource pack, checks deployment files, runs firmware host tests, and runs the
Android JVM/gateway-interoperability checks where configured. These jobs do not
build or run against real camera, Kenwood, Raspberry Pi, vehicle, or ESP32
hardware. Physical acceptance gates remain unverified.

## Project principle

**MISSASI provides the foundation. Kenpi adds headless status, optional control,
and visibility. The camera records independently.**
