# MISSASI Remediation Roadmap

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Derived from:** FINDINGS_REGISTER.md (17 findings: 11 HIGH, 4 MEDIUM, 2 environment)  
**Status:** All phases planned; none implemented on main

---

## Phase 0 — Critical Blockers and Safety

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T0-01 | Fix parking camera freshness invalidation on signal loss/source change | H-001, H-002 | HIGH | YES | `MISSASI/camera/parking.py` | None | NONE |
| T0-02 | Validate and reject non-finite/future timestamps in parking camera frame reporting | H-002 | HIGH | YES | `MISSASI/camera/parking.py` | T0-01 | NONE |
| T0-03 | Implement firmware power supervision runtime adapter (input sampling, UART processing, state-machine update) | H-003 | HIGH | YES | `firmware/src/main.cpp`, `firmware/src/power_state_machine.cpp` | None | ESP32-S3 (Heltec V3) |
| T0-04 | Inject shutdown coordinator into production runtime; acknowledge only after acceptance | H-004 | HIGH | YES | `MISSASI/main.py`, `MISSASI/vehicle/link.py` | None | NONE |
| T0-05 | Require established, healthy link before ignition recovery to RUNNING; bounded connection timeout | H-005 | HIGH | YES | `firmware/src/power_state_machine.cpp` | T0-03 | ESP32-S3 |
| T0-06 | Reject non-finite voltage readings using math.isfinite(); add sensor-fault handling | H-006 | HIGH | YES | `MISSASI/vehicle/power.py` | None | NONE |
| T0-07 | Fix Android nullable ConnectivityManager dereference with Elvis early return | H-007 | HIGH | YES | `android/app/src/main/kotlin/com/MISSASI/companion/AppModel.kt:167-175` | None | NONE |
| T0-08 | Centralize RevokedException handling; clear session state; return to pairing | H-008 | HIGH | YES | `android/.../Session.kt`, `android/.../AppModel.kt` | None | NONE |
| T0-09 | Add stable protected signing key; distribute signed release APKs | H-010 | HIGH | YES | `android/app/build.gradle.kts`, `.github/workflows/android.yml`, `.github/workflows/bundle.yml` | None | NONE |
| T0-10 | Resolve cryptography ABI mismatch; run full pytest in CI-compatible environment | H-011 | HIGH | YES | `tests/test_broker.py`, `test_companion.py`, `test_devices.py`, `test_gateway.py`, `test_gateway_adversarial.py`, `test_remote.py`, `test_system_memory.py` | None | NONE |

**Phase 0 exit criteria:** All T0 tasks Definition of Done met; zero unresolved CRITICAL/HIGH findings; full test suite green in CI.

---

## Phase 1 — Camera Protocol Discovery

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T1-01 | Establish physical 70mai A810 Lite connectivity; document exact model, firmware version, network topology | Camera protocol evidence | HIGH | YES | N/A (experimental) | None | 70mai A810 Lite, authorized capture environment |
| T1-02 | Capture authorized official application communication; discover authentication and session establishment | Camera protocol evidence | HIGH | YES | N/A (experimental) | T1-01 | 70mai A810 Lite, official app |
| T1-03 | Discover settings retrieval and modification commands; implement independent settings readback | H-009 | HIGH | YES | `MISSASI/camera/` | T1-02 | 70mai A810 Lite |
| T1-04 | Discover live-preview transport; identify actual stream format, codec, resolution, frame rate | H-009 | HIGH | YES | `MISSASI/camera/`, `MISSASI/video/` | T1-03 | 70mai A810 Lite |
| T1-05 | Complete Camera Control Gate (GATE A): one authorized non-destructive setting change with independent readback | H-009 | HIGH | YES | `MISSASI/camera/` | T1-03 | 70mai A810 Lite |
| T1-06 | Complete Live Preview Gate (GATE B): actual stream reception, decoding, verified format, measured stability | H-009 | HIGH | YES | `MISSASI/camera/`, `MISSASI/video/`, `MISSASI/ui/` | T1-04 | 70mai A810 Lite, display |
| T1-07 | Complete Kenwood Control Gate (GATE C) where required: actual touchscreen interaction, event delivery, operation execution | H-009 | HIGH | YES | `MISSASI/ui/`, `MISSASI/camera/` | T1-06 | Kenwood touchscreen |

**Phase 1 exit criteria:** All three gates passed with physical evidence; camera protocol capability matrix and evidence provenance register published.

---

## Phase 2 — Core Platform Stabilization

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T2-01 | Consume declared config fields or remove them; align docs with implementation | M-003 | MEDIUM | NO | `MISSASI/core/config.py`, `docs/deployment.md` | T0-06 | NONE |
| T2-02 | Fix service dependency graph, timeouts, health registry, bounded task supervisor | Architecture | HIGH | YES | `MISSASI/services/coordinator.py`, `MISSASI/core/events.py` | T0-04 | NONE |
| T2-03 | Fix Android stale dashboard: apply events to state snapshot | Companion | HIGH | YES | `android/.../LiveChannel.kt:224-244`, `MainActivity.kt:146-157` | T0-07 | NONE |
| T2-04 | Complete WireGuard public key enrollment and tunnel configuration | Companion | HIGH | YES | `android/.../Pairer.kt:25-27`, `Api.kt:99-111`, `MISSASI/security/devices.py:325-332` | T0-08 | WireGuard gateway |
| T2-05 | Fix Android session isolation: cancel jobs, invalidate sessions, prevent stale writes on unpair | Companion | HIGH | YES | `AppModel.kt:130-145,185-197,299-306`, `Session.kt:59-76` | T0-08 | NONE |
| T2-06 | Fix Android manual diagnostics deduplication bypass for explicit sends | Companion | MEDIUM | NO | `AppModel.kt:185-196`, `MainActivity.kt:303-304` | T0-07 | NONE |

**Phase 2 exit criteria:** Configuration contract clean; service lifecycle bounded; Android companion stable and isolated.

---

## Phase 3 — Architectural Repair

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T3-01 | Establish explicit service dependency graph with declared dependencies, timeouts, health registry | Architecture | HIGH | YES | `MISSASI/services/coordinator.py` | T2-02 | NONE |
| T3-02 | Reduce coupling between Android companion and Python gateway session/channel state | Architecture | HIGH | YES | `android/`, `MISSASI/gateway/` | T2-05 | NONE |
| T3-03 | Stabilize interfaces between MISSASI-owned code and vendored Godwit components | Architecture | MEDIUM | NO | `MISSASI/`, `missasi/godwit/` | T3-01 | NONE |
| T3-04 | Eliminate redundant implementations (duplicate config, protocol, vehicle adapters) | Architecture | MEDIUM | NO | `MISSASI/`, `missasi/godwit/` | T3-03 | NONE |

**Phase 3 exit criteria:** Clear ownership boundaries; coupling reduced; interfaces stabilized.

---

## Phase 4 — Automotive Hardware and Power

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T4-01 | Implement ignition monitoring with debounce and validated wiring | Power | HIGH | YES | `firmware/`, `MISSASI/vehicle/` | T0-03, T0-05 | ESP32-S3, ignition sense |
| T4-02 | Implement power-state coordination (startup, shutdown, sleep, wake) | Power | HIGH | YES | `MISSASI/main.py`, `firmware/` | T0-04 | Pi 5, ESP32-S3 |
| T4-03 | Implement watchdog behavior and host recovery coordination | Power | HIGH | YES | `firmware/` | T0-03 | ESP32-S3 |
| T4-04 | Implement peripheral recovery and hardware discovery | Power | HIGH | YES | `MISSASI/core/hardware/` | T4-01 | Pi 5 |
| T4-05 | Document thermal management and electrical protection requirements | Power | HIGH | YES | `docs/`, `deploy/` | T4-01 | Pi 5, bench supply |
| T4-06 | Verify no default pin assignment or transport activation introduces unsafe behavior | Power | HIGH | YES | `firmware/`, `MISSASI/core/gpio/` | T4-01 | ESP32-S3 |

**Phase 4 exit criteria:** Complete power-state transition model; ignition/power coordination verified on bench; no unsafe default GPIO activations.

---

## Phase 5 — Native Camera Functionality

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T5-01 | Implement camera authentication and session management | H-009 | HIGH | YES | `MISSASI/camera/` | T1-02 | 70mai A810 Lite |
| T5-02 | Implement camera settings with validation and independent readback | H-009 | HIGH | YES | `MISSASI/camera/` | T1-03 | 70mai A810 Lite |
| T5-03 | Implement live preview with stream decoding and display | H-009 | HIGH | YES | `MISSASI/camera/`, `MISSASI/video/`, `MISSASI/ui/` | T1-04, T1-06 | 70mai A810 Lite, display |
| T5-04 | Implement camera status monitoring and connection recovery | H-009 | HIGH | YES | `MISSASI/camera/` | T5-03 | 70mai A810 Lite |
| T5-05 | Verify camera recording independence under MISSASI crash/reboot/shutdown/power loss | Safety | CRITICAL | YES | `MISSASI/camera/` | T5-03 | 70mai A810 Lite |
| T5-06 | Implement camera diagnostics and health reporting | Diagnostics | MEDIUM | NO | `MISSASI/camera/`, `MISSASI/diagnostics/` | T5-04 | NONE |

**Phase 5 exit criteria:** All camera gates passed; recording independence verified; dependent hardware requirements finalized after stream/control requirements established.

---

## Phase 6 — Commercial Infotainment Parity

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T6-01 | Implement multimedia playback (local music, USB media, Bluetooth audio) | Feature parity | HIGH | YES | `MISSASI/media/`, `MISSASI/audio/` | T5-03 | Audio DAC/amp |
| T6-02 | Implement AM/FM radio with tuning, presets, RDS | Feature parity | HIGH | YES | `MISSASI/radio/` | T4-01 | AM/FM tuner |
| T6-03 | Implement Bluetooth audio (A2DP, AVRCP, HFP) and hands-free calling | Feature parity | HIGH | YES | `MISSASI/bluetooth/` | T4-01 | Bluetooth module |
| T6-04 | Implement navigation with GNSS, offline maps, route calculation, voice guidance | Feature parity | HIGH | YES | `MISSASI/navigation/` | T4-01 | GNSS receiver |
| T6-05 | Implement audio routing, equalizer, balance, fader, focus/ducking | Feature parity | HIGH | YES | `MISSASI/audio/` | T6-01 | Audio DSP |
| T6-06 | Implement physical controls (steering wheel, buttons, rotary) | Feature parity | HIGH | YES | `MISSASI/vehicle/controls/` | T4-01 | Control interfaces |
| T6-07 | Implement touchscreen interaction with calibration and day/night modes | Feature parity | HIGH | YES | `MISSASI/ui/` | T4-01 | 7-inch+ touchscreen |
| T6-08 | Implement front/rear parking camera switching with reverse-triggered display | Feature parity | HIGH | YES | `MISSASI/video/`, `MISSASI/camera/` | T5-03 | Parking cameras |
| T6-09 | Implement persistent settings and offline operation | Feature parity | HIGH | YES | `MISSASI/core/config.py` | T2-01 | NONE |

**Phase 6 exit criteria:** All mandatory commercial head-unit features implemented and verified.

---

## Phase 7 — Vehicle Integration

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T7-01 | Implement CAN interface with SocketCAN support | Vehicle | HIGH | YES | `MISSASI/vehicle/can/` | T4-01 | CAN transceiver |
| T7-02 | Implement OBD-II diagnostics with PID discovery, DTC reporting | Vehicle | HIGH | YES | `MISSASI/vehicle/obd/` | T7-01 | OBD-II adapter |
| T7-03 | Implement vehicle profiles and steering-wheel controls | Vehicle | HIGH | YES | `MISSASI/vehicle/` | T7-01 | Vehicle-specific adapter |
| T7-04 | Implement reverse-gear detection and parking-camera switching | Vehicle | HIGH | YES | `MISSASI/vehicle/`, `MISSASI/video/` | T7-01 | Reverse signal |
| T7-05 | Implement diagnostic trouble code handling and live telemetry | Vehicle | HIGH | YES | `MISSASI/vehicle/diagnostics/` | T7-02 | OBD-II adapter |
| T7-06 | Implement safe vehicle communication policies (passive monitoring default, authorized active ops) | Safety | CRITICAL | YES | `MISSASI/vehicle/policy/` | T7-01 | NONE |

**Phase 7 exit criteria:** All vehicle integration acceptance gates passed; safe communication policies enforced.

---

## Phase 8 — Advanced Debugging and Diagnostics

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T8-01 | Implement structured logging with configurable levels, correlation IDs, request tracing | Diagnostics | HIGH | YES | `MISSASI/diagnostics/logging/` | T0-04 | NONE |
| T8-02 | Implement hardware monitoring (CPU, GPU, memory, storage, thermal, undervoltage) | Diagnostics | HIGH | YES | `MISSASI/diagnostics/hardware/` | T4-01 | Pi 5 |
| T8-03 | Implement vehicle diagnostics (DTC, freeze-frame, PID discovery, bus utilization) | Diagnostics | HIGH | YES | `MISSASI/diagnostics/vehicle/` | T7-02 | OBD-II |
| T8-04 | Implement network/protocol debugging (connection tracing, latency, packet loss, replay) | Diagnostics | HIGH | YES | `MISSASI/diagnostics/network/` | T0-10 | NONE |
| T8-05 | Implement multimedia debugging (audio routing, video frame timing, dropped frames) | Diagnostics | HIGH | YES | `MISSASI/diagnostics/multimedia/` | T5-03 | NONE |
| T8-06 | Implement diagnostic session recording, redacted exports, automated self-tests | Diagnostics | MEDIUM | NO | `MISSASI/diagnostics/` | T8-01 | NONE |

**Phase 8 exit criteria:** Engineering-grade observability; diagnostic data redacted and bounded.

---

## Phase 9 — HMI and User Experience

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T9-01 | Fix inconsistent interfaces and nonfunctional controls | HMI | HIGH | YES | `MISSASI/ui/` | T5-03 | Touchscreen |
| T9-02 | Fix touchscreen usability, calibration, day/night behavior | HMI | HIGH | YES | `MISSASI/ui/` | T9-01 | 7-inch+ touchscreen |
| T9-03 | Fix incorrect status presentation and accessibility deficiencies | HMI | MEDIUM | NO | `MISSASI/ui/` | T9-01 | NONE |
| T9-04 | Fix resource packaging issues (resource-pack inclusion, manifest, delivery) | HMI | MEDIUM | NO | `MISSASI/ui/resource-packs/` | T9-01 | NONE |

**Phase 9 exit criteria:** All HMI controls functional; touchscreen usability verified; resource packs validated.

---

## Phase 10 — Performance and Reliability

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T10-01 | Measure and optimize cold boot time, warm boot time, time to usable HMI | Performance | MEDIUM | NO | `MISSASI/main.py`, `MISSASI/services/` | T4-02 | Pi 5, Pi 4B |
| T10-02 | Optimize video decoding latency, frame pacing, dropped frames | Performance | MEDIUM | NO | `MISSASI/video/` | T5-03 | Pi 5 |
| T10-03 | Optimize audio latency, underrun detection, recovery | Performance | MEDIUM | NO | `MISSASI/audio/` | T6-01 | Audio hardware |
| T10-04 | Implement automatic recovery and long-duration stability improvements | Reliability | HIGH | YES | `MISSASI/recovery/` | T8-01 | Pi 5 |
| T10-05 | Optimize memory utilization, storage write amplification, unbounded caches | Performance | MEDIUM | NO | `MISSASI/core/` | T8-02 | Pi 5 |

**Phase 10 exit criteria:** Measurable performance budgets met for Pi 5 and Pi 4B; long-duration stability verified.

---

## Phase 11 — Security Hardening

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T11-01 | Complete authentication, authorization, trust-boundary enforcement | Security | HIGH | YES | `MISSASI/security/`, `MISSASI/gateway/` | T0-08 | NONE |
| T11-02 | Complete secret management, privilege reduction, network isolation | Security | HIGH | YES | `MISSASI/security/`, `android/` | T0-07 | NONE |
| T11-03 | Complete dependency security, SBOM, update integrity | Security | HIGH | YES | `MISSASI/tools/sbom/`, `.github/workflows/` | T0-10 | NONE |
| T11-04 | Complete diagnostic data protection, companion application hardening | Security | HIGH | YES | `MISSASI/diagnostics/`, `android/` | T8-06 | NONE |

**Phase 11 exit criteria:** Critical security fixes from Phase 0 complete; threat model closed; SBOM validated.

---

## Phase 12 — Testing and Documentation

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T12-01 | Complete unit, integration, end-to-end, contract, regression tests | Testing | HIGH | YES | `tests/` | T0-10 | NONE |
| T12-02 | Complete firmware tests, Android instrumented tests | Testing | HIGH | YES | `firmware/test/`, `android/app/src/androidTest/` | T0-03 | ESP32-S3, Android device |
| T12-03 | Complete protocol tests, fault-injection tests, recovery tests | Testing | HIGH | YES | `tests/protocol/`, `tests/fault/` | T1-01 | 70mai A810 Lite |
| T12-04 | Complete documentation corrections and hardware acceptance procedures | Documentation | HIGH | YES | `docs/` | T4-06 | Pi 5 |
| T12-05 | Complete deployment testing, OS image tests, update/rollback verification | Testing | HIGH | YES | `os-image/`, `deploy/` | T4-06 | Pi 5 |

**Phase 12 exit criteria:** All tests pass; documentation accurate; hardware acceptance procedures documented.

---

## Phase 13 — Physical Hardware Acceptance

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T13-01 | Raspberry Pi 5 image boot, display/touch, thermal, storage, 24-hour soak | Hardware | CRITICAL | YES | `os-image/`, `deploy/` | T4-02, T10-01 | Pi 5 8GB, 7-inch+ display |
| T13-02 | Protected automotive power-system bench validation; auxiliary-controller HIL | Hardware | CRITICAL | YES | `firmware/`, `deploy/` | T4-01 | ESP32-S3, bench supply |
| T13-03 | Audio output/DSP, AM/FM tuner, Bluetooth telephony, GPS/navigation acceptance | Hardware | CRITICAL | YES | `MISSASI/audio/`, `MISSASI/radio/`, `MISSASI/bluetooth/`, `MISSASI/navigation/` | T6-01 | Audio/radio/BT/GNSS hardware |
| T13-04 | Parking-camera capture/reverse-trigger; four-camera surround-view calibration | Hardware | CRITICAL | YES | `MISSASI/video/`, `MISSASI/camera/` | T5-03 | Parking cameras |
| T13-05 | Mandatory 70mai A810 Lite gates: setting readback, decoded video, touchscreen interaction | Hardware | CRITICAL | YES | `MISSASI/camera/`, `MISSASI/ui/` | T1-05, T1-06, T1-07 | 70mai A810 Lite |
| T13-06 | Authorized vehicle CAN/OBD bench evidence; vehicle-specific signal validation | Hardware | CRITICAL | YES | `MISSASI/vehicle/` | T7-01 | CAN/OBD adapter, controlled bench |
| T13-07 | Android physical-device pairing/TLS/reconnect acceptance | Hardware | CRITICAL | YES | `android/` | T2-04 | Android device |

**Phase 13 exit criteria:** All hardware acceptance gates passed with recorded evidence; no simulation results promoted to physical acceptance.

---

## Phase 14 — Release Preparation

| Task ID | Title | Related Findings | Priority | Release Blocking | Affected Files | Dependencies | Hardware |
|---|---|---|---|---|---|---|---|
| T14-01 | Complete full regression testing | Release | HIGH | YES | `tests/`, CI | T12-01 | NONE |
| T14-02 | Complete security verification and performance verification | Release | HIGH | YES | `MISSASI/security/`, benchmarks | T11-01, T10-01 | NONE |
| T14-03 | Complete long-duration reliability verification | Release | HIGH | YES | `MISSASI/recovery/` | T10-04 | Pi 5 |
| T14-04 | Generate release artifacts; generate OS image; verify integrity | Release | HIGH | YES | `.github/workflows/`, `os-image/` | T0-09 | NONE |
| T14-05 | Verify installation, update, and rollback on target | Release | HIGH | YES | `deploy/`, `os-image/` | T13-01 | Pi 5 |
| T14-06 | Verify documentation; conduct final acceptance review | Release | HIGH | YES | `docs/` | T12-04 | NONE |

**Phase 14 exit criteria:** All release acceptance criteria met; release ready for deployment.

---

## Critical Path

T0-01 → T0-02 → T0-03 → T0-04 → T0-05 → T0-06 → T0-07 → T0-08 → T0-09 → T0-10 → T1-01 → T1-02 → T1-03 → T1-04 → T1-05 → T1-06 → T1-07 → T2-01 → ... → T13-01 → ... → T13-07 → T14-01 → ... → T14-06

## Hardware-Blocked Tasks

All Phase 1 camera tasks (T1-01 through T1-07) and all Phase 13 hardware acceptance tasks (T13-01 through T13-07) require physical hardware and are blocked until target hardware is available.

## Independent Tasks for Parallel Execution

- T0-01 through T0-06 (pure software fixes) can execute in parallel
- T0-07 through T0-09 (Android and signing fixes) can execute in parallel with T0-01 through T0-06
- T2-01 through T2-06 can execute after Phase 0 completes
- Phase 3 architectural repair can execute after Phase 2
