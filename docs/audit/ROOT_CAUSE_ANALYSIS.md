# MISSASI Root Cause Analysis

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Root Cause Groups

### RC-01: Camera/Video Freshness State Not Invalidated

**Findings:** H-001, H-002, M-001  
**Immediate cause:** `_last_frame` retained on signal loss; timestamps not validated; invalid adapter returns share decoder-error handler  
**Underlying technical cause:** Freshness and transport state not separated from decoding/frame acceptance  
**Architectural cause:** Camera state machine lacks explicit invalidation on signal/source change  
**Why tests missed it:** No reconnection or source-switch test cases exist  
**Preventive measures:** State invalidation on signal loss; timestamp validation; transport/decode separation; regression tests for source switch and reconnection

### RC-02: Power State Machine Missing Link Establishment

**Findings:** H-003, H-004, H-005  
**Immediate cause:** Runtime loop contains only comments; no shutdown_handler injected; RUNNING entered without link check  
**Underlying technical cause:** No injectable runtime adapter; no shutdown coordinator; no link-establishment precondition  
**Architectural cause:** Power state machine and runtime are decoupled; production constructor omits dependencies  
**Why tests missed it:** Native tests compile but don't exercise full runtime; no shutdown coordinator test  
**Preventive measures:** Dependency injection for runtime adapter and shutdown coordinator; link-establishment precondition; runtime integration tests

### RC-03: Voltage Validation Incomplete

**Finding:** H-006  
**Immediate cause:** Only negative voltage rejected; NaN and infinity pass  
**Underlying technical cause:** No `math.isfinite()` check  
**Architectural cause:** Sensor-fault handling not defined at caller boundary  
**Why tests missed it:** No invalid voltage test cases (NaN, infinity)  
**Preventive measures:** `math.isfinite()` validation; explicit sensor-fault handling; boundary value tests

### RC-04: Android Null Safety and Exception Handling

**Findings:** H-007, H-008  
**Immediate cause:** Nullable service dereferenced; RevokedException outside handler scope  
**Underlying technical cause:** No null safety for system services; no centralized exception handling  
**Architectural cause:** Android lifecycle and session management not centralized  
**Why tests missed it:** JVM tests don't cover device-level service unavailability  
**Preventive measures:** Elvis operators for nullable services; centralized exception handling; instrumented device tests

### RC-05: Configuration Contract Drift

**Finding:** M-003  
**Immediate cause:** Declared config fields not consumed  
**Underlying technical cause:** Config schema defined but consumption layer incomplete  
**Architectural cause:** No config consumption audit or contract enforcement  
**Why tests missed it:** No config consumption verification tests  
**Preventive measures:** Config schema consumption validation; docs-implementation alignment checks

### RC-06: Release Artifact Integrity Gaps

**Findings:** H-010, OS-11 through OS-15  
**Immediate cause:** No signing; incomplete bundle verification; version inconsistency  
**Underlying technical cause:** No release gate enforcement for signing/completeness/version consistency  
**Architectural cause:** Release pipeline lacks integrity gates  
**Why tests missed it:** Bundle verification tests don't enforce completeness  
**Preventive measures:** Signing gate; complete bundle verification; version consistency check; release gate workflow

---

## Defect Classes Likely from Same Root Causes

| Root Cause | Related Defects Likely |
|---|---|
| RC-01 (camera freshness) | Any state that inherits stale values on reconnection (audio session, vehicle link, GPS fix) |
| RC-02 (power state machine) | Any runtime that starts without dependency injection; any shutdown that doesn't acknowledge |
| RC-03 (voltage validation) | Any sensor reading without finiteness validation (GNSS coordinates, temperature, current) |
| RC-04 (Android null safety) | Any Android system service call without null check; any exception outside handler scope |
| RC-05 (config drift) | Any declared config field without consumption test |
| RC-06 (release integrity) | Any release artifact without signing/completeness/version verification |
