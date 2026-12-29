# MISSASI Hardware Acceptance Matrix

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Status:** All gates NOT RUN (E0 — no physical evidence)

---

## Acceptance Status Definitions

- **NOT TESTED:** No test performed
- **SIMULATION PASSED:** Simulation only — not physical acceptance
- **HOST TEST PASSED:** Host-level test only — not physical acceptance
- **BENCH TEST PASSED:** Physical bench test passed
- **VEHICLE TEST PASSED:** Vehicle installation test passed
- **FAILED:** Test performed and failed
- **BLOCKED:** Cannot execute without hardware/authorization

---

## Hardware Acceptance Register

| # | Component | Model/Revision | Required/Optional | Connection | Status | Test Equipment | Acceptance Procedure | Blockers |
|---|---|---|---|---|---|---|---|---|
| 1 | Raspberry Pi 5 | 8 GB | Required | NVMe/SD | NOT TESTED | Flash tool, serial console | Flash image, cold boot, warm reboot, power interruption, recovery | No Pi 5 hardware |
| 2 | Raspberry Pi 4B | 4/8 GB | Alternative | NVMe/SD | NOT TESTED | Flash tool, serial console | Same as Pi 5 | No Pi 4B hardware |
| 3 | Display | 7-inch+ touchscreen | Required | HDMI/DSI | NOT TESTED | Display, touch panel | Launch HMI, touch every control, calibration, day/night | No display |
| 4 | Audio DAC/AMP | TBD | Required | USB/I2S | NOT TESTED | Audio analyzer, speakers | Source changes, focus/ducking, clipping, latency | No audio hardware |
| 5 | AM/FM Tuner | TBD | Optional | USB/I2C | NOT TESTED | Antenna, signal generator | AM/FM tune, scan, seek, presets, RDS | No tuner |
| 6 | Bluetooth | TBD | Required | USB/UART | NOT TESTED | Android/iOS phones | Pair/reconnect, A2DP, AVRCP, HFP, PBAP | No BT module |
| 7 | GNSS/GPS | TBD | Required | USB/UART | NOT TESTED | GNSS antenna, offline maps | Cold fix, route, reroute, tunnel recovery | No GNSS receiver |
| 8 | Front Parking Camera | TBD | Optional | USB/CSI/analog | NOT TESTED | Camera, reverse trigger | Front activation, latency, disconnect recovery | No camera |
| 9 | Rear Parking Camera | TBD | Optional | USB/CSI/analog | NOT TESTED | Camera, reverse trigger | Rear activation, latency, disconnect recovery | No camera |
| 10 | Surround-view Cameras | 4× TBD | Optional | Synchronized | NOT TESTED | 4 cameras, calibration target | Calibration, stitching, blind spots | No cameras |
| 11 | 70mai A810 Lite | A810 Lite | Required | Wi-Fi/network | NOT TESTED | Camera, official app | Setting change/readback, decoded video, touchscreen control | **No camera, no capture env** |
| 12 | ESP32-S3 Controller | Heltec V3 (revision pending) | Required | UART/GPIO | NOT TESTED | Board, bench supply | Ignition, power-state, heartbeat, watchdog, OLED | **Board revision unverified** |
| 13 | CAN Interface | TBD | Optional | CAN transceiver | NOT TESTED | CAN adapter, bench/vehicle | Discovery, monitoring, PID/DTC, bus-off | No CAN hardware |
| 14 | OBD-II Interface | TBD | Optional | OBD-II adapter | NOT TESTED | OBD-II adapter, controlled bench | Discovery, PID/DTC, readiness | No OBD-II hardware |
| 15 | Steering Wheel Controls | TBD | Optional | GPIO/ADC | NOT TESTED | Controls, debounce circuit | Encoder, buttons, long press | No controls |
| 16 | Storage | NVMe/SD | Required | M.2/SD | NOT TESTED | Storage, power cycle | Endurance, latency, errors, full storage | No target storage |
| 17 | Cooling | TBD | Required | Heatsink/fan | NOT TESTED | Thermal camera, load test | Thermal throttling, temperature | No cooling hardware |
| 18 | Power Conversion | TBD | Required | DC-DC | NOT TESTED | Bench supply, multimeter | Ignition sense, brownout, crank drop, load dump | No power hardware |

---

## Safety Constraints

- Never use guessed GPIO assignments, vehicle mappings, or camera protocols
- Never replay captured CAN traffic onto a live vehicle bus
- Never treat a frozen frame as live video
- Never test vehicle-installed power or controls before protected bench validation
- Physical acceptance is separate from software test completion

---

## Summary

| Status | Count |
|---|---|
| NOT TESTED | 18 |
| SIMULATION PASSED | 0 |
| HOST TEST PASSED | 0 |
| BENCH TEST PASSED | 0 |
| VEHICLE TEST PASSED | 0 |
| FAILED | 0 |
| BLOCKED | 2 (A810 Lite, ESP32-S3) |

**No hardware acceptance gate has been executed. All hardware-dependent features remain unverified.**
