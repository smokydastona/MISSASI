# MISSASI Firmware Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Target:** SX1262 LoRa V3 ESP32-S3 (Heltec WiFi LoRa 32 V3 family)

---

## Firmware Findings

| ID | Severity | Path | Lines | Finding |
|---|---|---|---|---|
| H-003 | HIGH | `firmware/src/main.cpp` | 68-87 | Firmware never executes power supervision |
| H-005 | HIGH | `firmware/src/power_state_machine.cpp` | 125-155 | Ignition recovery reports RUNNING without link |

---

## Firmware Responsibilities (Intended)

- Ignition sensing
- Vehicle power-state monitoring
- Raspberry Pi sleep/wake coordination
- Host heartbeat monitoring
- Auxiliary sensors
- Telemetry
- Diagnostic OLED
- Optional LoRa communication
- Watchdog and recovery coordination

---

## Firmware Gaps

1. **No runtime execution** — main.cpp ready-state loop contains only comments
2. **No link establishment precondition** — power_state_machine.cpp enters RUNNING without valid link
3. **No board revision verification** — exact ESP32-S3 hardware revision not confirmed
4. **No complete CAN interface** — ESP32-S3 alone does not provide automotive CAN; separate transceiver required
5. **No native firmware tests passing** — clang++ path issue prevents local execution

---

## Build & Toolchain

- Native test compiler selectable via `CXX` environment variable
- PlatformIO build supported (`pio run -e esp32s3`)
- Host tests compile with system C++ toolchain (no Espressif toolchain required)
- Local native test execution blocked by clang++ invocation path issue

---

## Safety Verification

- No default pin assignment activates unsafe behavior (verified by absence of GPIO activation code)
- No transport activation by default (all communications require explicit configuration)
- Board config unverified-lockout preserved (invalid config produces no I/O)
