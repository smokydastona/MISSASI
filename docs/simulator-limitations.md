# Simulator limitations

The simulator is not a hardware acceptance system. All vehicle values, camera frames, gateway state, media, routes, pairing flows and diagnostics are synthetic. It does not perform real CAN, OBD-II, GPIO, camera, dashcam, Bluetooth, Wi-Fi, WireGuard, SSH, TLS or Android cryptographic operations.

Evidence classification remains `simulated` and generated capability metadata is copied from `validation/register.toml`; browser tests cannot promote implementation or hardware evidence. The bundled resource pack contains the currently available short sequences, not an approved complete mascot scene library. Native Qt/QML and Android Compose are referenced as parity sources, not executed by the browser.
