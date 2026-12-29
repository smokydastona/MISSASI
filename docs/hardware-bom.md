# MISSASI hardware bill of materials

Standalone double-DIN, open-source automotive infotainment build based on
TrailCurrent Godwit with Kenpi integration. Mordecai and its dedicated
computing hardware are excluded from this list.

Prices are intentionally omitted. Each part is separated into essential,
recommended, optional, vehicle-dependent, or conditional categories so the
build can be staged incrementally.

This BOM is a cross-reference against the locked platform standard in
`docs/hardware-standard.md`. That document remains the single source of truth
for platform-level decisions (Raspberry Pi 5 target, Heltec ESP32-S3 auxiliary
controller, wiring and safety rules). This document lists components only.

### Availability verification

Component availability was checked against manufacturer and major retailer
listings. Items marked as discontinued or end-of-life below have documented
replacements.

| Component | Status | Notes |
|-----------|--------|-------|
| Raspberry Pi 5 8 GB | Available | In stock at Raspberry Pi resellers. |
| Creative Sound Blaster Play! 3 | Discontinued | Out of stock on Creative's site. Replaced by Sound Blaster Play! 4 (USB Audio class-compliant, works on Linux). |
| RTL-SDR Blog V4 | End of life | R828D tuner chip discontinued; remaining stock expected to last through 2025. Replaced by RTL-SDR Blog V3. |
| Waveshare ESP32-S3 Knob Touch LCD 1.8 | Available | Listed on Waveshare's site and major retailers. |
| Waveshare 2-CH CAN FD HAT | Available | Listed on Waveshare's site and major retailers. |
| Heltec WiFi LoRa 32 V3 | Available | Listed on Heltec's site and major retailers. A V4 revision also exists. |
| u-blox ZED-F9P | Available | Active u-blox product; datasheet and integration manual published. |
| 70mai A810 Lite | Available | Listed on 70mai's official site. |
| 7-inch DSI touchscreen | Available | Raspberry Pi Touch Display 2 (5/7/10 inch) and third-party 7-inch DSI panels in stock. |

Individual part numbers and board revisions should still be confirmed against
the physical product before ordering, as vendor SKUs change without notice.

| Priority tier | Meaning |
|---------------|---------|
| Essential | Required for a functional standalone infotainment build. |
| Recommended | Strongly advised for a reliable automotive installation. |
| Optional | Upgrade or convenience item; not required at first bring-up. |
| Vehicle dependent | Needed only if the target vehicle requires it (factory amplifier, CAN harness, etc.). |
| Conditional | Depends on validation results before purchasing (Kenpi dashcam streaming, surround-view stitching, etc.). |

## 1. Main computing hardware

Raspberry Pi 5 8 GB — main MISSASI computer. Handles navigation, multimedia,
cameras, vehicle diagnostics and the interface.

Active cooler with NVMe carrier — combines processor cooling and high-speed
storage expansion.

1 TB NVMe SSD — operating system, offline maps, music, diagnostic logs and
camera recordings.

| Part | Qty | Priority |
|------|-----|----------|
| Raspberry Pi 5, 8 GB | 1 | Essential |
| Active cooler | 1 | Essential |
| M.2 NVMe carrier | 1 | Essential |
| 1 TB NVMe SSD | 1 | Essential |
| 64 GB high-endurance microSD | 1 | Recovery |
| Powered USB 3.0 hub | 1 | Essential |
| GPIO stacking header | 1 | Essential |
| PCIe ribbon cable | 2 | Essential + spare |
| RTC backup battery | 1 | Recommended |
| Hardware watchdog controller | 1 | Recommended |
| USB-to-TTL debug adapter | 1 | Recommended |

Platform note: Godwit supports Raspberry Pi 5 including NVMe storage,
touchscreen displays and dual CAN FD, making it suitable for MISSASI bench
development.

## 2. Display and physical controls

7-inch capacitive touchscreen — minimum 1024 × 600 resolution. Prefer
1280 × 720 or higher, sunlight-readable brightness and anti-glare coating.

Programmable rotary display knobs — two programmable haptic rotary controls
for volume, navigation, media and other functions (Waveshare ESP32-S3 Knob
Touch LCD 1.8 reference).

| Part | Qty |
|------|-----|
| 7-inch capacitive touchscreen | 1 |
| Programmable rotary display knobs | 2 |
| DSI display ribbon cable | 2 |
| Display power cable | 1 |
| Anti-glare screen protector | 1 |
| Ambient light sensor | 1 |
| Physical power button | 1 |
| Physical home button | 1 |
| Physical mute button | 1 |
| Physical back button | 1 |
| Programmable shortcut buttons | 2–4 |
| Illuminated button controller | 1 |
| Button wiring harness | 1 |
| Steering wheel control interface | 1 |

A 9-inch or 10.1-inch floating display is another option, but a conventional
double-DIN opening is approximately 180 × 100 mm. Measure the complete display
assembly, not just the visible screen.

## 3. Automotive power supply and protection

Automotive DC-DC power supply — regulated power with transient, cold-cranking
and reverse-polarity protection. A normal Raspberry Pi power supply or
inexpensive buck converter is not sufficient for vehicle electrical
conditions.

Dedicated fused power distribution — separately protected circuits for the
computer, display, cameras, USB accessories and audio equipment.

| Part | Qty |
|------|-----|
| Automotive-rated 12 V to 5 V DC-DC converter | 1 |
| Protected 12 V accessory power regulator | 1 |
| Automotive load-dump protection circuit | 1 |
| Automotive TVS protection components | As needed |
| Reverse-polarity protection circuit | 1 |
| Overvoltage protection circuit | 1 |
| Undervoltage protection circuit | 1 |
| Overcurrent protection circuit | 1 |
| Ignition/ACC sensing circuit | 1 |
| Programmable shutdown controller | 1 |
| Low-voltage battery disconnect | 1 |
| Supercapacitor or protected shutdown backup supply | 1 |
| Automotive fuse distribution block | 1 |
| Inline fuse holders | 3–5 |
| Automotive blade fuse assortment | 1 kit |
| Automotive relays and sockets | 2–4 |
| EMI suppression filter | 1 |
| Ferrite noise suppressors | 4–8 |
| Power distribution terminal block | 1 |
| Ground distribution block | 1 |
| Battery voltage monitoring module | 1 |
| Current monitoring module | 1 |
| Master service disconnect | 1 |

Size the power supply against the combined maximum consumption of the
computer, display, cameras and USB devices, with additional headroom. The
amplifier should have its own appropriately fused supply.

## 4. Auxiliary microcontroller

This subsystem handles low-level monitoring and power management independently
of Linux. Matches the existing Kenpi auxiliary hardware standard, subject to
board revision verification.

Responsibilities include ignition detection, shutdown coordination, voltage
monitoring, temperature monitoring, watchdog recovery and auxiliary telemetry.

| Part | Qty |
|------|-----|
| ESP32-S3 auxiliary controller | 1 |
| Compatible protected CAN transceiver | 1 |
| LoRa antenna matched to regional frequency | 1 |
| Protected ignition sensing input | 1 |
| Optoisolated digital input module | 1 |
| GPIO expansion module | 1 |
| Logic-level converter | 1 |
| Voltage sensing circuit | 1 |
| Temperature sensors | 2–3 |
| Hardware reset control circuit | 1 |
| USB programming cable | 1 |

## 5. Audio and sound system

USB audio interface with microphone input — straightforward audio interface
used in the upstream Godwit Raspberry Pi build. The previously referenced
Creative Sound Blaster Play! 3 is discontinued; the Sound Blaster Play! 4 is
its current replacement and is USB-Audio class-compliant, so it works on Linux
without vendor drivers.

Four-channel automotive Class-D amplifier — required if the vehicle does not
have a compatible factory amplifier.

| Part | Qty | Priority |
|------|-----|----------|
| USB audio interface with microphone input | 1 | Essential |
| Four-channel automotive amplifier | 1 | Vehicle dependent |
| Automotive digital signal processor | 1 | Recommended |
| Hands-free directional microphone | 1–2 | Essential |
| Microphone extension cable | 1 | Essential |
| Shielded RCA cables | 2 pairs | Essential |
| Audio ground-loop isolator | 1 | As needed |
| Factory amplifier integration harness | 1 | Vehicle dependent |
| Amplifier remote-turn-on circuit | 1 | Essential |
| Front speakers | 2 | If replacing |
| Rear speakers | 2 | If replacing |
| Tweeters | 2 | Optional |
| Speaker crossovers | 2 pairs | Optional |
| Subwoofer | 1 | Optional |
| Subwoofer amplifier | 1 | Optional |
| Speaker wiring | As needed | Essential |
| Auxiliary 3.5 mm input socket | 1 | Optional |

The audio system should support independent volume control for navigation,
music, telephone calls and system alerts.

## 6. AM/FM and digital radio

Dedicated AM/FM tuner or compatible SDR receiver — Linux-compatible
software-defined radio receiver for radio experimentation and reception.

RTL-SDR Blog V3 is the current reference example; the Blog V4 has reached
end of life (its R828D tuner chip is no longer in production). A dedicated
automotive radio tuner with RDS support is preferred for commercial head-unit
quality.

| Part | Qty | Priority |
|------|-----|----------|
| Dedicated AM/FM tuner or compatible SDR receiver | 1 | Essential |
| Secondary SDR receiver for background scanning | 1 optional | Optional |
| Factory antenna adapter | 1 | Recommended |
| Powered antenna adapter | 1 if required | Vehicle dependent |
| Antenna phantom-power injector | 1 if required | Vehicle dependent |
| AM/FM bandpass filter | 1 | Recommended |
| Shielded antenna coaxial cable | 1 | Essential |
| SMA antenna adapters | Assortment | Recommended |
| External automotive radio antenna | 1 if required | Vehicle dependent |
| DAB/DAB+ receiver | Optional | Optional |
| HD Radio-compatible tuner | Optional | Optional |

HD Radio requires compatible decoding hardware or software.

## 7. GPS and navigation

u-blox ZED-F9P GNSS receiver — premium multi-band option. A less expensive
multi-constellation receiver is sufficient for ordinary navigation.

External active GNSS antenna — improves reception when the main computer is
installed behind the dashboard.

| Part | Qty | Priority |
|------|-----|----------|
| Multi-constellation GNSS receiver | 1 | Essential |
| External active GNSS antenna | 1 | Recommended |
| GNSS antenna extension cable | 1 | Recommended |
| Six-axis or nine-axis IMU | 1 | Recommended |
| Accelerometer and gyroscope | Included in IMU | Included |
| USB/UART GNSS interface | 1 | Essential |
| GNSS backup battery | 1 if supported | Recommended |
| Barometric pressure sensor | Optional | Optional |
| High-rate GNSS receiver for performance logging | Optional upgrade | Optional |

## 8. Front and rear parking cameras

Waterproof front parking camera and waterproof rear reversing camera.

Choose cameras with good low-light performance, low latency, wide dynamic
range and IP67/IP69K-rated housings where appropriate.

Do not purchase AHD cameras without verifying that the selected capture
hardware supports their exact resolution and signal format.

| Part | Qty | Priority |
|------|-----|----------|
| Waterproof front parking camera | 1 | Essential |
| Waterproof rear parking camera | 1 | Essential |
| Linux-compatible video capture interfaces | 2 if required | Vehicle dependent |
| Camera power regulators | 2 | Essential |
| Camera extension cables | 2 | Essential |
| Shielded video cables | 2 | Essential |
| Protected reverse-gear trigger interface | 1 | Essential |
| Camera mounting brackets | 2 | Essential |
| Waterproof cable connectors | 2 sets | Essential |
| Rubber cable grommets | Assortment | Essential |
| Camera power noise filters | 2 | Recommended |
| Hardware video switching module | Optional | Optional |
| Independent backup-camera monitor | Optional | Optional |

## 9. Optional 360-degree surround-view system

Wide-angle fisheye cameras (front, rear, left mirror, right mirror). Could
replace the separate front and rear parking cameras if the selected system
provides independent low-latency camera views.

A dedicated surround-view processor is recommended rather than assuming the
main Pi can simultaneously stitch four camera feeds, run navigation and
handle every other infotainment task.

| Part | Qty | Priority |
|------|-----|----------|
| Wide-angle fisheye front camera | 1 | Optional |
| Wide-angle fisheye rear camera | 1 | Optional |
| Left mirror fisheye camera | 1 | Optional |
| Right mirror fisheye camera | 1 | Optional |
| Synchronized four-channel video capture controller | 1 | Optional |
| Dedicated surround-view processor | 1 if needed | Optional |
| Calibration mats | 1 set | Optional |
| Camera mounting housings | 4 | Optional |
| Waterproof camera wiring harnesses | 4 | Optional |
| Camera power distribution module | 1 | Optional |
| Video output capture interface | 1 if needed | Optional |

## 10. Kenpi and dashcam integration

70mai A810 Lite — independent dashcam with planned MISSASI integration
through Kenpi. The goal is to run Kenpi on the primary MISSASI computer if
performance and compatibility permit.

However, the camera protocol, verified setting changes and actual live-stream
decoding remain validation gates. Do not purchase additional video conversion
hardware until those requirements are established.

Repository: https://github.com/smokydastona/Kenpi

| Part | Qty | Priority |
|------|-----|----------|
| 70mai A810 Lite dashcam | 1 | Essential |
| Compatible rear dashcam camera | 1 optional | Optional |
| Compatible hardwire parking-mode kit | 1 | Essential |
| High-endurance dashcam microSD card | 1 | Essential |
| Dedicated Linux-compatible USB Wi-Fi adapter | 1 | Recommended |
| Dashcam power wiring | 1 set | Essential |
| Dashcam mounting adhesive | 1 kit | Essential |
| Camera network diagnostic adapter | Optional | Optional |
| Dedicated Raspberry Pi for Kenpi | Conditional | Conditional |
| Additional storage and cooling for Kenpi Pi | Conditional | Conditional |

## 11. CAN-bus and vehicle diagnostics

Dual-channel CAN FD interface — Waveshare 2-CH CAN FD HAT reference, used in
the upstream Godwit Pi 5 build but requires suitable automotive protection.

Independent USB-CAN FD-B diagnostic adapter — independent CAN development and
diagnostic interface.

Initial vehicle CAN integration should be passive and read-only. Do not add
termination resistors to an already correctly terminated vehicle bus or enable
unrestricted transmission.

| Part | Qty | Priority |
|------|-----|----------|
| Dual-channel CAN FD interface | 1 | Essential |
| Galvanically isolated CAN interface | 1–2 | Recommended |
| Independent USB-CAN FD diagnostic adapter | 1 | Recommended |
| OBD-II breakout harness | 1 | Essential |
| OBD-II diagnostic adapter | 1 | Essential |
| OBD-II extension cable | 1 | Recommended |
| CAN twisted-pair wiring | As needed | Essential |
| Switchable 120-ohm termination resistors | 2 | Recommended |
| CAN transient protection components | As needed | Essential |
| LIN-bus interface | Vehicle dependent | Vehicle dependent |
| K-Line diagnostic interface | Older vehicles | Vehicle dependent |
| Automotive Ethernet interface | Newer vehicles | Vehicle dependent |
| Steering wheel CAN decoder | Vehicle dependent | Vehicle dependent |
| Resistive steering wheel button interface | Vehicle dependent | Vehicle dependent |
| Vehicle-specific CAN harness | 1 | Vehicle dependent |
| Protected digital signal input module | 1 | Recommended |

## 12. Wireless and network connectivity

The secondary Wi-Fi interface is particularly useful because the dashcam may
require a direct wireless connection while MISSASI simultaneously maintains
internet access.

| Part | Qty | Priority |
|------|-----|----------|
| Integrated Pi Wi-Fi/Bluetooth | Included | Essential |
| Secondary USB Wi-Fi adapter | 1 | Recommended |
| USB Bluetooth adapter | 1 | Conditional |
| Compact Gigabit Ethernet switch | 1 | Optional |
| Short Ethernet patch cables | 2–3 | Optional |
| 4G LTE or 5G modem | 1 | Optional |
| Cellular SIM card | 1 | Optional |
| External cellular MIMO antennas | 2–4 | Optional |
| External Wi-Fi antenna | 1–2 | Recommended |
| USB modem interface | 1 | Optional |
| Automotive cellular router | 1 | Alternative to modem |
| Combined roof-mounted antenna assembly | 1 | Optional |

## 13. Parking sensors and proximity monitoring

Rear and front waterproof ultrasonic parking sensors.

Optional advanced sensors include automotive radar and blind-spot monitoring
modules. These require separate validation and must not be treated as
replacements for certified vehicle safety systems.

| Part | Qty | Priority |
|------|-----|----------|
| Rear waterproof ultrasonic parking sensors | 4 | Optional |
| Front waterproof ultrasonic parking sensors | 4 | Optional |
| Parking sensor controller with documented interface | 1 | Optional |
| Sensor wiring harness | 1 set | Optional |
| Audible warning buzzer | 1 | Optional |
| Sensor mounting collars | 8 | Optional |
| Bumper drilling tool | 1 | Optional |
| Protected controller power supply | 1 | Optional |

## 14. Additional vehicle sensors

Prefer existing factory sensor readings through supported vehicle interfaces
instead of installing duplicate sensors.

| Part | Qty | Priority |
|------|-----|----------|
| External TPMS receiver | 1 | Optional |
| Compatible tire pressure sensors | 4 | Optional |
| Interior temperature sensor | 1 | Optional |
| Exterior temperature sensor | 1 | Optional |
| Humidity sensor | 1 | Optional |
| CO₂ sensor | 1 | Optional |
| VOC air-quality sensor | 1 | Optional |
| Particulate matter sensor | 1 | Optional |
| Ambient light sensor | 1 | Recommended |
| Battery current sensor | 1 | Recommended |
| Battery voltage sensor | 1 | Recommended |
| Accelerometer/IMU | Shared with navigation | Shared |
| Enclosure temperature sensors | 2 | Optional |
| Cooling fan speed monitoring | 1 | Optional |
| Door-state sensing interface | Optional | Optional |
| Washer fluid monitoring interface | Optional | Optional |
| Fuel-level monitoring interface | Optional | Optional |

## 15. USB ports and phone integration

Dashboard USB-C data port, dashboard USB-A data port, charging modules and
panel-mount extension cables.

Android Auto and Apple CarPlay compatibility is a separate software and
licensing consideration. Purchasing a generic USB dongle does not guarantee
compatibility with MISSASI.

| Part | Qty | Priority |
|------|-----|----------|
| Dashboard USB-C data port | 1 | Essential |
| Dashboard USB-A data port | 1 | Essential |
| USB-C Power Delivery charging module | 1 | Recommended |
| USB-A charging module | 1 | Recommended |
| USB panel-mount extension cables | 2–4 | Essential |
| USB power switches | 2 | Recommended |
| USB ESD protection modules | As needed | Recommended |
| USB power/current monitoring module | 1 | Recommended |
| Qi wireless charging pad | Optional | Optional |
| NFC reader | Optional | Optional |
| Android Auto/CarPlay interface | Conditional | Conditional |

## 16. Double-DIN enclosure and mounting

Vehicle-specific double-DIN fascia — conventional double-DIN opening is
approximately 180 × 100 mm.

For printed components, avoid ordinary PLA behind a dashboard. Use
appropriately heat-resistant materials such as ASA, suitable ABS or
automotive-rated engineering plastics.

| Part | Qty | Priority |
|------|-----|----------|
| Vehicle-specific double-DIN fascia | 1 | Vehicle dependent |
| Double-DIN mounting cage | 1 | Essential |
| Custom internal electronics enclosure | 1 | Essential |
| Metal mounting brackets | 2 | Essential |
| Touchscreen mounting frame | 1 | Essential |
| Rotary knob mounting brackets | 2 | Essential |
| Removable rear service panel | 1 | Recommended |
| Aluminum heat spreader | 1 | Recommended |
| High-temperature enclosure cooling fans | 1–2 | Recommended |
| Fan guards | 1–2 | Recommended |
| Ventilation grilles | 2 | Recommended |
| Thermal pads | Assortment | Recommended |
| Thermal paste | 1 | Recommended |
| Brass threaded inserts | Assortment | Essential |
| M2, M2.5, M3 and M4 screws | Assortment | Essential |
| PCB standoffs | Assortment | Essential |
| Vibration-dampening mounts | 4–8 | Essential |
| Anti-rattle automotive foam tape | 1 roll | Recommended |
| Cable strain-relief fittings | Assortment | Essential |
| Flame-retardant enclosure material | As needed | Essential |

## 17. Optional commercial head-unit features

| Hardware | Additional functionality |
|----------|--------------------------|
| Secondary dashboard display | Passenger information |
| Head-up display | Navigation and vehicle information |
| Rear passenger display | Rear entertainment |
| RGB ambient lighting controller | Custom interior lighting |
| NFC reader | User profiles and shortcuts |
| USB media reader | Removable music and video |
| External SSD | Expanded recording storage |
| Trailer camera receiver | Towing visibility |
| Trailer TPMS receiver | Trailer tire monitoring |
| Garage door interface | Compatible garage integration |
| External weather sensor | Environmental monitoring |
| Independent emergency buzzer | Critical hardware alerts |
| Physical service-mode switch | Maintenance access |
| Internal diagnostic OLED | Troubleshooting without main display |
| Hardware microphone mute switch | Privacy |
| Hardware camera disable switch | Privacy |
| Secure element or TPM | Hardware-backed credentials |
