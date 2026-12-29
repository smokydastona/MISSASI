# MISSASI Power Management Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Power Architecture Findings

| ID | Severity | Path | Lines | Finding |
|---|---|---|---|---|
| H-003 | HIGH | `firmware/src/main.cpp` | 68-87 | Firmware never executes power supervision |
| H-004 | HIGH | `MISSASI/main.py`, `MISSASI/vehicle/link.py` | 151-157, 169-179, 275-288 | Production runtime cannot acknowledge shutdown |
| H-005 | HIGH | `firmware/src/power_state_machine.cpp` | 125-155 | Ignition recovery reports RUNNING without link |
| H-006 | HIGH | `MISSASI/vehicle/power.py` | 22-24, 36-43 | Invalid voltage readings bypass protection |

---

## Power State Model

| State | Trigger | Preconditions | Status |
|---|---|---|---|
| Off | — | — | Not implemented |
| Starting | Ignition on | Board config valid | Partially implemented (loop has no runtime) |
| Running | Link established | g_power_machine.Update() called | NOT implemented |
| Ignition Lost | Ignition off | — | Not implemented |
| Shutdown | Shutdown request | shutdown_handler injected | NOT implemented |
| Sleep | — | — | Not implemented |
| Wake | Ignition/wake event | — | Not implemented |

---

## Safety Concerns

- No runtime adapter for input sampling, UART processing, state-machine updates
- No shutdown coordinator injection in production constructor
- No link-establishment precondition before RUNNING state
- No non-finite voltage validation
- No electrical protection (reverse-polarity, overvoltage, overcurrent, load-dump, thermal) represented in software

---

## Hardware Responsibilities (Not Software)

- Permanent battery power, accessory power, ignition sensing
- Reverse-polarity protection, overvoltage protection, overcurrent protection
- Automotive transient protection, load-dump protection
- Thermal protection, battery drain, parasitic current

Software must not be represented as a substitute for these electrical protections.
