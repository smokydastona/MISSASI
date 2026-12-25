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
| 1 | [f-io/LIVI](https://github.com/f-io/LIVI) | Does its projection, audio, video, and multi-display design fit the selected Pi hardware and licenses? | source audit required | pending |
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

## Current decision

Phase 0 does not add runtime dependencies. The existing Kenpi contracts, capability register, Godwit vendoring boundary, and host-only verification remain the controlling architecture until the ten reviews and the hardware bill of materials are complete.
