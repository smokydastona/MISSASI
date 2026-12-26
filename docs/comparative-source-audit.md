# MISSASI comparative source-code audit

Status: Phase 0 audit structure. No external project is an approved dependency and no external source is copied by this document.

## Purpose

This document records source-level review of candidate projects before MISSASI adopts a dependency, copies an algorithm, or creates an isolated service. The review is evidence for engineering decisions, not a license opinion and not proof of Raspberry Pi, vehicle, camera, or display compatibility.

## Review rules

1. Pin every reviewed project to a repository commit or release.
2. Cite exact files, classes, functions, build targets, and license notices.
3. Separate executable reuse, library dependency, isolated service, design reference, and rejection.
4. Record hardware and protocol assumptions separately from software behavior.
5. Treat GPL, AGPL, LGPL, missing, and unclear licenses as reference-only until a separate integration strategy is approved.
6. Do not promote a capability above E0 from documentation, mocks, screenshots, or host-only tests.
7. Preserve the MISSASI boundaries: Godwit remains vendored under `missasi/godwit/`; Kenpi remains a headless service; safety-critical camera and power paths remain independent.

## Priority audit matrix

| Rank | Project | MISSASI decision question | Initial reuse posture | Audit status |
|---:|---|---|---|---|
| 1 | [f-io/LIVI](https://github.com/f-io/LIVI) | Does its projection, audio, video, and multi-display design fit the selected Pi hardware and licenses? | source audit required | reviewed |
| 2 | [mrmees/openauto-prodigy](https://github.com/mrmees/openauto-prodigy) | Which Qt/QML, wireless Android Auto, Bluetooth calling, and plugin boundaries are reusable or only referential? | source audit required | pending |
| 3 | [trailcurrentoss/TrailCurrentGodwit](https://github.com/trailcurrentoss/TrailCurrentGodwit) | Which HMI, board, dial, radio, and image layers are already present in the pinned vendored snapshot? | vendored snapshot; preserve attribution | pending |
| 4 | [RobDeGeorge/OCTAVE](https://github.com/RobDeGeorge/OCTAVE) | Can telemetry, trip recording, simulation, and dashboard patterns inform Kenpi without importing UI ownership? | design reference first | pending |
| 5 | [BoostedMoose/v-link](https://github.com/BoostedMoose/v-link) | Which vehicle-data and OEM-style integration patterns are compatible with read-only defaults? | design reference first | pending |
| 6 | [pipewire/pipewire](https://gitlab.freedesktop.org/pipewire/pipewire) and [pipewire/wireplumber](https://gitlab.freedesktop.org/pipewire/wireplumber) | Can one central graph provide deterministic audio focus, mixing, device recovery, and diagnostics? | platform dependency candidate | pending |
| 7 | [COVESA/vehicle_signal_specification](https://github.com/COVESA/vehicle_signal_specification) and [eclipse-kuksa/kuksa-databroker](https://github.com/eclipse-kuksa/kuksa-databroker) | Is a standard signal model useful without making unrestricted vehicle writes possible? | schema/reference candidate | pending |
| 8 | [opencardev/crankshaft](https://github.com/opencardev/crankshaft) | Which image, boot, kiosk, and diagnostic collector behavior can be reproduced without inheriting obsolete assumptions? | design reference first | pending |
| 9 | [GStreamer/gstreamer](https://github.com/GStreamer/gstreamer) | Which low-latency decode, buffering, and hardware-acceleration path supports the independent camera boundary? | platform dependency candidate | pending |
| 10 | [rauc/rauc](https://github.com/rauc/rauc) | Can signed transactional updates and rollback fit the selected Raspberry Pi OS image layout? | platform dependency candidate | pending |

## Required record for each project

Each completed review must add a subsection with this structure:

- Reviewed commit or release:
- License and relevant notices:
- Build system and target architecture:
- Relevant files and symbols:
- Runtime and IPC boundary:
- Hardware assumptions:
- Security and failure behavior:
- MISSASI integration location:
- Reuse classification:
- Tests or evidence required:
- Rejected alternatives:

`pending` means that the repository has been registered as a research target but its source has not yet been reviewed in this workspace. It must not be described as compatible, adopted, or verified.

## Integration decision vocabulary

- **Adopted dependency:** included through a pinned, reviewed build or package dependency.
- **Isolated service:** runs as a separate process with an explicit API and failure boundary.
- **Reimplemented behavior:** behavior is independently implemented from documented requirements; no source is copied.
- **Design reference:** informs architecture or testing only.
- **Reference-only:** source may be inspected, but code is not copied or linked into the MIT-oriented product.
- **Rejected:** unsuitable for license, security, maintenance, platform, or product-boundary reasons.

## Audit: LIVI

Reviewed commit or release:
- Repository `https://github.com/f-io/LIVI`, branch `main` as retrieved on 2026-12-25.

License and relevant notices:
- GPL-3.0 license declared in the repository header and `LICENSE`. Copyleft: reference-only under MISSASI's MIT-oriented policy. A separate integration strategy would be required before any code is copied or linked.

Build system and target architecture:
- Rust application built with Cargo, packaged with `cargo xtask`.
- Native binaries for Linux x86_64/arm64, macOS arm64/x64, Android arm64, iOS arm64.
- Raspberry Pi OS Trixie (Debian 13) listed as tested for Pi Zero 2 W, Pi 3, Pi 4, CM 4, Pi 5 and CM 5.
- Build dependencies include GStreamer, OpenSSL, Wayland, libseat/libinput/libgbm, BlueZ, hostapd, nftables, iw, rfkill, Avahi, PulseAudio utilities.

Relevant files and symbols:
- `native/` — Rust core, audio pipeline, projection, and API.
- `android/` — Android application package.
- `scripts/install/install.sh` — distribution installer.
- `API.md` — COVESA VSS 6.1 over VISS 3.3 vehicle API over WebSocket and HTTPS with JWT tokens.
- `LIVI-OS.md` — embedded LIVI OS build.

Runtime and IPC boundary:
- Native CarPlay and Android Auto implementation with wired and wireless sessions.
- Vehicle API publishes/submits COVESA VSS signals over WebSocket and HTTPS.
- Multi-session support for multiple connected phones.
- HTTP update endpoint at `http://livi.local` and `:8080`.

Hardware assumptions:
- Bluetooth and Wi-Fi interfaces for wireless CarPlay/Android Auto.
- USB port for wired sessions.
- GNSS receiver on serial port, NMEA-0183, optional u-blox UBX polling.
- RTL-SDR (RTL2832U with R820T2) or Raontech DAB+ sticks.
- VA-API driver for optional hardware video decode.

Security and failure behavior:
- MFi authentication required for CarPlay accessory side; certificate import is not bundled or distributed.
- AirPlay PTP ports are bound only while streaming, with local-clock fallback.
- Wireless Android Auto internet sharing is over Bluetooth because Google limits Wi-Fi internet during wireless Auto.

MISSASI integration location:
- Design reference for projection, radio, GPS, multi-display, and DSP architecture.
- Not a MISSASI dependency; GPL-3.0 prevents code adoption under the current policy.

Reuse classification:
- Reference-only.

Tests or evidence required:
- Raspberry Pi 5 bench test for projection latency, audio underrun, radio reception, and GPS fix.
- Wireless session pairing and reconnection with actual phones.
- MFi authentication path and certificate handling.

Rejected alternatives:
- None yet.

## Current decision

Phase 0 does not add runtime dependencies. The existing Kenpi contracts, capability register, Godwit vendoring boundary, and host-only verification remain the controlling architecture until the remaining nine reviews and the hardware bill of materials are complete.
