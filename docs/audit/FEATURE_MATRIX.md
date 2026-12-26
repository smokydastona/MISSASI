# MISSASI feature traceability matrix

Status values: `implemented`, `partial`, `blocked`, `not_started`, `hardware_pending`. Hardware evidence remains E0 unless explicitly recorded in `validation/`.

| ID | Requirement group | Existing implementation | Deficiency / dependency | Tests / acceptance evidence | Status |
|---|---|---|---|---|---|
| F00 | Audit and traceability | `validation/register.toml`, `validation/implementation-ledger.toml`, `docs/` | Phase-specific audit set was incomplete | register/report tests; audit files | partial |
| F01 | Configuration and migration | `MISSASI/core/config.py`, `config/MISSASI.example.toml` | No versioned schema migration system for all domains | `tests/test_config.py`, config rejection tests | partial |
| F02 | Lifecycle and eventing | `MISSASI/services/coordinator.py`, `MISSASI/core/events.py` | No dependency graph, supervisor, health registry, or bounded task policy | coordinator/event tests | partial |
| F03 | Recovery and state | `MISSASI/recovery/`, `MISSASI/core/` | No complete crash recovery, atomic state database, or factory reset flow | recovery tests | partial |
| F04 | Raspberry Pi OS image | `os-image/`, `deploy/`, `missasi/godwit/` | Image is not boot-accepted; update/rollback and recovery remain unverified | CI/image scripts; boot test required | blocked |
| F05 | Power management | `MISSASI/vehicle/`, `firmware/` | No bench-verified ignition, brownout, watchdog, thermal or auxiliary-controller path | protocol/state-machine tests; bench HIL required | partial |
| F06 | Commercial HMI | `MISSASI/ui/`, vendored Godwit HMI | No accepted touchscreen/display runtime; many requested screens absent | UI/browser and physical touch acceptance required | partial |
| F07 | Audio/DSP | `MISSASI/audio/` | No concrete PipeWire/ALSA/CamillaDSP production graph or device validation | audio unit tests; hardware latency/clip tests required | partial |
| F08 | AM/FM radio | Godwit radio research/tools | No verified tuner abstraction or terrestrial tuner hardware | tuner backend tests; bench reception required | blocked |
| F09 | Media | `MISSASI/media/`, `MISSASI/video/` | Local library exists; network/podcast/audiobook/codec and parked-only video need integration | media/library tests; device soak required | partial |
| F10 | Bluetooth/telephony | `MISSASI/` gateway/companion contracts | No BlueZ A2DP/AVRCP/HFP/PBAP production adapter | Android/iOS interoperability required | blocked |
| F11 | Navigation/GPS | `MISSASI/navigation/`, research/docs | No selected offline renderer/router/GNSS integration | GPS and route tests; offline hardware acceptance | blocked |
| F12 | Phone projection | `docs/phone-projection.md` | No legally verified Android Auto/CarPlay transport | compatibility and licensing evidence required | blocked |
| F13 | Parking cameras | `MISSASI/camera/`, `MISSASI/video/` | Interfaces/buffers/safety gates exist; no verified capture driver or reverse trigger | buffer/API tests; actual camera gate required | blocked |
| F14 | Surround view | `MISSASI/camera/`, docs | No four-camera calibration/stitching pipeline | calibration tests; physical geometry validation | blocked |
| F15 | 70mai A810 Lite/Kenpi | `tools/a810_probe.py`, docs, tests | Probe/research only; no E3+ target-camera evidence or decoded stream | `tests/test_a810_probe.py`; three actual gates required | blocked |
| F16 | Vehicle CAN/OBD | `MISSASI/vehicle/`, `protocol/`, tests | No safe physical adapter/DBC/vehicle-specific validation | virtual/passive tests; bench vehicle acceptance | partial |
| F17 | Physical controls/firmware | `firmware/`, Godwit dial code | No verified board/pin/wiring/steering-wheel adapter | native firmware tests; bench HIL required | blocked |
| F18 | Automotive diagnostics center | `MISSASI/diagnostics/`, API routes | Existing diagnostics are foundational; full live graphs/export/replay protections need integration | diagnostics tests; stationary workflow acceptance | partial |
| F19 | Observability/flight recorder | `MISSASI/diagnostics/`, events, reports | No complete bounded cross-service tracing/metrics/support bundle | diagnostics/report tests; soak evidence required | partial |
| F20 | Self-test/fault recovery | `MISSASI/recovery/`, `MISSASI/services/health.py` | No full startup/runtime matrix or bounded retry orchestration | recovery/health tests; fault injection required | partial |
| F21 | Networking | gateway/WireGuard/notification modules | Secure gateway exists as optional foundation; Wi-Fi/Ethernet/hotspot management absent | gateway tests; network fault acceptance | partial |
| F22 | Android companion | `android/core`, `android/app`, gateway | Core interoperability is tested; no device acceptance and no full requested dashboard | JVM/gateway tests; instrumentation/device required | partial |
| F23 | Assistant/voice | `MISSASI/assistant.py`, `MISSASI/voice/` | Optional infrastructure; no complete offline speech/wake-word production integration | assistant/voice tests; microphone privacy acceptance | partial |
| F24 | Personalization/plugins | `MISSASI/plugins/`, UI themes | Manifest/lifecycle safety exists; reference plugin SDK and isolation need completion | plugin/theme tests; reference plugin acceptance | partial |
| F25 | Security/privacy | `MISSASI/security/`, gateway, config | Threat model and safeguards exist; full sandboxing, fuzzing, SBOM and media/plugin attack testing incomplete | security/adversarial tests; authorized fuzzing | partial |
| F26 | Performance | `tests/test_*bench*`, diagnostics metrics | No measured Pi 4/5 cold boot, latency, thermal, power or soak dataset | benchmark harness; hardware measurements required | not_started |
| F27 | Test infrastructure | `tests/`, CI workflows, firmware native tests | Simulation exists; HIL, image boot, update/rollback and 24-hour soak remain | CI and hardware test suites | partial |
| F28 | Release engineering | `.github/workflows/`, `deploy/`, package metadata | No release-accepted signed Pi image/update chain and physical artifact verification | CI artifacts; release gate checklist | partial |
| F29 | Final audit | this matrix and audit set | Must be repeated after implementation and hardware evidence | final audit and CI record | not_started |

## Acceptance rule

A visible menu, passing unit test, mock peripheral, or CI artifact does not move a hardware row to accepted. Hardware rows require the exact evidence described in `docs/evidence-and-validation.md` and `docs/audit/HARDWARE_VALIDATION.md`.
