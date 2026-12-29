# MISSASI System Architecture Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Source:** FULL_SYSTEM_AUDIT.md, FEATURE_MATRIX.md, IMPLEMENTATION_LEDGER.md

---

## Product Boundary

| Component | Path | Owner | Status |
|---|---|---|---|
| MISSASI Python service | `MISSASI/` | MISSASI-owned | Core service foundation |
| Vendored Godwit foundation | `missasi/godwit/` | TrailCurrent/Godwit (vendored) | Upstream attribution retained |
| Auxiliary firmware | `firmware/` | MISSASI-owned | ESP32-S3 target |
| Android companion | `android/` | MISSASI-owned | Optional companion app |
| OS image/deployment | `os-image/`, `deploy/` | MISSASI-owned | Raspberry Pi image |
| Configuration | `config/` | MISSASI-owned | TOML configuration |
| Tests | `tests/` | MISSASI-owned | Unit and integration tests |
| Validation | `validation/` | MISSASI-owned | Release validation records |
| Research | `research/` | MISSASI-owned | Experimental data |
| Captures | `captures/` | MISSASI-owned | Sanitized protocol captures |
| Protocol | `protocol/` | MISSASI-owned | Protocol definitions |
| Docs | `docs/` | MISSASI-owned | Documentation |

---

## Service Interaction Graph

```
Ignition (ESP32-S3) → Power State Machine → MISSASI Main → ServiceCoordinator
                                                  ↓
                                           [Gateway, Camera, Audio, Video,
                                            Navigation, Vehicle, Diagnostics]
                                                  ↓
                                           Android Companion (optional)
                                                  ↓
                                           External Network (gateway, remote)
```

---

## Key Architectural Findings

1. **No explicit service dependency graph:** `ServiceCoordinator` starts services in tuple order with no declared dependencies, timeouts, or health registry. (FULL_SYSTEM_AUDIT.md: Architectural Risk Summary)

2. **Gateway vs. Core duplication risk:** Android companion and Python gateway each hold session/channel state; unpair previously did not invalidate the Android side. (FULL_SYSTEM_AUDIT.md: Architectural Risk Summary)

3. **Configuration/contract drift:** Declared config fields (`environment`, `camera_enabled`, `camera_request_timeout_seconds`) not fully consumed; docs contradict implementation. (FULL_SYSTEM_AUDIT.md: Architectural Risk Summary)

4. **Vendored foundation boundary:** `missasi/godwit/` documented as "do not edit unless adapter insufficient," but no CI step validates vendored-tree identity vs upstream commit or legal-file synchronization. (FULL_SYSTEM_AUDIT.md: Architectural Risk Summary)

5. **Android `MISSASI_CORE_ONLY` conditional** can let CI pass core compilation while never validating the application module. (FULL_SYSTEM_AUDIT.md: Architectural Risk Summary)

---

## Trust Boundaries

| Boundary | Direction | Default State | Activation Required |
|---|---|---|---|
| HMI → Backend | Inbound | Read-only | Explicit user action |
| Backend → OS | Outbound | Restricted | Systemd service |
| OS → Auxiliary Firmware | Bidirectional | UART only | Explicit config |
| Auxiliary Firmware → Vehicle | Outbound | Passive/read-only | Explicit authorization |
| Backend → Camera | Outbound | Disabled | `camera_enabled` (currently errors) |
| Backend → External Network | Outbound | Disabled | `gateway_enabled` |
| Android Companion → Backend | Bidirectional | Paired only | Explicit pairing |

---

## Hardware Abstraction Layers

| Layer | Path | Implemented | Verified |
|---|---|---|---|
| GPIO | `MISSASI/core/hardware/` | Partial | No |
| UART | `MISSASI/core/hardware/` | Partial | No |
| CAN | `MISSASI/vehicle/can/` | Not started | No |
| Camera | `MISSASI/camera/` | Blocked (config error) | No |
| Audio | `MISSASI/audio/` | Partial (backend unattached) | No |
| Video | `MISSASI/video/` | Partial (buffer only) | No |
| Display | `MISSASI/ui/` | Partial | No |
| Power | `MISSASI/vehicle/power.py` | Partial | No |

---

## Cross-Cutting Concerns

- **Lifecycle management:** `ServiceCoordinator` has lifecycle ordering and rollback but no explicit dependency graph, per-service timeout policy, health registry, or bounded task supervisor.
- **Configuration ownership:** Config schema defined in `MISSASI/core/config.py` but consumption is incomplete across service layers.
- **Protocol ownership:** Camera protocol discovery is the highest-risk unresolved subsystem; no endpoints, ports, auth flows, or stream formats are implemented.
- **Event propagation:** Events advance sequence but do not reliably update displayed snapshot (Android companion stale dashboard).
