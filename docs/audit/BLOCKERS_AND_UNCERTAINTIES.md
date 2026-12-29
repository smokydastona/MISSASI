# MISSASI Blockers and Uncertainties

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Hardware Blockers

| Blocker | Affected Areas | Required Action |
|---|---|---|
| No physical 70mai A810 Lite camera | Camera protocol, GATE A/B/C, Phase 1, Phase 5, Phase 13 | Acquire camera; establish authorized capture environment |
| No Raspberry Pi 5 hardware | OS image boot, display/touch, thermal, storage, Phase 13 | Acquire Pi 5; perform boot/soak testing |
| No ESP32-S3 board (revision unverified) | Firmware power supervision, ignition monitoring, Phase 4, Phase 13 | Acquire Heltec V3; verify board revision |
| No display/touch panel | HMI acceptance, Phase 6, Phase 13 | Acquire 7-inch+ display |
| No audio hardware | Audio acceptance, Phase 6, Phase 13 | Acquire DAC/AMP/speakers/microphone |
| No AM/FM tuner | Radio acceptance, Phase 6 | Acquire tuner |
| No Bluetooth module | BT audio/HFP acceptance, Phase 6 | Acquire BT module |
| No GNSS receiver | Navigation acceptance, Phase 6 | Acquire GNSS receiver |
| No CAN/OBD adapter | Vehicle integration acceptance, Phase 7, Phase 13 | Acquire adapter; controlled bench |
| No parking cameras | Parking camera acceptance, Phase 6, Phase 13 | Acquire cameras |

---

## Environment Blockers

| Blocker | Affected Areas | Required Action |
|---|---|---|
| `cryptography` ABI mismatch (OpenSSL 1.x wheel vs OpenSSL 3.6.5) | Full pytest collection (8 modules blocked) | Run tests in CI environment with compatible pairing |
| `ruff` not installed | Lint/format checks | Install ruff or rely on CI |
| Java 17 toolchain missing locally | Android Gradle builds | Install Java 17 or rely on CI |
| Shizuku not available | Android system commands | Enable Shizuku or use normal tier |
| Root not granted | Privileged system operations | Request root access if needed |

---

## Knowledge/Information Blockers

| Blocker | Affected Areas | Required Action |
|---|---|---|
| 70mai A810 Lite protocol undocumented | Camera protocol discovery | Authorized communication capture; reverse engineering |
| Exact ESP32-S3 board revision unknown | GPIO assignments, firmware pins | Verify board revision before pin assignments |
| Godwit upstream commit provenance unverified | Godwit foundation audit | Reconstruct upstream snapshot; compare digests |
| No performance baseline | Performance budget | Execute benchmarks on Pi 5/Pi 4B |
| No threat-model closure | Security audit | Complete threat modeling; authorized fuzzing |
| No SBOM/license validation | Supply chain security | Generate and validate SBOM |

---

## Uncertainties

1. **Camera protocol compatibility:** Cannot assume compatibility with other 70mai models or firmware versions. Physical capture required.
2. **Godwit integration correctness:** Upstream functionality may not be integrated correctly within MISSASI. Independent verification needed.
3. **Android device-level behavior:** JVM tests don't establish device functionality. Physical device testing required.
4. **Firmware electrical safety:** Firmware builds don't prove electrical safety. Bench validation required.
5. **OS image bootability:** Successful image build doesn't prove bootability. Pi 5 flash test required.
6. **Performance targets:** No measurements exist; all targets are estimates.

---

## Resumption Actions for Blocked Work

| Blocked Area | Resumption Action |
|---|---|
| Camera protocol | Acquire 70mai A810 Lite; execute Discovery Phase 1; complete GATE A/B/C |
| Hardware acceptance | Acquire target hardware; execute Phase 13 acceptance procedures |
| Full test suite | Run in CI environment with compatible OpenSSL/cryptography |
| Android build | Install Java 17 or use CI build evidence |
| Performance budgets | Execute benchmarks on Pi 5 and Pi 4B hardware |
