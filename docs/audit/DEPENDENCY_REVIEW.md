# MISSASI dependency and integration review

## Reviewed dependency classes

| Component | Location | Current use | Decision | Open evidence / risk |
|---|---|---|---|---|
| Python `cryptography>=43` | `pyproject.toml` | authenticated keys, TLS/gateway support | retain; pin/verify in CI and deployment | Android-host ABI mismatch observed locally; validate on supported Linux |
| vendored TrailCurrent/Godwit | `missasi/godwit/` | OS, HMI, boards, dial, radio and image foundation | retain as vendored boundary | upstream changes must be adapted, not duplicated |
| Kotlin/Gradle/AndroidX Compose | `android/` | companion app and gateway core | retain | local JDK 17 unavailable; CI/device evidence required |
| OkHttp/coroutines/serialization | `android/core` | typed gateway transport and async state | retain | dependency audit and device interoperability pending |
| ZXing | `android/app` | QR pairing | retain if license audit remains clear | verify release artifact dependency report |
| OpenSSL/cryptography native ABI | host runtime | build/test platform interaction | fix environment/package matrix, not application contract | verify against Python 3.11/3.12 CI |
| Firmware C++/native compiler | `firmware/` | protocol and power-state tests | retain dependency-free native tests | ESP32 toolchain/device build not verified |
| PipeWire/ALSA/CamillaDSP | requested, not integrated | audio candidate stack | evaluate before integration; select one graph | no production adapter yet |
| GStreamer/FFmpeg/MPV/MPD/Mopidy | requested, not integrated | media/video candidate stack | evaluate by measured Pi resource use | avoid competing production frameworks |
| BlueZ/telephony stack | requested, not integrated | Bluetooth/HFP/PBAP candidate | evaluate protocol roles and licensing | no interoperability evidence |
| GPSD/MapLibre/Valhalla/GraphHopper/OSRM | requested, not integrated | navigation candidate stack | select one coherent offline stack | map licensing and Pi resources pending |
| OpenCV | requested, not integrated | surround-view candidate | evaluate only with four-camera geometry | physical calibration evidence required |
| RAUC/SWUpdate/Buildroot/Yocto/pi-gen | requested, not integrated | image/update candidates | select one pipeline after Godwit review | do not maintain competing production OS pipelines |

## License posture

The repository's existing license and attribution files remain authoritative. No new third-party source was copied during this milestone. The existing audit workflow must remain strict and must produce a current SBOM/license report before a release claim.

## Review rules

- Pin dependencies to verified versions for production artifacts.
- Do not integrate a framework solely to create a menu entry or placeholder.
- Preserve upstream copyright and license notices.
- Treat unsupported hardware as unavailable, not simulated.
- Re-run this review when a candidate framework is actually integrated.
