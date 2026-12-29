# MISSASI Commercial Feature Parity

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Source:** FEATURE_MATRIX.md

---

## Feature Status Summary

| ID | Requirement Group | Status | Key Deficiency |
|---|---|---|---|
| F00 | Audit and traceability | partial | Phase-specific audit set was incomplete |
| F01 | Configuration and migration | partial | No versioned schema migration system |
| F02 | Lifecycle and eventing | partial | No dependency graph, supervisor, health registry |
| F03 | Recovery and state | partial | No complete crash recovery, atomic state DB, factory reset |
| F04 | Raspberry Pi OS image | blocked | Image not boot-accepted; update/rollback unverified |
| F05 | Power management | partial | No bench-verified ignition/brownout/watchdog/thermal |
| F06 | Commercial HMI | partial | No accepted touchscreen/display runtime |
| F07 | Audio/DSP | partial | No PipeWire/ALSA/CamillaDSP production graph |
| F08 | Bluetooth/phone | partial | No device acceptance; no full requested dashboard |
| F09 | Navigation | partial | No GNSS fix, offline maps, route calculation verified |
| F10 | Connectivity | partial | No physical network acceptance |
| F11 | Vehicle-facing | partial | No CAN/OBD/steering-wheel/reverse verification |
| F12 | Parking cameras | partial | No camera capture/reverse-trigger verified |
| F13 | Surround view | not_started | Four-camera calibration not started |
| F14 | Native dashcam | blocked | A810 Lite protocol not implemented |
| F15 | Diagnostics | partial | No hardware/software/vehicle/protocol/multimedia diagnostics verified |
| F16 | Security | partial | Threat model exists; fuzzing, SBOM, media/plugin testing incomplete |
| F17 | Performance | not_started | No measured Pi 4/5 dataset |
| F18 | Testing | partial | HIL, image boot, update/rollback, 24-hour soak remain |
| F19 | Release engineering | partial | No signed Pi image/update chain; physical artifact verification missing |

---

## Feature Status Definitions

- **IMPLEMENTED AND VERIFIED:** Feature works with physical evidence
- **IMPLEMENTED — SOFTWARE VERIFIED ONLY:** Feature works in tests/simulation
- **IMPLEMENTED — HARDWARE UNVERIFIED:** Feature implemented but not physically tested
- **PARTIALLY IMPLEMENTED:** Feature exists but is incomplete
- **PRESENT BUT NONFUNCTIONAL:** Feature exists but cannot operate correctly
- **EXPERIMENTAL:** Feature is experimental/prototype
- **MISSING:** Feature does not exist
- **BLOCKED BY EXTERNAL REQUIREMENT:** Feature blocked by external dependency
- **NOT APPLICABLE — JUSTIFIED:** Feature not needed for this product

**No feature on main has physical hardware verification (all E0).**
