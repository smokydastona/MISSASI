# MISSASI Dependency Map

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Python Dependencies

| Dependency | Version | Purpose | Risk |
|---|---|---|---|
| cryptography | >=43 | Encryption, TLS, WireGuard | HIGH — ABI mismatch with OpenSSL 3.6.5 blocks test collection locally |
| ruff | 0.11.2 | Linting/formatting (dev) | LOW — not installed in this environment |

## Android Dependencies

| Dependency | Version | Purpose | Risk |
|---|---|---|---|
| androidx.security:security-crypto | 1.1.0-alpha06 | Encrypted credential storage | MEDIUM — alpha dependency; migration to stable 1.0.0 required |
| Various AndroidX | — | UI, lifecycle, networking | LOW — standard AndroidX |

## Firmware Dependencies

| Dependency | Version | Purpose | Risk |
|---|---|---|---|
| PlatformIO | — | ESP32-S3 build | MEDIUM — requires PlatformIO installation; native tests use system C++ |
| Arduino/ESP32 core | — | ESP32-S3 runtime | MEDIUM — board revision verification required |

## System Dependencies

| Dependency | Version | Purpose | Risk |
|---|---|---|---|
| OpenSSL | 3.6.5 | System crypto library | HIGH — mismatched with cryptography wheel |
| Python | 3.14.10 | Runtime | LOW — exceeds requires-python >=3.11 |
| Java | 21 | Android build | LOW — Android CI uses Java 17; local host has Java 21 |
| Gradle | 8.9 | Android build | LOW — wrapper present |

---

## Dependency Conflicts

1. **cryptography/OpenSSL ABI mismatch:** Preinstalled `cryptography` 51.0.1 wheel was built against OpenSSL 1.x but system OpenSSL is 3.6.5. Symbol `EVP_PKEY_cmp` unresolved. Blocks 8 test modules from local collection.

2. **Android Java version mismatch:** Local host has Java 21; Android CI requires Java 17. Local Gradle builds blocked.

---

## Vendored Dependencies

| Component | Path | Upstream | Local Modifications | Integration Risk |
|---|---|---|---|---|
| TrailCurrent/Godwit | `missasi/godwit/` | TrailCurrentGodwit c63285a | MISSASI-specific recipes/image mods | HIGH — vendored tree contains MISSASI code despite prohibition; provenance not verified against declared commit |

---

## Circular Dependencies

None detected in static analysis. Service composition in `ServiceCoordinator` uses tuple ordering without declared dependency graph, creating implicit ordering coupling.

---

## External Integration Points

| Integration | Path | Protocol | Auth | Status |
|---|---|---|---|---|
| 70mai A810 Lite | `MISSASI/camera/` | Unknown | Unknown | BLOCKED — no implementation |
| WireGuard gateway | `MISSASI/gateway/` | WireGuard | QR fingerprint | Partial — public key enrollment missing |
| Android companion | `android/` | TLS | Pairing | Partial — lifecycle gaps |
| CAN/OBD vehicle | `MISSASI/vehicle/` | SocketCAN/OBD-II | None | Not implemented |
| NTPfy/webhook notifications | `MISSASI/notify/` | HTTP | None | Partial — SSRF protections added |
