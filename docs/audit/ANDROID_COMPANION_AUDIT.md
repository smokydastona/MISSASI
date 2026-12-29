# MISSASI Android Companion Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Companion Findings

| ID | Severity | Path | Lines | Finding | Status |
|---|---|---|---|---|---|
| H-007 | HIGH | `AppModel.kt` | 167-175 | Nullable ConnectivityManager dereferenced without null check | OPEN |
| H-008 | HIGH | `Session.kt`, `AppModel.kt` | 23,44-48,62-66; 204-218,233-247,254-262,272-282 | RevokedException uncaught; crashes assistant/service operations | OPEN |
| P1 | Companion | `LiveChannel.kt`, `MainActivity.kt` | 224-244; 146-157 | Stale dashboard: events never update snapshot | OPEN |
| P1 | Companion | `Pairer.kt`, `Api.kt`, `MainActivity.kt` | 25-27; 99-111; 204-209 | WireGuard incomplete: no public key enrollment | OPEN |
| P1 | Companion | `AppModel.kt`, `Session.kt` | 130-145,185-197,299-306; 59-76 | Session isolation: unpair leaves references active | OPEN |
| P2 | Companion | `AppModel.kt`, `MainActivity.kt` | 185-196; 303-304 | Manual diagnostics deduplication causes silent no-op | OPEN |
| P2 | Companion | `build.gradle.kts`, CI workflows | 7-33; 39-50; 85-93 | No release signing; debug APK distributed | OPEN |
| P2 | Companion | CI workflows, `android/app/src/` | 30-41,74-84 | No companion instrumented tests | OPEN |

---

## Build Status

- Android SDK platform 35 present
- Gradle wrapper present
- Local Gradle build blocked by missing Java 17 toolchain
- CI Android job runs with Java 17: `:core:test`, `:app:testDebugUnitTest`, `:app:lintDebug`, `:app:assembleDebug`, `:app:assembleRelease`, emulator smoke test
- CI result for `main@171e5f7`: Android job success (commit 088e752)

---

## Companion Capability Gaps

1. **No release signing configuration** — debug APK distributed
2. **No companion instrumented tests** — only emulator smoke test
3. **WireGuard public key enrollment missing** — remote connectivity unsupported
4. **Session isolation incomplete** — unpairing leaves API/session references active
5. **RevokedException handling missing** — potential uncaught crash
6. **Stale dashboard** — events don't update Compose snapshot

---

## Safety Verification

- Companion cannot bypass MISSASI safety policies (default-off optional functionality)
- Unsupported/restricted/unavailable operations represented accurately in config defaults
- MISSASI remains fully usable without Android companion (default-off gateway, pairing, remote access)
