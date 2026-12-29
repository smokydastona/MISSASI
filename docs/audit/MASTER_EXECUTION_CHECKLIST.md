# MISSASI Master Execution Checklist

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Source:** REMEDIATION_ROADMAP.md and FINDINGS_REGISTER.md  
**Status:** All tasks planned; none implemented on main  
**Format:** Ordered by dependency; critical path marked; hardware-blocked tasks identified

---

## Phase 0 — Critical Blockers and Safety (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | T0-01 | Fix parking camera freshness invalidation on signal loss/source change | 0 | HIGH | SMALL | None | T0-02, T1-03 | NONE | YES | REMEDIATION_ROADMAP.md T0-01 |
| 2 | T0-02 | Validate and reject non-finite/future timestamps in parking camera frame reporting | 0 | HIGH | SMALL | T0-01 | T1-03 | NONE | YES | REMEDIATION_ROADMAP.md T0-02 |
| 3 | T0-03 | Implement firmware power supervision runtime adapter | 0 | HIGH | LARGE | None | T0-05, T4-01 | ESP32-S3 (Heltec V3) | YES | REMEDIATION_ROADMAP.md T0-03 |
| 4 | T0-04 | Inject shutdown coordinator into production runtime | 0 | HIGH | MEDIUM | None | T2-02 | NONE | YES | REMEDIATION_ROADMAP.md T0-04 |
| 5 | T0-05 | Require established link before ignition recovery to RUNNING | 0 | HIGH | MEDIUM | T0-03 | T4-02 | ESP32-S3 | YES | REMEDIATION_ROADMAP.md T0-05 |
| 6 | T0-06 | Reject non-finite voltage readings in power policy | 0 | HIGH | SMALL | None | T4-01 | NONE | YES | REMEDIATION_ROADMAP.md T0-06 |
| 7 | T0-07 | Fix Android nullable ConnectivityManager dereference | 0 | HIGH | SMALL | None | T2-03 | NONE | YES | REMEDIATION_ROADMAP.md T0-07 |
| 8 | T0-08 | Centralize RevokedException handling on Android | 0 | HIGH | MEDIUM | None | T2-05 | NONE | YES | REMEDIATION_ROADMAP.md T0-08 |
| 9 | T0-09 | Add stable protected signing key; distribute signed release APKs | 0 | HIGH | MEDIUM | None | T14-04 | NONE | YES | REMEDIATION_ROADMAP.md T0-09 |
| 10 | T0-10 | Resolve cryptography ABI mismatch; complete full pytest | 0 | HIGH | MEDIUM | None | T12-01 | NONE | YES | REMEDIATION_ROADMAP.md T0-10 |

---

## Phase 1 — Camera Protocol Discovery (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 11 | T1-01 | Establish physical 70mai A810 Lite connectivity; document model/firmware/topology | 1 | HIGH | LARGE | None | T1-02 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T1-01 |
| 12 | T1-02 | Capture authorized official app communication; discover auth/session | 1 | HIGH | LARGE | T1-01 | T1-03 | 70mai A810 Lite, official app | YES | REMEDIATION_ROADMAP.md T1-02 |
| 13 | T1-03 | Discover settings commands; implement independent settings readback | 1 | HIGH | LARGE | T1-02 | T1-05 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T1-03 |
| 14 | T1-04 | Discover live-preview transport; identify stream format/codec/resolution/fps | 1 | HIGH | LARGE | T1-03 | T1-06 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T1-04 |
| 15 | T1-05 | Complete Camera Control Gate (GATE A) | 1 | HIGH | MEDIUM | T1-03 | T1-06 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T1-05 |
| 16 | T1-06 | Complete Live Preview Gate (GATE B) | 1 | HIGH | LARGE | T1-04, T1-05 | T1-07 | 70mai A810 Lite, display | YES | REMEDIATION_ROADMAP.md T1-06 |
| 17 | T1-07 | Complete Kenwood Control Gate (GATE C) where required | 1 | HIGH | LARGE | T1-06 | T6-08 | Kenwood touchscreen | YES | REMEDIATION_ROADMAP.md T1-07 |

---

## Phase 2 — Core Platform Stabilization

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 18 | T2-01 | Consume declared config fields or remove them; align docs | 2 | MEDIUM | SMALL | T0-06 | T3-01 | NONE | NO | REMEDIATION_ROADMAP.md T2-01 |
| 19 | T2-02 | Fix service dependency graph, timeouts, health registry, supervisor | 2 | HIGH | LARGE | T0-04 | T3-01 | NONE | YES | REMEDIATION_ROADMAP.md T2-02 |
| 20 | T2-03 | Fix Android stale dashboard: apply events to state snapshot | 2 | HIGH | MEDIUM | T0-07 | T3-02 | NONE | YES | REMEDIATION_ROADMAP.md T2-03 |
| 21 | T2-04 | Complete WireGuard public key enrollment and tunnel config | 2 | HIGH | LARGE | T0-08 | T3-02 | WireGuard gateway | YES | REMEDIATION_ROADMAP.md T2-04 |
| 22 | T2-05 | Fix Android session isolation on unpair | 2 | HIGH | MEDIUM | T0-08 | T3-02 | NONE | YES | REMEDIATION_ROADMAP.md T2-05 |
| 23 | T2-06 | Fix Android manual diagnostics deduplication bypass | 2 | MEDIUM | SMALL | T0-07 | None | NONE | NO | REMEDIATION_ROADMAP.md T2-06 |

---

## Phase 3 — Architectural Repair

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 24 | T3-01 | Establish explicit service dependency graph with timeouts/health registry | 3 | HIGH | LARGE | T2-02 | T3-02 | NONE | YES | REMEDIATION_ROADMAP.md T3-01 |
| 25 | T3-02 | Reduce coupling between Android companion and Python gateway | 3 | HIGH | LARGE | T2-05 | T3-03 | NONE | YES | REMEDIATION_ROADMAP.md T3-02 |
| 26 | T3-03 | Stabilize MISSASI/Godwit integration boundaries | 3 | MEDIUM | LARGE | T3-01 | T3-04 | NONE | NO | REMEDIATION_ROADMAP.md T3-03 |
| 27 | T3-04 | Eliminate redundant implementations (config, protocol, vehicle adapters) | 3 | MEDIUM | LARGE | T3-03 | None | NONE | NO | REMEDIATION_ROADMAP.md T3-04 |

---

## Phase 4 — Automotive Hardware and Power (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 28 | T4-01 | Implement ignition monitoring with debounce and validated wiring | 4 | HIGH | LARGE | T0-03, T0-05 | T4-02 | ESP32-S3, ignition sense | YES | REMEDIATION_ROADMAP.md T4-01 |
| 29 | T4-02 | Implement power-state coordination (startup, shutdown, sleep, wake) | 4 | HIGH | LARGE | T0-04 | T4-03 | Pi 5, ESP32-S3 | YES | REMEDIATION_ROADMAP.md T4-02 |
| 30 | T4-03 | Implement watchdog behavior and host recovery coordination | 4 | HIGH | MEDIUM | T0-03 | T4-04 | ESP32-S3 | YES | REMEDIATION_ROADMAP.md T4-03 |
| 31 | T4-04 | Implement peripheral recovery and hardware discovery | 4 | HIGH | MEDIUM | T4-01 | T6-06 | Pi 5 | YES | REMEDIATION_ROADMAP.md T4-04 |
| 32 | T4-05 | Document thermal management and electrical protection requirements | 4 | HIGH | MEDIUM | T4-01 | T13-02 | Pi 5, bench supply | YES | REMEDIATION_ROADMAP.md T4-05 |
| 33 | T4-06 | Verify no unsafe default GPIO activations | 4 | HIGH | SMALL | T4-01 | T13-02 | ESP32-S3 | YES | REMEDIATION_ROADMAP.md T4-06 |

---

## Phase 5 — Native Camera Functionality (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 34 | T5-01 | Implement camera authentication and session management | 5 | HIGH | LARGE | T1-02 | T5-02 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T5-01 |
| 35 | T5-02 | Implement camera settings with validation and independent readback | 5 | HIGH | LARGE | T1-03 | T5-03 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T5-02 |
| 36 | T5-03 | Implement live preview with stream decoding and display | 5 | HIGH | LARGE | T1-04, T1-06 | T5-04 | 70mai A810 Lite, display | YES | REMEDIATION_ROADMAP.md T5-03 |
| 37 | T5-04 | Implement camera status monitoring and connection recovery | 5 | HIGH | MEDIUM | T5-03 | T5-05 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T5-04 |
| 38 | T5-05 | Verify camera recording independence under MISSASI failure | 5 | CRITICAL | LARGE | T5-04 | T6-08 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T5-05 |
| 39 | T5-06 | Implement camera diagnostics and health reporting | 5 | MEDIUM | MEDIUM | T5-04 | None | NONE | NO | REMEDIATION_ROADMAP.md T5-06 |

---

## Phase 6 — Commercial Infotainment Parity (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 | T6-01 | Implement multimedia playback (local music, USB, Bluetooth audio) | 6 | HIGH | LARGE | T5-03 | T6-05 | Audio DAC/amp | YES | REMEDIATION_ROADMAP.md T6-01 |
| 41 | T6-02 | Implement AM/FM radio with tuning, presets, RDS | 6 | HIGH | LARGE | T4-01 | None | AM/FM tuner | YES | REMEDIATION_ROADMAP.md T6-02 |
| 42 | T6-03 | Implement Bluetooth audio (A2DP, AVRCP, HFP) and hands-free calling | 6 | HIGH | LARGE | T4-01 | None | Bluetooth module | YES | REMEDIATION_ROADMAP.md T6-03 |
| 43 | T6-04 | Implement navigation with GNSS, offline maps, route calculation | 6 | HIGH | LARGE | T4-01 | None | GNSS receiver | YES | REMEDIATION_ROADMAP.md T6-04 |
| 44 | T6-05 | Implement audio routing, EQ, balance, fader, focus/ducking | 6 | HIGH | LARGE | T6-01 | None | Audio DSP | YES | REMEDIATION_ROADMAP.md T6-05 |
| 45 | T6-06 | Implement physical controls (steering wheel, buttons, rotary) | 6 | HIGH | LARGE | T4-01 | None | Control interfaces | YES | REMEDIATION_ROADMAP.md T6-06 |
| 46 | T6-07 | Implement touchscreen interaction with calibration, day/night | 6 | HIGH | LARGE | T4-01 | None | 7-inch+ touchscreen | YES | REMEDIATION_ROADMAP.md T6-07 |
| 47 | T6-08 | Implement front/rear parking camera switching with reverse-trigger | 6 | HIGH | LARGE | T5-03 | None | Parking cameras | YES | REMEDIATION_ROADMAP.md T6-08 |
| 48 | T6-09 | Implement persistent settings and offline operation | 6 | HIGH | MEDIUM | T2-01 | None | NONE | YES | REMEDIATION_ROADMAP.md T6-09 |

---

## Phase 7 — Vehicle Integration (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 49 | T7-01 | Implement CAN interface with SocketCAN support | 7 | HIGH | LARGE | T4-01 | T7-02 | CAN transceiver | YES | REMEDIATION_ROADMAP.md T7-01 |
| 50 | T7-02 | Implement OBD-II diagnostics with PID discovery, DTC reporting | 7 | HIGH | LARGE | T7-01 | T7-05 | OBD-II adapter | YES | REMEDIATION_ROADMAP.md T7-02 |
| 51 | T7-03 | Implement vehicle profiles and steering-wheel controls | 7 | HIGH | LARGE | T7-01 | None | Vehicle-specific adapter | YES | REMEDIATION_ROADMAP.md T7-03 |
| 52 | T7-04 | Implement reverse-gear detection and parking-camera switching | 7 | HIGH | MEDIUM | T7-01 | None | Reverse signal | YES | REMEDIATION_ROADMAP.md T7-04 |
| 53 | T7-05 | Implement DTC handling and live telemetry | 7 | HIGH | MEDIUM | T7-02 | None | OBD-II adapter | YES | REMEDIATION_ROADMAP.md T7-05 |
| 54 | T7-06 | Implement safe vehicle communication policies | 7 | CRITICAL | MEDIUM | T7-01 | None | NONE | YES | REMEDIATION_ROADMAP.md T7-06 |

---

## Phase 8 — Advanced Debugging and Diagnostics

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 55 | T8-01 | Implement structured logging, configurable levels, correlation IDs | 8 | HIGH | MEDIUM | T0-04 | T8-02 | NONE | YES | REMEDIATION_ROADMAP.md T8-01 |
| 56 | T8-02 | Implement hardware monitoring (CPU, GPU, memory, storage, thermal) | 8 | HIGH | MEDIUM | T4-01 | T8-03 | Pi 5 | YES | REMEDIATION_ROADMAP.md T8-02 |
| 57 | T8-03 | Implement vehicle diagnostics (DTC, freeze-frame, PID, bus util) | 8 | HIGH | MEDIUM | T7-02 | None | OBD-II | YES | REMEDIATION_ROADMAP.md T8-03 |
| 58 | T8-04 | Implement network/protocol debugging (tracing, latency, replay) | 8 | HIGH | MEDIUM | T0-10 | None | NONE | YES | REMEDIATION_ROADMAP.md T8-04 |
| 59 | T8-05 | Implement multimedia debugging (audio routing, video frame timing) | 8 | HIGH | MEDIUM | T5-03 | None | NONE | YES | REMEDIATION_ROADMAP.md T8-05 |
| 60 | T8-06 | Implement diagnostic session recording, redacted exports, self-tests | 8 | MEDIUM | LARGE | T8-01 | None | NONE | NO | REMEDIATION_ROADMAP.md T8-06 |

---

## Phase 9 — HMI and User Experience

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 61 | T9-01 | Fix inconsistent interfaces and nonfunctional controls | 9 | HIGH | LARGE | T5-03 | T9-02 | Touchscreen | YES | REMEDIATION_ROADMAP.md T9-01 |
| 62 | T9-02 | Fix touchscreen usability, calibration, day/night behavior | 9 | HIGH | LARGE | T9-01 | None | 7-inch+ touchscreen | YES | REMEDIATION_ROADMAP.md T9-02 |
| 63 | T9-03 | Fix incorrect status presentation and accessibility deficiencies | 9 | MEDIUM | MEDIUM | T9-01 | None | NONE | NO | REMEDIATION_ROADMAP.md T9-03 |
| 64 | T9-04 | Fix resource packaging issues (pack inclusion, manifest, delivery) | 9 | MEDIUM | MEDIUM | T9-01 | None | NONE | NO | REMEDIATION_ROADMAP.md T9-04 |

---

## Phase 10 — Performance and Reliability

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 65 | T10-01 | Measure/optimize boot time, time to usable HMI | 10 | MEDIUM | LARGE | T4-02 | None | Pi 5, Pi 4B | NO | REMEDIATION_ROADMAP.md T10-01 |
| 66 | T10-02 | Optimize video decoding latency, frame pacing, dropped frames | 10 | MEDIUM | LARGE | T5-03 | None | Pi 5 | NO | REMEDIATION_ROADMAP.md T10-02 |
| 67 | T10-03 | Optimize audio latency, underrun detection, recovery | 10 | MEDIUM | MEDIUM | T6-01 | None | Audio hardware | NO | REMEDIATION_ROADMAP.md T10-03 |
| 68 | T10-04 | Implement automatic recovery and long-duration stability | 10 | HIGH | LARGE | T8-01 | None | Pi 5 | YES | REMEDIATION_ROADMAP.md T10-04 |
| 69 | T10-05 | Optimize memory, storage write amplification, unbounded caches | 10 | MEDIUM | MEDIUM | T8-02 | None | Pi 5 | NO | REMEDIATION_ROADMAP.md T10-05 |

---

## Phase 11 — Security Hardening (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 70 | T11-01 | Complete authentication, authorization, trust-boundary enforcement | 11 | HIGH | LARGE | T0-08 | T11-02 | NONE | YES | REMEDIATION_ROADMAP.md T11-01 |
| 71 | T11-02 | Complete secret management, privilege reduction, network isolation | 11 | HIGH | LARGE | T0-07 | T11-03 | NONE | YES | REMEDIATION_ROADMAP.md T11-02 |
| 72 | T11-03 | Complete dependency security, SBOM, update integrity | 11 | HIGH | LARGE | T0-10 | T11-04 | NONE | YES | REMEDIATION_ROADMAP.md T11-03 |
| 73 | T11-04 | Complete diagnostic data protection, companion hardening | 11 | HIGH | MEDIUM | T8-06 | None | NONE | YES | REMEDIATION_ROADMAP.md T11-04 |

---

## Phase 12 — Testing and Documentation (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 74 | T12-01 | Complete unit, integration, end-to-end, contract, regression tests | 12 | HIGH | LARGE | T0-10 | T14-01 | NONE | YES | REMEDIATION_ROADMAP.md T12-01 |
| 75 | T12-02 | Complete firmware tests, Android instrumented tests | 12 | HIGH | LARGE | T0-03 | T14-01 | ESP32-S3, Android device | YES | REMEDIATION_ROADMAP.md T12-02 |
| 76 | T12-03 | Complete protocol tests, fault-injection, recovery tests | 12 | HIGH | LARGE | T1-01 | T14-01 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T12-03 |
| 77 | T12-04 | Complete documentation corrections and hardware acceptance procedures | 12 | HIGH | LARGE | T4-06 | T14-06 | Pi 5 | YES | REMEDIATION_ROADMAP.md T12-04 |
| 78 | T12-05 | Complete deployment testing, OS image tests, update/rollback verification | 12 | HIGH | LARGE | T4-06 | T14-05 | Pi 5 | YES | REMEDIATION_ROADMAP.md T12-05 |

---

## Phase 13 — Physical Hardware Acceptance (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 79 | T13-01 | Pi 5 image boot, display/touch, thermal, storage, 24-hour soak | 13 | CRITICAL | XLARGE | T4-02, T10-01 | T14-05 | Pi 5 8GB, 7-inch+ display | YES | REMEDIATION_ROADMAP.md T13-01 |
| 80 | T13-02 | Automotive power-system bench validation; auxiliary-controller HIL | 13 | CRITICAL | XLARGE | T4-01 | T14-05 | ESP32-S3, bench supply | YES | REMEDIATION_ROADMAP.md T13-02 |
| 81 | T13-03 | Audio, AM/FM, Bluetooth, GPS/navigation acceptance | 13 | CRITICAL | XLARGE | T6-01 | T14-05 | Audio/radio/BT/GNSS | YES | REMEDIATION_ROADMAP.md T13-03 |
| 82 | T13-04 | Parking-camera capture/reverse-trigger; surround-view calibration | 13 | CRITICAL | XLARGE | T5-03 | T14-05 | Parking cameras | YES | REMEDIATION_ROADMAP.md T13-04 |
| 83 | T13-05 | 70mai A810 Lite gates: readback, decoded video, touchscreen | 13 | CRITICAL | XLARGE | T1-05, T1-06, T1-07 | T14-05 | 70mai A810 Lite | YES | REMEDIATION_ROADMAP.md T13-05 |
| 84 | T13-06 | Vehicle CAN/OBD bench evidence; signal validation | 13 | CRITICAL | XLARGE | T7-01 | T14-05 | CAN/OBD adapter, bench | YES | REMEDIATION_ROADMAP.md T13-06 |
| 85 | T13-07 | Android physical-device pairing/TLS/reconnect acceptance | 13 | CRITICAL | LARGE | T2-04 | T14-05 | Android device | YES | REMEDIATION_ROADMAP.md T13-07 |

---

## Phase 14 — Release Preparation (Release Blocking: YES)

| # | Task ID | Title | Phase | Priority | Effort | Blocked By | Unblocks | Required Hardware | Release Blocking | DoD Reference |
|---|---|---|---|---|---|---|---|---|---|---|
| 86 | T14-01 | Complete full regression testing | 14 | HIGH | LARGE | T12-01 | None | NONE | YES | REMEDIATION_ROADMAP.md T14-01 |
| 87 | T14-02 | Complete security and performance verification | 14 | HIGH | LARGE | T11-01, T10-01 | None | NONE | YES | REMEDIATION_ROADMAP.md T14-02 |
| 88 | T14-03 | Complete long-duration reliability verification | 14 | HIGH | XLARGE | T10-04 | None | Pi 5 | YES | REMEDIATION_ROADMAP.md T14-03 |
| 89 | T14-04 | Generate release artifacts; generate OS image; verify integrity | 14 | HIGH | LARGE | T0-09 | None | NONE | YES | REMEDIATION_ROADMAP.md T14-04 |
| 90 | T14-05 | Verify installation, update, rollback on target | 14 | HIGH | LARGE | T13-01 | None | Pi 5 | YES | REMEDIATION_ROADMAP.md T14-05 |
| 91 | T14-06 | Verify documentation; conduct final acceptance review | 14 | HIGH | MEDIUM | T12-04 | None | NONE | YES | REMEDIATION_ROADMAP.md T14-06 |

---

## Critical Path Summary

**Critical path tasks (must complete in order):** T0-01 → T0-02 → T0-03 → T0-04 → T0-05 → T0-06 → T0-07 → T0-08 → T0-09 → T0-10 → T1-01 → T1-02 → T1-03 → T1-04 → T1-05 → T1-06 → T1-07 → T2-01 → T2-02 → T3-01 → T3-02 → T4-01 → T4-02 → T5-01 → T5-02 → T5-03 → T5-04 → T5-05 → T6-01 → T7-01 → T7-02 → T7-06 → T8-01 → T8-02 → T8-03 → T8-04 → T8-05 → T9-01 → T9-02 → T10-04 → T11-01 → T11-02 → T11-03 → T11-04 → T12-01 → T12-02 → T12-03 → T12-04 → T12-05 → T13-01 → T13-02 → T13-03 → T13-04 → T13-05 → T13-06 → T13-07 → T14-01 → T14-02 → T14-03 → T14-04 → T14-05 → T14-06

**Hardware-blocked tasks (cannot execute without physical hardware):** T1-01 through T1-07, T4-01 through T4-06, T6-02 through T6-08, T7-01 through T7-06, T8-02 through T8-03, T9-01 through T9-02, T10-01, T10-02, T10-03, T12-02, T12-03, T12-05, T13-01 through T13-07

**Independent tasks (can execute in parallel):** T0-01 through T0-06; T0-07 through T0-09; T2-01 through T2-06; T3-01 through T3-04

**Total tasks:** 91  
**Release-blocking tasks:** 75  
**Hardware-blocked tasks:** 43
