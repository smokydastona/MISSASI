# MISSASI Hardware Compatibility Matrix

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Supported Platforms

| Platform | RAM | Status | Notes |
|---|---|---|---|
| Raspberry Pi 5 | 8 GB | Primary | Supported but not boot-verified |
| Raspberry Pi 4B | 4/8 GB | Alternative | Subject to verified performance requirements |

## Auxiliary Controller

| Board | Role | Status | Notes |
|---|---|---|---|
| Heltec WiFi LoRa 32 V3 (ESP32-S3) | Ignition, power, watchdog, sensors | Revision pending | Exact board revision verification required; not a complete CAN interface |

## Native Dashcam

| Camera | Role | Status | Notes |
|---|---|---|---|
| 70mai A810 Lite | Native dashcam | Baseline | Physical validation required; no protocol implementation |

## Additional Hardware Requirements (Evaluated, Not Verified)

AM/FM radio, Audio DAC, Audio amplification, Microphone, Bluetooth, GNSS/GPS, Front/rear parking cameras, Optional surround-view cameras, CAN interface, OBD-II interface, Steering-wheel controls, Physical buttons, Rotary controls, Storage, Cooling, Automotive power conversion, Electrical protection, Optional cellular connectivity.

---

## Compatibility Status: HARDWARE UNVERIFIED

No hardware compatibility has been physically verified. All hardware-dependent features remain at E0 evidence level.

**Do not represent proposed hardware as physically verified hardware.**
