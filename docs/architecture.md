# Architecture status

## MISSASI ownership boundaries

MISSASI is the complete custom TrailCurrent Raspberry Pi OS head unit. Godwit
is the vendored Linux/Automotive Grade Linux foundation and remains traceable to
upstream. MISSASI runs inside MISSASI as the headless Python backend service and
camera/vehicle gateway. MISSASI-owned code stays outside `missasi/godwit/`.

Essential automotive functions use deterministic service contracts. Audio,
radio, navigation, projection, camera, vehicle observation, physical controls,
power supervision, and update handling must report typed state and explicit
failure. They must not require an AI model, a network service, or the Android
companion to operate.

The optional AI computer uses a separate authenticated local intent boundary.
It can request declared actions such as selecting a source or destination, but
it cannot call internal transports directly or issue arbitrary vehicle writes.
The dashcam recording path and reverse-camera safety path remain independent of
MISSASI, MISSASI UI failure, and AI availability.

The machine-readable capability and evidence register is
`validation/register.toml`. It records implementation status separately from
physical evidence. Host tests cannot promote a hardware capability beyond E0.

## Current implementation

The Python package uses replaceable interfaces and separates core policy from
device integrations:

- `MISSASI.core`: strict TOML configuration, evidence/capability models, errors,
  and operation results that distinguish transmission, response, acknowledgement,
  and independent verification.
- `MISSASI.platform`: deterministic service lifecycle and typed state contracts for audio, radio, navigation, camera, vehicle observation, and power supervision. These contracts report state only and do not open hardware transports.
- `MISSASI.camera`: transport and codec protocols, explicit command classification,
  session-provider contract, an orchestration service that rejects unknown
  commands, requires E4 evidence and payload validation, serializes requests,
  checks optional session snapshots, requires user initiation for writes, and a transport-independent
  lifecycle state machine with explicit recovery and shutdown transitions.
- `MISSASI.video` and `MISSASI.media`: transport-independent interfaces for live
  frames and camera files/playback.
- `MISSASI.services`: serialized startup and reverse-order shutdown for managed
  services, including partial startup, cancellation-safe cleanup, and preserved
  startup/rollback failures. The CLI uses this coordinator.
- `MISSASI.api` and `MISSASI.ui`: a loopback-only read-only HTTP API and a dashboard
  that displays service-reported states without mock data, clears values after
  failed refreshes, and flags stale data when no successful refresh has landed
  within 2.5x the refresh interval. IPv4 and IPv6 loopback are supported; request
  concurrency and socket waits are bounded. The dashboard is plain HTML/CSS/JS
  intended to run on any HDMI+touch display; it does not assume or claim physical
  head-unit compatibility, which remains unverified.
- `android`: optional diagnostic/control companion. Polling stops when its
  activity stops, and obsolete snapshots are discarded.

The camera lifecycle state machine only records caller-reported phases; it does
not discover, connect to, authenticate with, retry, or shut down a camera
transport. These are real interfaces and safety checks, not implementations of
the camera's undocumented protocol, a video decoder, physical UART, full camera
control UI, or display transport. Camera and hardware features remain disabled/not
verified.

## Intended data flow

UI/API clients will call independent camera-control, live-preview, media, health,
and vehicle services. The camera adapter owns its verified transport; a versioned
codec and session provider own protocol/authentication. The preview pipeline is
separate from downloaded-media playback. The vehicle controller communicates
over UART and coordinates Pi availability only. No path in the current software
can switch camera power.

## Runtime and dependencies

MISSASI packages the visual dashboard contract through `MISSASI.ui.resource-packs/`; the
PNG pack is UI-only and does not implement a hardware path.

The package declares `cryptography>=43` for authenticated keys, TLS and gateway
security and `httpx>=0.27` for optional media integrations. Python 3.11+ is required;
the default loopback status path remains narrow and does not activate optional hardware. The development extra pins Ruff for formatting/linting; CI
also compiles the package and runs `unittest` on Python 3.11 and 3.12. The
read-only status server/UI and supervised installation resources are implemented.
Camera operations, ESP32 firmware, and physical display integration remain
unverified.

## Fault isolation

Services have explicit asynchronous start/stop contracts. The coordinator stops
partially started and fully started services in reverse order when startup fails.
Stop operations finish even if their caller is cancelled; errors retain both
startup and cleanup causes. Transport requests are bounded by explicit timeouts.
Device-specific services must report failure without converting a generic
response into an acknowledged or verified state. The Pi, app, and ESP32 are not
permitted to become prerequisites for normal dashcam recording.

## Baseline comparison

On 2026-11-07, fetched `main` and the initial Copilot checkout both resolved to
`a0e7d9977077a4554c60523d6c1e4c61cbd11e16`, also their merge base. Both-direction
logs and file diffs were empty; there were no divergent files to merge or reject.
The unchanged baseline passed 33 host tests. This replaces the earlier assumption
of divergence with an exact comparison; no merge was performed.

The existing source contracts are retained but are not counted as implemented
camera, preview, media, or hardware-control features. They cannot acquire a real
driver solely from software tests. Independent platform observation, safety,
status, lifecycle, and deployment work is implemented without enabling those
blocked paths.

## Product boundary: Pi-first head unit

MISSASI is the primary head unit. It owns the complete in-vehicle experience:

- touchscreen UI;
- camera and media surfaces;
- vehicle state and diagnostics;
- navigation;
- local voice assistant;
- health and recovery;
- local pairing approval;
- local safety interlocks.

The Pi must operate without the Android app, without a network, and without an
AI model. The Android companion is not a prerequisite for recording, camera
control, vehicle observation, or safety.

## MISSASI Remote

The Android app is not a second head unit. It is the secure remote companion
and recovery client. Its retained responsibilities are:

- pairing and re-pairing;
- Android Keystore P-256 device identity;
- encrypted credential storage;
- pinned TLS;
- WireGuard setup and status;
- remote status and health;
- alerts;
- remote diagnostics;
- assistant access;
- emergency and recovery actions;
- device revocation and local unpairing.

The Android app should not grow new full dashboard screens for camera, vehicle,
navigation, or media. It consumes the authenticated gateway schemas and does not
contain vehicle or camera business logic.

## MISSASI Core service ownership

Shared behavior belongs in Python/core services, not directly in the Pi UI or
Android UI:

- vehicle state and diagnostics;
- camera/media adapters;
- assistant;
- health and recovery;
- pairing and device registry;
- gateway/API;
- operation broker and event schemas.

The Pi touchscreen UI and the Android remote client are presentation adapters
over these core services. The gateway remains the security boundary.

## MISSASI MCP

A controlled MCP server is the automation and AI/operator boundary. It is not
an unrestricted shell or hardware control surface. It starts in stdio mode and
must not bypass device scopes, gateway authentication, operation classification,
explicit confirmation, rate limits, safe mode, audit logging, or secret redaction.

Initial tool groups:

- status and diagnostics;
- WireGuard status;
- device registry inspection;
- backup status and verification;
- assistant queries;
- safe operation invocation.

Development-only tools may run targeted tests, lint, compile checks, audits, SBOM
generation, and validation report inspection. They must not silently modify
source files, commit, push, install packages, or flash hardware.

See also [research corpus](research-corpus.md).

## Decision records

See [docs/adr/](adr/README.md) for the accepted designs and current implementation status for WebSocket push, Android pairing, the WireGuard remote gateway, and backup/restore. Server-side and CI-tested portions remain distinct from field validation. The MISSASI resource pack is a packaged visual/UI layer, not a hardware integration.
