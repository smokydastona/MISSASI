# MISSASI hardware validation register

This register separates software implementation from physical evidence. Empty evidence fields are intentional.

| Gate | Required hardware | Procedure | Evidence required | Current state |
|---|---|---|---|---|
| Pi image boot | Raspberry Pi 5 8 GB; Pi 4B alternative | Flash reproducible image, cold boot, warm reboot, power interruption, recovery | image checksum, boot logs, timings, hardware identity | NOT RUN |
| Display/touch | Actual 7-inch-or-larger target display and touch panel | Launch HMI, touch every supported control, calibration, day/night, failure fallback | photos/video, input logs, resolution, latency | NOT RUN |
| Power | Protected bench supply, verified auxiliary controller, ignition/accessory wiring | debounce, delayed start, crank interruption, brownout, shutdown acknowledgement, thermal fault | wiring revision, measured voltages, event log, recovery results | NOT RUN |
| Audio | Actual amplifier/DAC/microphone/speakers | source changes, focus/ducking, clipping, latency, hotplug, long playback | device IDs, routing, measurements, soak log | NOT RUN |
| Radio | Verified AM/FM tuner and antenna | AM/FM tune, scan, seek, presets, RDS, reception loss | tuner model, frequencies, recordings, signal data | NOT RUN |
| Bluetooth | Android and iOS phones | pair/reconnect, A2DP, AVRCP, HFP, PBAP, call routing | phone models/OS, profile negotiation, call/audio evidence | NOT RUN |
| GPS/navigation | GNSS receiver and installed offline map set | cold fix, route, reroute, tunnel/loss recovery, voice guidance | satellite/fix data, route logs, offline proof | NOT RUN |
| Projection | Licensed/compatible transport and Android/iOS phones | wired/wireless connection, touch/audio/mic, reconnect, source switch | compatibility matrix and licensing evidence | NOT RUN |
| Parking camera | Verified UVC/CSI/analog/IP cameras and reverse trigger | front/rear activation, latency, stale-frame/disconnect recovery | camera IDs, frame metrics, trigger logs | NOT RUN |
| Surround view | Four synchronized cameras with measured geometry | intrinsic/extrinsic calibration, stitch, missing-camera diagnostics | calibration files, geometry, latency and scenario results | NOT RUN |
| A810 Lite | Actual 70mai A810 Lite, official app, authorized capture environment | setting change/readback, decoded video, touchscreen control | sanitized request/response, readback, decoded frames, UI evidence | NOT RUN |
| Vehicle communication | Passive CAN/OBD adapter, controlled bench or authorized vehicle | discovery, listen-only monitoring, PID/DTC/readiness, bus-off recovery | adapter, bitrate, DBC/PID evidence, safety review | NOT RUN |
| Controls/firmware | Exact ESP32-S3 board and protected input hardware | encoder/buttons, debounce, long press, watchdog, versioning, loss recovery | board revision, pin verification, HIL logs | NOT RUN |
| Thermal/storage/reliability | Target enclosure, storage and power system | 24-hour soak, thermal throttling, full storage, repeated hotplug | temperature, disk, restart, memory and power traces | NOT RUN |

## Safety constraints

- Never use guessed GPIO assignments, vehicle mappings or camera protocols.
- Never replay captured CAN traffic onto a live vehicle bus.
- Never treat a frozen frame as live video.
- Never test vehicle-installed power or controls before protected bench validation.
- Physical acceptance is separate from software test completion.
