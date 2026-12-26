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
7. Preserve the MISSASI boundaries: Godwit remains vendored under `missasi/godwit/`; MISSASI remains a headless service; safety-critical camera and power paths remain independent.

## Priority audit matrix

| Rank | Project | MISSASI decision question | Initial reuse posture | Audit status |
|---:|---|---|---|---|
| 1 | [f-io/LIVI](https://github.com/f-io/LIVI) | Does its projection, audio, video, and multi-display design fit the selected Pi hardware and licenses? | source audit required | reviewed |
| 2 | [mrmees/openauto-prodigy](https://github.com/mrmees/openauto-prodigy) | Which Qt/QML, wireless Android Auto, Bluetooth calling, and plugin boundaries are reusable or only referential? | source audit required | reviewed |
| 3 | [trailcurrentoss/TrailCurrentGodwit](https://github.com/trailcurrentoss/TrailCurrentGodwit) | Which HMI, board, dial, radio, and image layers are already present in the pinned vendored snapshot? | vendored snapshot; preserve attribution | reviewed |
| 4 | [RobDeGeorge/OCTAVE](https://github.com/RobDeGeorge/OCTAVE) | Can telemetry, trip recording, simulation, and dashboard patterns inform MISSASI without importing UI ownership? | design reference first | reviewed |
| 5 | [BoostedMoose/v-link](https://github.com/BoostedMoose/v-link) | Which vehicle-data and OEM-style integration patterns are compatible with read-only defaults? | design reference first | reviewed |
| 6 | [pipewire/pipewire](https://gitlab.freedesktop.org/pipewire/pipewire) and [pipewire/wireplumber](https://gitlab.freedesktop.org/pipewire/wireplumber) | Can one central graph provide deterministic audio focus, mixing, device recovery, and diagnostics? | platform dependency candidate | reviewed |
| 7 | [COVESA/vehicle_signal_specification](https://github.com/COVESA/vehicle_signal_specification) and [eclipse-kuksa/kuksa-databroker](https://github.com/eclipse-kuksa/kuksa-databroker) | Is a standard signal model useful without making unrestricted vehicle writes possible? | schema/reference candidate | reviewed |
| 8 | [opencardev/crankshaft](https://github.com/opencardev/crankshaft) | Which image, boot, kiosk, and diagnostic collector behavior can be reproduced without inheriting obsolete assumptions? | design reference first | reviewed |
| 9 | [GStreamer/gstreamer](https://github.com/GStreamer/gstreamer) | Which low-latency decode, buffering, and hardware-acceleration path supports the independent camera boundary? | platform dependency candidate | reviewed |
| 10 | [rauc/rauc](https://github.com/rauc/rauc) | Can signed transactional updates and rollback fit the selected Raspberry Pi OS image layout? | platform dependency candidate | reviewed |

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



## Audit: OpenAuto Prodigy

- Reviewed source: `https://github.com/mrmees/openauto-prodigy`, README and repository layout retrieved 2026-12-25.
- License: GPL-3.0; reference-only under the current MISSASI policy.
- Architecture: C++/Qt 6 with QML shell, CMake/CTest, Android Auto protocol library in `libs/`, plugins in `src/`, web configuration panel, and an additive protobuf-over-TCP/WebSocket API.
- Relevant behavior: wireless Android Auto, Bluetooth A2DP/AVRCP and HFP, local media, equalizer, reconnect handling, dashboards/widgets, theming, and systemd installation on Raspberry Pi OS Trixie.
- MISSASI decision: use as a design reference for projection and plugin boundaries. Do not copy GPL code into the MIT-oriented MISSASI service. Its API and plugin model must not bypass MISSASI safety contracts.
- Evidence required: actual Pi 5/target display, phone compatibility, audio focus, reconnect, and failure-isolation tests.

## Audit: TrailCurrent Godwit

- Reviewed source: `https://github.com/trailcurrentoss/TrailCurrentGodwit`, README retrieved 2026-12-25; vendored snapshot is recorded in `missasi/README.md`.
- License: MIT with additional third-party notices; preserve `THIRD_PARTY_LICENSES.md` and upstream attribution.
- Architecture: Qt 6/Qt Quick direct-to-display HMI, dual rotary encoder support, board-specific OS layers, offline navigation bundles, FM/weather/SDR radio, voice assistant, dial firmware, CAD, and image build layers.
- Hardware assumptions: Radxa Dragon Q6A, Raspberry Pi CM5, Raspberry Pi 5, and Seeed RK boards with touch display and encoder peripherals.
- Safety limitation: upstream README explicitly describes the repository as WIP and demonstration-oriented; it says not to use it in a vehicle. No claim of commercial readiness is imported into MISSASI.
- MISSASI decision: retain the vendored boundary as the primary HMI/OS foundation. MISSASI code remains outside `missasi/godwit/`; upstream updates require attribution, license review, and target-board testing.
- Evidence required: Pi 5 boot, display/touch, encoder, offline map, radio, thermal, power, and recovery tests.

## Audit: OCTAVE

- Reviewed source: `https://github.com/RobDeGeorge/OCTAVE`, README retrieved 2026-12-25.
- License: GPL-3.0+; reference-only.
- Architecture: cross-platform car head unit with a browser/frontend layer, phone mirroring, live vehicle readings, a simulator, trip history, CSV export, trends, warnings, trouble codes, and configurable frontends. The README describes Windows, macOS, Linux, Raspberry Pi/Orange Pi, Android, and browser targets.
- Relevant behavior: records every reading of a drive, compares trends, exposes diagnostics, and supports a simulated vehicle for development.
- MISSASI decision: useful reference for trip/event schemas and simulator-driven UI testing. Do not copy GPL code. Keep MISSASI diagnostics deterministic and read-only by default; do not adopt code-clearing or vehicle-write behavior without a separate safety decision.
- Evidence required: vehicle-specific PID mapping, passive observation validation, trip-data privacy review, and simulator/replay conformance tests.

## Audit: V-Link

- Reviewed source: `https://github.com/BoostedMoose/v-link`, GitHub repository page and README retrieved 2026-12-25.
- License: GPL-3.0; reference-only.
- Architecture: Python/Raspberry Pi OS application with frontend/backend, optional custom V-Link HAT, CAN setup, uinput, updater, system component templates, and hardware test utilities.
- Relevant behavior: Android Auto/CarPlay-oriented OEM-style UI, live vehicle data, release updates/downgrades, commit-manifest checking, and controlled system-file replacement with backups.
- Security/failure behavior: updater refuses unexpected Pi models or damaged markers and keeps application files when archive validation fails; system configuration changes are backed up before replacement.
- MISSASI decision: reference updater and HAT integration patterns only. Do not copy GPL code. The system-component update model is relevant to a future RAUC/systemd design.
- Evidence required: updater interruption, downgrade, filesystem recovery, HAT electrical isolation, CAN read-only behavior, and Pi model matrix tests.

## Audit: PipeWire and WirePlumber

- PipeWire source: `https://gitlab.freedesktop.org/pipewire/pipewire`, README retrieved 2026-12-25.
- WirePlumber source: `https://github.com/PipeWire/wireplumber`, repository page and README summary retrieved 2026-12-25.
- Licenses: PipeWire is mostly MIT with documented exceptions; WirePlumber is MIT. Review component licenses before packaging.
- Architecture: PipeWire provides multimedia graph nodes, socket IPC, fd passing, ALSA/JACK/PulseAudio compatibility, graph inspection with `pw-top`, `pw-dump`, and `pw-dot`; WirePlumber is the modular PipeWire session/policy manager with a GObject-based high-level library and embedded-device custom session-manager support.
- MISSASI decision: strongest platform dependency candidate for centralized audio, but not yet adopted. The existing `MISSASI.audio.AudioFocusService` remains policy; a future adapter must translate leases into WirePlumber/PipeWire graph policy and surface underruns/device faults.
- Evidence required: Pi 5 audio graph, A2DP/HFP coexistence, navigation ducking, phone-call echo cancellation, USB disconnect recovery, latency, and amplifier mute sequencing.

## Audit: KUKSA Databroker and COVESA VSS

- Sources: `https://github.com/eclipse-kuksa/kuksa-databroker` and `https://github.com/COVESA/vehicle_signal_specification`, READMEs retrieved 2026-12-25.
- Licenses: KUKSA repository metadata identifies an Eclipse project; inspect the exact release license files before dependency adoption. VSS declares MPL-2.0.
- Architecture: KUKSA is a Rust gRPC broker for vehicle data points/signals with metadata, subscriptions, and CLI access; its CLI exposes both `get` and `set`, so write authority must be disabled or isolated for MISSASI. VSS defines a common vehicle-signal language independent of transport or serialization, with versioned releases and `.vspec` sources.
- MISSASI decision: VSS is a schema/reference candidate. KUKSA is an optional isolated broker candidate, not a direct replacement for MISSASI's read-only vehicle boundary. Any actuator path requires explicit authorization, typed allowlists, and vehicle-specific evidence.
- Evidence required: signal mapping, version pinning, read-only ACLs, stale-data semantics, transport failure behavior, and no-write regression tests.

## Audit: Crankshaft

- Reviewed source: `https://github.com/opencardev/crankshaft`, README retrieved 2026-12-25.
- License and implementation details: require source-level license review before reuse; current review is limited to repository README.
- Architecture: turnkey GNU/Linux distribution that transforms a Raspberry Pi into an Android Auto head unit.
- MISSASI decision: deployment and kiosk reference only. MISSASI already has its own Raspberry Pi OS image boundary and must not inherit an unreviewed distribution stack.
- Evidence required: current maintenance status, supported Pi generations, projection transport, boot/recovery behavior, and license inventory.

## Audit: GStreamer

- Reviewed source: `https://github.com/GStreamer/gstreamer`, README retrieved 2026-12-25.
- License: core is free software with plugin-specific licenses and optional (A)GPL dependencies; the README explicitly requires opt-in for some GPL-dependent plugins.
- Architecture: Meson/Ninja build, official modules under `subprojects/`, plugin graph, optional hardware acceleration and Qt/QML integration, and selectable static/dynamic plugin sets.
- MISSASI decision: platform dependency candidate for low-latency camera and media pipelines. Restrict plugins and record licenses in the SBOM; do not enable broad plugin sets by default. The reverse-camera path must remain independent from the 70mai stream pipeline.
- Evidence required: codec/driver availability on Pi 5, measured latency, frozen-frame detection, reconnect, resource limits, and plugin-license report.

## Audit: RAUC

- Reviewed source: `https://github.com/rauc/rauc`, GitHub repository page and README retrieved 2026-12-25.
- License: LGPL-2.1; integration requires a deliberate dynamic/system dependency strategy and license review.
- Architecture: Meson cross-build, host bundle creation/signing, target D-Bus service, cryptographic X.509 verification, A/B or asymmetric slots, bootloader integration, streaming, data migration, hooks, and QEMU tests.
- MISSASI decision: strong update/rollback candidate, but not yet adopted. Select the Pi bootloader/storage layout first. A/B updates need enough storage, boot-state support, watchdog integration, signed bundles, configuration migration, and recovery testing.
- Evidence required: interrupted install, signature rejection, power loss during update, rollback, data migration, recovery boot, and Pi storage endurance.

## Current decision

Phase 0 does not add runtime dependencies. The existing MISSASI contracts, capability register, Godwit vendoring boundary, and host-only verification remain the controlling architecture until the remaining nine reviews and the hardware bill of materials are complete.
