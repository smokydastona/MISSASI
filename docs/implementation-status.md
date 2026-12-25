# Implementation status

Labels: IMPLEMENTED (code + tests), INTEGRATED (wired into `main`),
HARDWARE-VERIFIED (never reached, nothing is above E0), BLOCKED (needs evidence).

| Capability | Status |
| --- | --- |
| Event bus, replay route | IMPLEMENTED, INTEGRATED (coordinator, vehicle link, safe mode) |
| Safe mode | IMPLEMENTED, INTEGRATED |
| Vehicle framing/link | IMPLEMENTED, INTEGRATED; hardware BLOCKED (ESP32 revision and pins) |
| Local media library and routes | IMPLEMENTED, INTEGRATED |
| Head-unit registry | IMPLEMENTED, INTEGRATED |
| Release bundle, OS image | Built in CI; not booted on hardware |
| Camera transport, session, commands | Safety gate only; BLOCKED (no A810 Lite evidence) |
| Live preview | Buffer only; BLOCKED |
| WebSocket push | IMPLEMENTED server-side, unit/integration tested; local dashboard/API clients use event polling; no field or client integration is verified (ADR 0001) |
| Pairing, per-device credentials, revocation (Pi side) | IMPLEMENTED; Python and Android `:core` INTEGRATION_VERIFIED against each other in CI (ADR 0002) |
| Authenticated remote gateway (WireGuard) | INTEGRATION_VERIFIED in CI (userspace wireguard-go, network namespaces; no kernel module, no phone, no WAN) (ADR 0003) |
| Backup/restore | INTEGRATION_VERIFIED (local USB; SFTP against a real OpenSSH server on loopback only); scheduled via `kenpi-backup.timer` (ADR 0004) |
| Android companion app (Keystore key, QR/paste pairing, pinned TLS, token refresh, WebSocket resume, Compose UI) | IMPLEMENTED; `:core` INTEGRATION_VERIFIED against the real gateway; app UI compiles in CI but has no emulator/device run, so not HARDWARE_VERIFIED |
| MISSASI PNG resource pack | IMPLEMENTED, packaged in wheel and served at `/static/missasi-default.zip`; visual/UI-only, no hardware evidence |
| Kenwood DMX5710S display/touch | BLOCKED, unverified; optional legacy presentation target, not the MISSASI default interface |

## Register (generated from `validation/register.toml`)

<!-- register:begin -->
| Capability | Implementation | Hardware | Evidence | Missing |
| --- | --- | --- | --- | --- |
| camera_control | blocked | yes | E0 | A810 Lite transport, pairing/auth, and command evidence (E3 capture) |
| live_preview | blocked | yes | E0 | Observed A810 Lite stream URL, codec and auth; buffer and metrics are implemented |
| media_access | partial | yes | E0 | Camera file listing/download protocol; local library is implemented |
| kenwood_touchscreen | blocked | yes | E0 | Physical DMX5710S display and touch-return validation |
| vehicle_power_coordination | partial | yes | E0 | Verified ESP32-S3 board revision, pinout and bench electrical test |
| audio_routing | partial | no | E0 | Concrete audio adapter, PipeWire integration, and hardware output validation |
| platform_state_contracts | complete | no | E0 | - |
| terrestrial_radio | blocked | yes | E0 | SI4735 controller selection, tuner wiring, and bench reception test |
| offline_navigation | blocked | yes | E0 | Map renderer, routing engine, GPS receiver, and offline map validation |
| phone_projection | blocked | yes | E0 | Actual Android Auto and CarPlay transport and phone compatibility test |
| parking_camera | blocked | yes | E0 | Verified camera input, reverse trigger, low-latency path, and stale-frame handling |
| surround_view | blocked | yes | E0 | Four-camera calibration, synchronization, stitching, and performance validation |
| vehicle_observation | partial | yes | E0 | Bench validation of passive OBD-II/CAN observation and vehicle-specific decoding |
| physical_controls | blocked | yes | E0 | Rotary-control firmware, steering-wheel input path, and physical input test |
| power_supervision | partial | yes | E0 | Verified board revision, protected ignition sensing, brownout, watchdog, and shutdown test |
| update_rollback | blocked | no | E0 | Selected image update system with signed artifacts and interrupted-update rollback test |
| ai_intent_gateway | partial | no | E0 | Typed local intent API that remains unavailable without the AI computer and cannot issue arbitrary vehicle writes |
| head_unit_registry | complete | no | E0 | - |
| read_only_api | complete | no | E0 | - |
| research_corpus | complete | no | E0 | - |
<!-- register:end -->

Verdict: **NOT PRODUCTION READY**. Nothing is hardware-verified.
