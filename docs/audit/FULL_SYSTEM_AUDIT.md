# MISSASI full system audit

## Audit scope

Audit performed on 2026-12-26 against fetched `origin/main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`. The working branch is `implementation/commercial-infotainment`. The working tree was clean before implementation. The repository contains 597 tracked/unignored files in the product tree, including Python services, vendored Godwit content, Android modules, firmware, OS-image scripts, configuration, protocols, research, tests and validation data.

## Current product boundary

- MISSASI-owned Python service: `MISSASI/`.
- Vendored TrailCurrent/Godwit foundation: `missasi/godwit/`; do not edit unless an adapter or documented upstream patch is insufficient.
- Auxiliary firmware: `firmware/`.
- Android companion: `android/`.
- Image/deployment: `os-image/`, `deploy/`, `config/`.
- Contract and evidence records: `validation/`, `docs/`, `research/`, `captures/`.

## Verified baseline observations

- Latest remote repository commit equals the requested reference baseline: `171e5f7176fe87cbb093143dbcf0667e2ea0c631`.
- No open unmerged pull request was found. GitHub history contains older merged work and recent CI runs.
- The initial `pytest -q` collection failed before running the full suite because `VoiceProfile("MISSASI_default")` violated its own lowercase identifier validator. This was corrected without changing the public default identifier. Focused assistant and character tests then passed: 74 tests, 9.901 seconds.
- `python -m compileall -q MISSASI` passed.
- Full pytest remains blocked in this Android-hosted environment by a binary ABI mismatch in the preinstalled `cryptography` extension: `cannot locate symbol "EVP_PKEY_cmp"`. This is an environment/toolchain defect, not accepted as a product test result.
- The Android Gradle invocation initially failed because the wrapper inherited a non-existent Termux temporary directory. A retry with an explicit project-local temporary directory reached dependency/toolchain resolution but could not complete locally because the project requests Java 17 and this environment exposes Java 21 only. CI remains the authoritative Android build until a compatible JDK is available.
- Nothing in the current evidence promotes a hardware capability above E0. The repository correctly marks camera, display, vehicle, power, audio, radio, navigation, projection, surround-view and physical controls as unverified or blocked.

## High-risk findings

1. The commercial feature set is not present yet: no verified A810 transport, radio tuner backend, camera capture path, navigation stack, audio DSP graph, projection integration, or physical HMI acceptance.
2. Several interfaces are intentionally contracts or safety gates rather than drivers. They must not be advertised as hardware support.
3. `MISSASI/core/config.py` rejects camera transport by design and does not yet expose a typed schema for the requested power, audio, radio, navigation, networking, update and plugin domains.
4. `ServiceCoordinator` has lifecycle ordering and rollback, but no explicit dependency graph, per-service timeout policy, health registry, or bounded task supervisor.
5. CI validates host software and artifacts but does not provide physical Raspberry Pi, camera, vehicle, Bluetooth, radio, display, audio or firmware acceptance.
6. The Android application has build/test coverage in CI but no physical-device acceptance evidence.
7. Update/rollback, secure boot/update key custody, and image reproducibility are not release-accepted.

## Safety posture

No guessed GPIO assignments, vehicle CAN mappings, camera endpoints, stream formats, or hardware compatibility claims were introduced. Hardware-dependent features remain unavailable until evidence exists. The independent-recording invariant remains mandatory: MISSASI failure must not stop dash-camera recording.

## Audit disposition

Implementation continues from the narrowest verified defect and the existing architecture. The feature matrix and release blockers are authoritative for status; this document is not a production-readiness declaration.
