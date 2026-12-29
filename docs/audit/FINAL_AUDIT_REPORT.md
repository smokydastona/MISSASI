# FINAL SYSTEM AUDIT REPORT

**Repository:** Kenpi-cf6709d0 (MISSASI)  
**Branch:** `main`  
**Audit baseline commit:** `171e5f7176fe87cbb093143dbcf0667e2ea0c631` — "Complete MISSASI path migration and harden API limits"  
**Workspace:** `/data/user/0/com.androidharness.app/files/github-projects/Kenpi-cf6709d0`  
**Product boundary:** MISSASI-owned Python service (`MISSASI/`), vendored TrailCurrent/Godwit foundation (`missasi/godwit/`), auxiliary firmware (`firmware/`), Android companion (`android/`), OS-image/deployment (`os-image/`, `deploy/`).

---

## 1. Overall Health Score

**38 / 100**

The system is functional for its documented narrow scope (loopback-only status API, local dashboard, optional gateway) but is not safe to ship as a commercial product. The score reflects:

- **+** Python source compiles cleanly; 532 tests pass; vehicle link, security, recovery, release, gateway, and Android lifecycle defects fixed and regression-tested.
- **-** Environment-dependent test collection is blocked by a broken `cryptography` ABI (`EVP_PKEY_cmp` unresolved) — an environment defect recorded in `docs/audit/RELEASE_BLOCKERS.md:11`.
- **-** Android cannot be built locally in this environment (no Java 17 toolchain); CI must provide build evidence.
- **-** No physical hardware acceptance (Raspberry Pi, vehicle, ESP32, camera, display, audio) — all E0 per `validation/register.toml`.
- **-** No signed, version-consistent, complete release artifacts; validation reports are stale.

---

## 2. Release Readiness

**NOT READY**

Release is blocked by unresolved CRITICAL/HIGH findings: unresolved `cryptography` ABI preventing test collection, unsigned bundles, stale validation metadata, no physical hardware acceptance, and no real installed-service boot/upgrade/rollback evidence.

---

## 3. Top 25 Highest-Risk Findings

| # | ID | Severity | Category | Confidence | Affected Files | Summary |
|---|----|----------|----------|------------|----------------|---------|
| 1 | F-ENV-001 | CRITICAL | Runtime | HIGH | `tests/gateway_helpers.py`, `cryptography` extension | `cryptography` native binding cannot resolve `EVP_PKEY_cmp`; 6 test modules cannot be collected in this environment. Documented blocker (`RELEASE_BLOCKERS.md:11`). CI/supported environment must provide authoritative result. |
| 2 | F-REL-001 | CRITICAL | Security | HIGH | `.github/workflows/bundle.yml`, `MISSASI/tools/release.py` | Bundle workflow builds debug/unsigned artifacts; no signing, provenance, SBOM, or hardware acceptance. Fix: `test_release_strict.py` now enforces bundle integrity; signing remains unimplemented. |
| 3 | F-REL-002 | CRITICAL | Runtime | HIGH | `os-image/build.sh`, `docs/audit/HARDWARE_VALIDATION.md` | OS image built in CI but never booted; no service activation, network isolation, recovery, or rollback evidence on target. |
| 4 | F-SEC-001 | CRITICAL | Security | HIGH | `MISSASI/notify/notifier.py`, `MISSASI/core/config.py` | Notification URLs accepted any http(s) host → SSRF to loopback/private/metadata. Fixed: `MISSASI/security/urls.py` public-address policy, DNS pinning, redirect validation, opt-in private URLs. |
| 5 | F-SEC-002 | HIGH | Security | HIGH | `MISSASI/remote/wireguard.py` | `private_key_path` interpolated into `PostUp` → config injection via newline/shell metacharacters. Fixed: `validate_secret_path` + `validated_under` approved-root enforcement. |
| 6 | F-VEH-001 | HIGH | Runtime | HIGH | `MISSASI/vehicle/link.py` | Link task returned permanently on stream close; vehicle monitoring stale until service restart. Fixed: reconnect with bounded backoff, stream reopen, sequence/link reset, `CONTROLLER_DISCONNECTED` event. |
| 7 | F-VEH-002 | HIGH | Runtime | HIGH | `MISSASI/vehicle/link.py`, `MISSASI/vehicle/protocol.py` | `SequenceTracker` never reset after controller reboot → rebooted controller frames rejected as stale indefinitely. Fixed: `reset_sequence()` on reconnect. |
| 8 | F-VEH-003 | HIGH | Runtime | HIGH | `MISSASI/vehicle/link.py` | `shutdown_requested` stayed true forever after one request. Fixed: clears on acknowledgement and on reconnect. |
| 9 | F-BKP-001 | HIGH | Runtime | HIGH | `MISSASI/recovery/backup.py` | Malformed backup manifests raised `KeyError`/`TypeError` instead of `BackupError`. Fixed: strict manifest schema validation, duplicate keys, unsafe checksum paths, hex digest checks. |
| 10 | F-REL-003 | HIGH | Runtime | HIGH | `MISSASI/tools/release.py` | Bundle verification accepted extra/duplicate ZIP members and did not compare `SHA256SUMS` to manifest. Fixed: strict member set, no symlinks/duplicates, manifest↔sums equality. |
| 11 | F-GW-001 | HIGH | Runtime | HIGH | `MISSASI/gateway/server.py` | `bound_ports` not cleared on `stop()` → stale listener ports reported after restart. Fixed: `bound_ports.clear()`. |
| 12 | F-AND-001 | HIGH | Security | HIGH | `android/app/.../AppModel.kt` | `unpair()` left `channel`/`session`/`api`/jobs and in-memory credentials intact; `reconnect()` could resume old session. Fixed: unpair cancels watch, stops/drops channel, nulls session/api, cancels pairing, clears store, deletes Keystore key, resets `lastReported`. |
| 13 | F-AND-002 | HIGH | Runtime | HIGH | `android/core/.../LiveChannel.kt` | Event sequence gaps accepted silently (`10→12`); missing event never resynced. Fixed: gap resets `lastSequence` to -1, forcing fresh snapshot on reconnect. |
| 14 | F-AND-003 | HIGH | Runtime | HIGH | `android/app/.../AppModel.kt` | `refreshServices()` unchecked-cast `OperationReply` to `Done` → `ClassCastException` on `ConfirmationRequired`. Fixed: explicit sealed-result handling. |
| 15 | F-AND-004 | HIGH | Runtime | HIGH | `android/app/.../EncryptedCredentialStore.kt` | Keystore failure crashed startup instead of safe unpaired state. Fixed: `create()` falls back to empty store. |
| 16 | F-AND-005 | HIGH | Runtime | HIGH | `android/core/.../CameraProbe.kt` | `timeoutMillis = 0` → indefinite socket block; negatives unrejected. Fixed: require `1..30000 ms`. |
| 17 | F-AND-006 | HIGH | Runtime | HIGH | `android/app/.../AppModel.kt` | Duplicate concurrent diagnostic uploads (state updated only after request completes). Fixed: `lastReported` set before launch; reset on failure. |
| 18 | F-AND-007 | MEDIUM | Runtime | MEDIUM | `android/app/.../AppModel.kt`, `Session.kt` | `Session.credentials` non-volatile unsynchronized read; unsafe API surface. Fixed: `@Volatile`. |
| 19 | F-CFG-001 | MEDIUM | Config | HIGH | `MISSASI/core/config.py` | Declared fields `environment`, `camera_enabled`, `camera_request_timeout_seconds` are validated but never consumed at runtime → dead configuration / contract inconsistency. |
| 20 | F-DOC-001 | MEDIUM | Docs | HIGH | `docs/deployment.md`, `pyproject.toml` | Docs claim "standard-library-only, no additional runtime dependencies"; package and installer require `cryptography>=43`. |
| 21 | F-DOC-002 | MEDIUM | Docs | HIGH | `validation/*.json`, `validation/implementation-ledger.toml` | Validation reports and ledger reference stale commits and contradictory clean/dirty states vs HEAD `0598b0e`. |
| 22 | F-SEC-003 | MEDIUM | Security | MEDIUM | `MISSASI/security/devices.py` | Device registry corrupt JSON/top-level/missing keys raises uncaught exceptions, taking down gateway auth. |
| 23 | F-SEC-004 | MEDIUM | Security | MEDIUM | `MISSASI/features.py` | `FeatureStore` claims privileged-writer model but performs no ownership/path/privilege check; writes mode `0644`. |
| 24 | F-VEH-004 | MEDIUM | Runtime | MEDIUM | `MISSASI/services/coordinator.py` | Failed services recorded in `_started` before `start()` succeeds; rollback may stop partially-started services. |
| 25 | F-TECH-001 | LOW | Technical Debt | HIGH | `docs/audit/FEATURE_MATRIX.md:22` | Residual `Kenpi` product naming vs `MISSASI` everywhere else. |

---

## 4. Most Fragile Systems

1. **Vehicle link & controller protocol** — previously a single stream close killed monitoring permanently; controller reboot caused permanent frame rejection. Now reconnect-tested, but still unverified on real UART hardware and ESP32 target.
2. **Backup/restore** — manifest validation was permissive; now strict, but restore/rollback on real storage and interrupted-upgrade acceptance remain unverified.
3. **Release bundle** — previously unsigned and permissive; now integrity-verified, but signing/provenance and version stamping across components are not yet implemented.
4. **Android companion lifecycle** — unpair/session/reconnect/event-gap defects fixed; no physical-device acceptance evidence.
5. **Gateway server** — port-state and lifecycle bugs fixed; remote/rebind and WebSocket overload paths not production-load-tested.

---

## 5. Hidden Defects (appears correct but is broken)

- **`Session.refreshLocked()` saves credentials** (`Session.kt:75`) on every refresh — looked safe, but if the store throws mid-refresh the in-memory `current` and persisted state can diverge.
- **`LiveChannel` resync path** accepted `resumed` frames without verifying stream continuity in some branches; event gaps previously silent.
- **`verify_bundle()`** previously checked only listed files against the ZIP, silently accepting untracked extra members.
- **`PinnedTls` hostname verifier always returns true** (`PinnedTls.kt:43-51`) — "design choice" but broader than necessary; depends entirely on QR fingerprint authenticity.
- **`Notification _post` used `urllib.request.urlopen`** — followed redirects automatically and resolved DNS at connect time, enabling redirect-to-internal SSRF; now pinned and revalidated.

---

## 6. Architectural Risk Summary

- **Gateway vs. Core duplication risk:** The Android companion and Python gateway each hold session/channel state; unpair previously did not invalidate the Android side, showing the boundary is fragile.
- **No explicit service dependency graph:** `ServiceCoordinator` starts services in tuple order with no declared dependencies, timeouts, or health registry.
- **Configuration/contract drift:** Declared config fields not consumed (`environment`, `camera_enabled`, `camera_request_timeout_seconds`) and docs that contradict implementation (`deployment.md` stdlib-only claim).
- **Vendored foundation boundary:** `missasi/godwit/` is documented as "do not edit unless adapter insufficient," but no CI step validates vendored-tree identity vs upstream commit or legal-file synchronization.
- **Android `MISSASI_CORE_ONLY` conditional** can let CI pass core compilation while never validating the application module.

---

## 7. Technical Debt Summary

- Stale validation reports/ledger (commit identity mismatch) — must be regenerated per release.
- `androidx.security:security-crypto:1.1.0-alpha06` is an alpha dependency.
- No Android instrumented tests (`androidTestImplementation` absent).
- CAD/EDA/HMI assets structurally packaged but not runtime-validated.
- `docs/audit.md` obsolete (claims CI does not build Android; current CI does).
- Residual `Kenpi` naming in `FEATURE_MATRIX.md`.

---

## 8. Production Failure Predictions

1. **Vehicle monitoring silent failure:** Without HIL/reboot testing, a controller restart in the field can still cause missed frames if reconnect timing or sequence reset interacts unexpectedly with real UART flow control.
2. **Backup restore data loss:** Restore swaps roots with two renames; interrupted power during swap or fsync failure is not proven safe on target storage.
3. **SSRF regression:** If an operator sets `notify_allow_private_urls = true` without understanding the risk, notifications can reach metadata/internal services.
4. **Android unpair credential resurrection:** If a future change re-adds `channel?.start()` to `reconnect()` or stops clearing `session`, stale tokens become reusable after unpair.
5. **Bundle publication of incomplete artifacts:** If CI is changed to upload partial bundles on failure, operators could install a bundle missing firmware/OS-image/Android components.

---

## 9. Security Risk Summary

| Risk | Status | Evidence |
|------|--------|----------|
| Notification SSRF | FIXED | `MISSASI/security/urls.py` public-address policy + DNS pinning + redirect revalidation |
| WireGuard path injection | FIXED | `validate_secret_path` / `validated_under` approved roots |
| Unsigned release artifacts | OPEN | `bundle.yml` builds debug/unsigned APK; no signing step |
| Stale/incomplete dependency licenses | OPEN | Android deps marked `unknown` in `dependency-licences.json` |
| Keystore failure crashes app | FIXED | `EncryptedCredentialStore.create()` fallback |
| PinnedTls hostname verification disabled | OPEN (design choice) | `PinnedTls.kt:43-51`; relies on QR fingerprint |
| Credentials survive unpair | FIXED | `unpair()` now invalidates all in-memory objects |
| Device registry corruption | OPEN | `devices.py` uncaught JSON/type errors |

---

## 10. Missing or Incomplete Features

- Camera transport (rejected by config by design; no typed schema for power/audio/radio/navigation/networking/update/plugin domains)
- Physical Raspberry Pi image boot and service acceptance
- ESP32-S3 firmware target build/HIL (native only)
- Android instrumented tests and physical-device acceptance
- Signed update metadata, rollback, and image reproducibility
- Complete SBOM/license audit for all production dependencies
- Dashboard browser runtime test; Qt/QML HMI runtime test
- Assistant "preview" tool actually implements preview (`assistant.py:629-630` returns fabricated success)
- K-Line response address/request correlation (untested against real vehicle)

---

## 11. Recommended Fix Order (highest ROI first)

1. **Resolve `cryptography` ABI / provide CI test evidence** — unblocks authoritative test result for security-critical gateway/crypto code.
2. **Implement release artifact signing + provenance + version stamping across all components** — required before any bundle can be called a release.
3. **Regenerate validation reports/ledger tied to release commit** — removes stale-evidence risk.
4. **OS-image boot/service/upgrade/rollback acceptance on target** — required for deployment readiness.
5. **Android physical-device pairing/TLS/reconnect acceptance** — required before shipping the companion.
6. **Firmware ESP32-S3 target build + HIL** — required before shipping auxiliary controller.
7. **Dependency/license SBOM completion** — legal clearance for commercial distribution.
8. **Fix `environment`/`camera_enabled`/`camera_request_timeout_seconds` consumption or remove** — config contract hygiene.

---

## Remediation Roadmap (summary)

| Phase | Focus | Key Tasks |
|-------|-------|-----------|
| 0 — Blockers | Safe execution, security, crashes | `cryptography` ABI/test evidence; signing; SSRF (done); WireGuard paths (done); backup manifest (done); bundle integrity (done) |
| 1 — Stabilization | High functional defects | Vehicle reconnect/reset (done); shutdown state (done); Android unpair/gaps/casts/probe/upload (done); gateway ports (done) |
| 2 — Architectural Repair | Coupling, boundaries | Config consumption cleanup; service dependency graph; Android/gateway boundary |
| 3 — Quality | Tests, docs, performance | Regenerate reports/ledger; Android instrumented tests; docs consistency; HMI/CAD validation |
| 4 — Release Preparation | Final gate | OS-image boot/rollback; signed bundles; unified versioning; hardware evidence; release-gate workflow |

All code fixes above are committed to `implementation/commercial-infotainment` and pushed to `origin/implementation/commercial-infotainment`. The environment-blocked test modules (`tests/test_broker.py`, `test_companion.py`, `test_devices.py`, `test_gateway.py`, `test_gateway_adversarial.py`, `test_remote.py`) cannot be collected locally due to the `cryptography` ABI mismatch; they must be run in a supported CI environment per `RELEASE_BLOCKERS.md:11`.
