# MISSASI Camera Protocol Evidence Register

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Target:** 70mai A810 Lite (native dashcam subsystem)

---

## Protocol Discovery Status

| # | Discovery Requirement | Status | Evidence Class | Evidence Location |
|---|---|---|---|---|
| 1 | Exact camera model | NOT STARTED | — | N/A |
| 2 | Exact firmware version | NOT STARTED | — | N/A |
| 3 | Official application version | NOT STARTED | — | N/A |
| 4 | Camera network topology | NOT STARTED | — | N/A |
| 5 | Connection establishment | NOT STARTED | — | N/A |
| 6 | Authorized official app communication capture | NOT STARTED | — | N/A |
| 7 | Authentication behavior | NOT STARTED | — | N/A |
| 8 | Session establishment | NOT STARTED | — | N/A |
| 9 | Settings retrieval | NOT STARTED | — | N/A |
| 10 | Settings modification commands | NOT STARTED | — | N/A |
| 11 | Independent settings readback | NOT STARTED | — | N/A |
| 12 | Live-preview transport | NOT STARTED | — | N/A |
| 13 | Actual stream format | NOT STARTED | — | N/A |
| 14 | Stream decoding requirements | NOT STARTED | — | N/A |
| 15 | Camera behavior during connection loss | NOT STARTED | — | N/A |
| 16 | Camera recording independence | NOT STARTED | — | N/A |

---

## Current Implementation State

`MISSASI/core/config.py:68-71`:
```python
if self.camera_enabled:
    raise ConfigurationError("camera transport is not implemented")
```

Camera transport is explicitly blocked at configuration load. No endpoints, ports, authentication flows, commands, media formats, or stream URLs are implemented or documented in the codebase.

---

## Camera Subsystem Defects (Static Analysis)

| ID | Severity | Path | Lines | Summary |
|---|---|---|---|---|
| H-001 | HIGH | `MISSASI/camera/parking.py` | 46-50, 60-65 | Parking camera reports LIVE after signal loss/source change — `_last_frame` retained on signal loss |
| H-002 | HIGH | `MISSASI/camera/parking.py` | 52-55, 64-65 | Invalid timestamps conceal frozen video — no finiteness/future validation |
| M-001 | MEDIUM | `MISSASI/camera/control.py` | 150-164 | Malformed responses overstate transport evidence — invalid returns share decoder-error handler |

---

## Video Subsystem Defects (Static Analysis)

| ID | Severity | Path | Lines | Summary |
|---|---|---|---|---|
| M-002 | MEDIUM | `MISSASI/video/buffer.py` | 78-84, 93-97 | Stall detection depends on metrics polling — no independent last-arrival timestamp |

---

## Evidence Provenance Register

No protocol evidence exists in the repository. All 16 discovery requirements are NOT STARTED. No sanitized captures, no authorized communication records, no stream format documentation, no authentication flow documentation.

---

## Required Next Steps (Discovery Phase 1)

1. Obtain physical 70mai A810 Lite camera
2. Document exact model and firmware version
3. Capture authorized official application communication
4. Discover authentication and session establishment
5. Discover settings retrieval and modification commands
6. Discover live-preview transport and stream format
7. Verify camera recording independence under MISSASI failure
8. Complete Camera Control Gate (GATE A)
9. Complete Live Preview Gate (GATE B)
10. Complete Kenwood Control Gate (GATE C) where required

---

## Blocking Conditions

- **BLOCKED — PHYSICAL VALIDATION REQUIRED:** No physical 70mai A810 Lite available
- **BLOCKED — NO AUTHORIZED CAPTURE ENVIRONMENT:** No authorized official app communication capture
- **Do not assume compatibility** based on other 70mai camera models or firmware versions
- **Do not invent** endpoints, ports, authentication mechanisms, commands, media formats, or stream URLs
