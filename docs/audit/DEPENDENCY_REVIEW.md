# MISSASI dependency and integration review

## Reviewed dependency classes

| Component | Location | Current use | Decision | Open evidence / risk |
|---|---|---|---|---|
| Python `cryptography>=43` | `pyproject.toml` | authenticated keys, TLS/gateway support | retain; pin/verify in CI and deployment | Android-host ABI mismatch observed locally; validate on supported Linux |
| vendored TrailCurrent/Godwit | `missasi/godwit/` | OS, HMI, boards, dial, radio and image foundation | retain as vendored boundary | upstream changes must be adapted, not duplicated |
| Kotlin/Gradle/AndroidX Compose | `android/` | companion app and gateway core | retain; `security-crypto` migrated from `1.1.0-alpha06` to stable `1.0.0` | local JDK 17 unavailable; CI/device evidence required |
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

## Supported Python crypto environment

The `cryptography` native extension must be built for the same OpenSSL generation it runs against. The local Android host ships OpenSSL 3.6.5 with a `cryptography` wheel compiled for OpenSSL 1.x, so `dlopen` fails on `EVP_PKEY_cmp` (removed in OpenSSL 3.0). This host cannot collect or run the eight cryptography-blocked test modules.

CI must provide:

| Component | Requirement |
|---|---|
| Runner | ubuntu-24.04 |
| Python | 3.11 and 3.12 (matrix) |
| `cryptography` | PyPI wheel built for OpenSSL 3.x, `>=43` |
| `cffi` | Installed alongside `cryptography` |
| OpenSSL | System OpenSSL 3.x (ubuntu-24.04 default) |

The CI `python` job reports `python`, `openssl`, `cryptography`, and `cffi` versions, then runs the eight blocked modules explicitly before the full suite. A module is verified only when it both collects and passes in this environment.

## SBOM

`python -m MISSASI.tools.sbom` produces a CycloneDX 1.5 SBOM (`validation/sbom.json`, or the CI `--output` directory) from the same installed-package metadata as the licence audit. It lists each Python dependency with a PyPI purl and licence expression, records a component for any dependency not installed in the build environment, and records the native OpenSSL and Rust components bundled inside the `cryptography` wheel as explicit components with a note that their exact version comes from the wheel build.

The SBOM describes the artifact; it does not clear any licence. The `needs_review` set and `validation/dependency-licences.json` remain the licence decision source, and release requires an SBOM with no production `unknown` verdict for a dependency that is actually installed.


- Re-run this review when a candidate framework is actually integrated.
