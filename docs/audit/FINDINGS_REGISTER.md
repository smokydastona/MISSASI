# MISSASI Findings Register

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Registry status:** Complete for static analysis; physical validation evidence is E0 for all hardware-dependent items

---

## Summary

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 11 |
| MEDIUM | 4 |
| LOW | 2 |
| Total | 17 |

---

## HIGH Findings

### H-001 — Parking camera reports LIVE after signal loss or source change

- **Path:** `.harness/audit171/MISSASI/camera/parking.py:46-50,60-65`
- **Symbols:** `IndependentParkingCamera.report_signal`, `IndependentParkingCamera.report_frame`, `IndependentParkingCamera.snapshot`
- **Evidence:** `report_signal()` sets `self._source` and `self._signal` but never clears `self._last_frame`. A restored or different camera source inherits the previous frame timestamp, so `snapshot()` can report `LIVE` with stale frame age.
- **Root cause:** Frame freshness state is not invalidated on signal loss or source change.
- **Fix:** Clear `_last_frame` (and reset source) when `report_signal(source, False)` is called or when `source` changes.
- **Validation:** Extend `tests/test_parking_camera.py:20-37` with reconnection and source-switch cases. Require `STALE` until a new frame arrives.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-002 — Invalid timestamps can conceal frozen parking video

- **Path:** `.harness/audit171/MISSASI/camera/parking.py:52-55,64-65`
- **Symbols:** `IndependentParkingCamera.report_frame`, `IndependentParkingCamera.snapshot`
- **Evidence:** `report_frame()` accepts `observed_at` without validating finiteness or rejecting future timestamps. `max()` produces zero or negative frame age, incorrectly preserving `LIVE`.
- **Root cause:** No timestamp validation before storing frame time.
- **Fix:** Reject non-finite and future timestamps before updating `_last_frame`.
- **Validation:** Extend `tests/test_parking_camera.py:29-37` with future, infinity and NaN timestamps. Verify invalid frames cannot refresh freshness.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-003 — Firmware never executes power supervision

- **Path:** `.harness/audit171/firmware/src/main.cpp:68-87`
- **Symbols:** Firmware `setup()` / `loop()`, `g_power_machine.Update()`
- **Evidence:** Setup marks board ready but the ready-state loop contains only comments. It never samples ignition, processes UART frames, or calls `g_power_machine.Update()`. Valid board configuration alone cannot activate supervision.
- **Root cause:** Missing runtime adapter for input sampling, protocol processing, and state-machine updates.
- **Fix:** Implement injectable runtime adapter for input sampling, protocol processing, and state-machine updates. Preserve existing unverified-board lockout.
- **Validation:** Use simulated inputs and fake clock to verify startup, running, ignition loss, and shutdown transitions. Assert invalid configuration produces no I/O calls.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-004 — Production runtime cannot acknowledge shutdown requests

- **Path:** `.harness/audit171/MISSASI/main.py:151-157`; `.harness/audit171/MISSASI/vehicle/link.py:169-179,275-288`
- **Symbols:** Production constructor `shutdown_handler`, shutdown request handler
- **Evidence:** Production constructor omits `shutdown_handler`; default is `None`. Every shutdown request logs a warning and returns without acceptance or acknowledgement.
- **Root cause:** Missing shutdown coordinator injection.
- **Fix:** Inject explicit shutdown coordinator that initiates orderly shutdown and returns acceptance. Send acknowledgement only after successful acceptance.
- **Validation:** Feed encoded shutdown requests through in-memory stream. Verify successful acceptance produces exactly one acknowledgement; rejection and exceptions produce none.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-005 — Ignition recovery can report RUNNING without established link

- **Path:** `.harness/audit171/firmware/src/power_state_machine.cpp:125-155`
- **Symbols:** `kStarting`, `kIgnitionLost`, `kRunning`, `link_seen_`
- **Evidence:** `kStarting` can transition to `kIgnitionLost` before any successful link. Restoring ignition enters `kRunning` unconditionally. Running-state watchdog requires `link_seen_`, so a controller that never connected can remain falsely classified as running indefinitely.
- **Root cause:** No requirement for established, healthy link before returning to `kRunning`.
- **Fix:** Require established, healthy link before returning to `kRunning`. Otherwise return to `kStarting` and enforce bounded connection timeout.
- **Validation:** Simulate startup with `link_ok=false`; debounce ignition off/on; advance beyond timeout. Assert machine never reports `kRunning` without valid link.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-006 — Invalid voltage readings bypass power protection

- **Path:** `.harness/audit171/MISSASI/vehicle/power.py:22-24,36-43`
- **Symbols:** `PowerDecision.decide`, voltage validation
- **Evidence:** Voltage validation rejects only negative values. `NaN` passes validation; both threshold comparisons evaluate false. Positive infinity also passes. With ignition on or insufficient parked time, policy returns `KEEP_RUNNING`.
- **Root cause:** No `math.isfinite()` check; no explicit sensor-fault handling at caller boundary.
- **Fix:** Reject non-finite voltage readings using `math.isfinite()`. Define explicit sensor-fault handling at caller boundary.
- **Validation:** Unit-test NaN, +inf, -inf, negative voltage, values around both thresholds. Invalid readings must never silently produce `KEEP_RUNNING`.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-007 — Android app: nullable ConnectivityManager dereferenced without null check

- **Path:** `android/app/src/main/kotlin/com/MISSASI/companion/AppModel.kt:167-175`
- **Symbols:** `getSystemService(ConnectivityManager::class.java)`
- **Evidence:** `getSystemService()` returns nullable manager, dereferenced without null check. Can crash on devices where connectivity service is unavailable.
- **Root cause:** Missing Elvis early return for unavailable connectivity services.
- **Fix:** Add Elvis early return when connectivity service is unavailable.
- **Validation:** `./gradlew :app:compileDebugKotlin :app:assembleDebug`
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-008 — Android app: RevokedException uncaught can crash assistant/service operations

- **Path:** `android/app/src/main/kotlin/com/MISSASI/companion/Session.kt:23,44-48,62-66`; `AppModel.kt:204-218,233-247,254-262,272-282`
- **Symbols:** `RevokedException`, assistant/service operation handlers
- **Evidence:** `RevokedException` extends `Exception`, outside handlers for `GatewayException` and `IOException`. Assistant and service operations can terminate with uncaught exception.
- **Root cause:** No centralized revocation handling.
- **Fix:** Centralize revocation handling, clear session state, return to pairing.
- **Validation:** Reject token refresh during assistant and service requests; verify no crash.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-009 — Camera transport rejected by design; no implementation exists

- **Path:** `.harness/audit171/MISSASI/core/config.py:68-71`
- **Symbols:** `MISSASIConfig.__post_init__`, `camera_enabled`
- **Evidence:** `if self.camera_enabled: raise ConfigurationError("camera transport is not implemented")`. Camera transport is explicitly blocked at configuration load. No 70mai A810 Lite protocol implementation exists in the codebase.
- **Root cause:** Native camera protocol not implemented; config raises error rather than gracefully degrading.
- **Fix:** Implement camera protocol discovery or allow graceful degradation with camera transport disabled until protocol evidence exists.
- **Validation:** Camera Control Gate (GATE A) and Live Preview Gate (GATE B) both BLOCKED — physical validation required.
- **Release Blocking:** YES
- **Verification Status:** CONFIRMED

### H-010 — No signed release artifacts; debug APK distributed

- **Path:** `android/app/build.gradle.kts:7-33`; `.github/workflows/android.yml:39-50`; `.github/workflows/bundle.yml:85-93`
- **Symbols:** Release signing configuration, APK assembly
- **Evidence:** No release signing configuration; bundle distributes debug APK. Fresh CI debug keys can prevent upgrades.
- **Root cause:** Missing stable protected signing key; no signed release APK distribution.
- **Fix:** Use stable protected signing key; distribute signed release APKs.
- **Validation:** Verify signatures with `apksigner`; upgrade between consecutive builds using `adb install -r`.
- **Release Blocking:** YES
- **Verification Status:** STATICALLY VERIFIED

### H-011 — cryptography ABI mismatch blocks full pytest collection

- **Path:** `tests/test_broker.py`, `test_companion.py`, `test_devices.py`, `test_gateway.py`, `test_gateway_adversarial.py`, `test_remote.py`, `test_system_memory.py`
- **Symbols:** `cryptography` extension `EVP_PKEY_cmp` symbol
- **Evidence:** Preinstalled `cryptography` wheel (OpenSSL 1.x) cannot resolve `EVP_PKEY_cmp` against system OpenSSL 3.6.5. Eight test modules cannot be collected locally. CI-equivalent environment required for authoritative result.
- **Root cause:** Environment/toolchain mismatch, not product defect. CI must run in supported environment.
- **Fix:** Run full pytest in CI environment with compatible OpenSSL/cryptography pairing. CI `python` job reports pairing and explicitly runs blocked modules.
- **Validation:** Green CI run of `tests.test_broker tests.test_companion tests.test_devices tests.test_gateway tests.test_gateway_adversarial tests.test_remote tests.test_system_memory` plus full suite.
- **Release Blocking:** YES
- **Verification Status:** CONFIRMED (environment defect)

---

## MEDIUM Findings

### M-001 — Malformed camera responses overstate transport evidence

- **Path:** `.harness/audit171/MISSASI/camera/control.py:150-164`
- **Symbols:** Camera response decoder/transport handler
- **Evidence:** Invalid adapter returns, including `None`, share the decoder-error handler, which unconditionally reports `transmitted=True` and `response_received=True`.
- **Root cause:** Transport-envelope validation not separated from decoding.
- **Fix:** Separate transport-envelope validation from decoding. Report only established transport evidence.
- **Validation:** Extend `tests/test_camera.py:314-331` to assert neither transport flag is inferred from invalid adapter returns.
- **Release Blocking:** NO
- **Verification Status:** STATICALLY VERIFIED

### M-002 — Video stall detection depends on metrics polling

- **Path:** `.harness/audit171/MISSASI/video/buffer.py:78-84,93-97`
- **Symbols:** `VideoMetricsTracker.metrics`, `VideoMetricsTracker.is_stalled`, `_arrivals` deque
- **Evidence:** `metrics()` trims the arrival deque used by `is_stalled()`. When stall threshold exceeds FPS window, polling `metrics()` can trigger premature stall.
- **Root cause:** No independent last-arrival timestamp for stall detection.
- **Fix:** Maintain independent last-arrival timestamp for stall detection.
- **Validation:** Extend `tests/test_video_buffer.py:52-75` with 1-second window, 5-second stall threshold, 2-second gap. Assert no stall before/after calling `metrics()`.
- **Release Blocking:** NO
- **Verification Status:** STATICALLY VERIFIED

### M-003 — Config fields declared but not consumed

- **Path:** `.harness/audit171/MISSASI/core/config.py`
- **Symbols:** `environment`, `camera_enabled`, `camera_request_timeout_seconds`
- **Evidence:** Declared config fields not consumed across service layers. Docs contradict implementation (`deployment.md` stdlib-only claim).
- **Root cause:** Configuration/contract drift.
- **Fix:** Consume declared config values or remove them; align docs with implementation.
- **Validation:** Config consumption audit; update docs.
- **Release Blocking:** NO
- **Verification Status:** STATICALLY VERIFIED

### M-004 — No release-accepted signed Pi image/update chain

- **Path:** `os-image/`, `deploy/`, `missasi/godwit/`
- **Symbols:** Image build, update, rollback
- **Evidence:** Image not boot-accepted; update/rollback and recovery remain unverified. No release-accepted signed Pi image/update chain.
- **Root cause:** Missing physical hardware acceptance and signed update infrastructure.
- **Fix:** Complete OS image boot testing, signed update chain, rollback verification.
- **Validation:** Raspberry Pi 5 image boot; update/rollback acceptance on target hardware.
- **Release Blocking:** YES
- **Verification Status:** HARDWARE UNVERIFIED

---

## Environment-Derived Findings

### E-001 — ruff not available in this environment

- **Path:** N/A (environment)
- **Evidence:** `ruff: command not found`. CI remains authoritative for lint/format checks.
- **Release Blocking:** NO
- **Verification Status:** CONFIRMED (environment limitation)

### E-002 — Android Gradle blocked by Java 17 toolchain

- **Path:** N/A (environment)
- **Evidence:** Local execution blocked by missing Java 17 toolchain on this Android host. CI provides Java 17 build evidence.
- **Release Blocking:** NO
- **Verification Status:** CONFIRMED (environment limitation)

---

## Related Findings Grouping

H-001 and H-002 share root cause: parking camera freshness state is not properly invalidated/validated on signal changes or invalid timestamps.

H-003, H-004, and H-005 share root cause: power state machine lacks proper link establishment and shutdown coordinator injection.

H-001/H-002/M-001/M-002 all relate to camera/video subsystem and should be addressed together during camera protocol discovery phase.
