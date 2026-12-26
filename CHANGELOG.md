# Changelog

## Unreleased

### Added

- Documented MISSASI as the visible product and operating-system identity while
  retaining MISSASI as the Python package, CLI, backend, and systemd service name.
- Documented the vendored Godwit boundary at `missasi/godwit/`.
- Shipped the deterministic `missasi-default.zip` PNG resource pack with 30
  visual dashboard elements, 30 animation frames, `manifest.toml`, and
  replacement guidance.
- Packaged the resource archive in the Python wheel and exposed it through the
  loopback-only `/static/missasi-default.zip` route.

### Documentation and safety

- Documented safe resource-pack paths, declared dimensions, animation metadata,
  and the replacement contract.
- Clarified that the resource pack is visual/UI-only and provides no evidence of
  camera, vehicle, GPIO, UART, display, touch, or Raspberry Pi compatibility.
- Preserved the default-off, loopback-only, read-only service boundary and the
  independent-camera-recording invariant.
- Clarified the difference between implemented server-side WebSocket support,
  local event polling, and unverified field/client integration.

### Status

The project remains **NOT PRODUCTION READY**. No documentation, test, mock,
build, open port, or packaged artifact establishes physical hardware acceptance.
