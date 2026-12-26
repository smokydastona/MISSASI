# MISSASI product boundary

MISSASI is the custom TrailCurrent Raspberry Pi OS head unit. The complete
vendored Godwit foundation is under `missasi/godwit/`. Its HMI, board layers,
dial firmware, radio tools, CAD, and image features remain traceable to
upstream Godwit.

MISSASI remains the Python backend, package, CLI, and systemd service name. MISSASI
runs inside MISSASI as a headless service. MISSASI-owned code must stay outside
`missasi/godwit/`; changes to the vendored tree must retain upstream attribution
and license records.

The default MISSASI service is loopback-only and read-only for status. Godwit HMI,
display, touch, dials, radio, voice, navigation, gateway, pairing, remote
access, assistant, diagnostics, camera, and vehicle transports are optional
clients or features. None is enabled by the default status installation.

Android is an optional diagnostic/control companion for the authenticated
gateway.

## Runtime capability boundary

MISSASI capabilities are registered independently from their eventual hardware
implementations. A capability may be declared as `blocked`, `not_verified`, or
`partial` without enabling a transport. The register in
`validation/register.toml` is the source of truth for implementation status,
hardware dependence, evidence level, tests, and remaining validation work.

The platform is divided into these ownership domains:

- Godwit owns the upstream HMI, board layers, dial firmware, radio tools, CAD,
  and image integration.
- MISSASI owns headless service contracts, deterministic state, camera gateway
  policy, vehicle observation, diagnostics, and the local API.
- Platform service adapters will own audio, radio, navigation, phone projection,
  parking cameras, and physical controls without placing vendor protocols in
  core policy.
- The optional AI computer may submit typed intents through an authenticated
  local gateway. It is never a prerequisite for radio, navigation, camera,
  audio, power, or vehicle status operation.

The reverse-camera and dashcam paths remain independent of MISSASI and AI failure.
No capability is promoted to hardware-verified from host tests, documentation,
or a visual resource pack.

## Default PNG resource pack

The shipped pack is:

```text
MISSASI/ui/resource-packs/missasi-default.zip
```

It contains 62 archive entries:

- 30 PNG visual elements under `elements/`.
- 30 PNG animation frames under `animations/<name>/frame-XX.png`.
- `manifest.toml`, which defines the schema, element names, safe paths,
  dimensions, and animation frame metadata.
- `README.md`, which describes replacement rules.

The generator is [`MISSASI/tools/resource_pack.py`](../MISSASI/tools/resource_pack.py).
It creates the pack deterministically from the repository's visual contract.

### Replacement contract

A replacement pack or asset must:

1. Keep each manifest path within the declared safe asset prefix.
2. Preserve manifest-defined element names, dimensions, and animation metadata.
3. Remain visual/UI-only; it must not encode camera protocol, hardware transport,
   GPIO/UART access, vehicle control, or recording control.

### Packaging and API delivery

`pyproject.toml` includes `resource-packs/*.zip` as `MISSASI.ui` package data. A
built wheel therefore carries `missasi-default.zip`. The loopback API serves
the packaged archive at:

```text
/static/missasi-default.zip
```

The route serves a static ZIP with `application/zip` content type. It does not
change the API's loopback-only, read-only status boundary and does not expose a
hardware control path.

## Verification

`tests/test_resource_pack.py` verifies the archive structure, manifest, PNG
signatures, dimensions, animation metadata, and safe paths. CI also builds the
wheel and verifies that both the resource pack and default theme are present in
its contents. These checks establish packaging and visual-contract integrity
only. They do not establish hardware compatibility or production readiness.

## Safety and evidence limits

Installation does not enable GPIO, UART, camera access, camera power control,
or vehicle transports. Gateway, pairing, remote access, backup, assistant,
diagnostics, and hardware integrations remain optional or off by default.

Camera recording must remain independent of MISSASI failure, reboot, disconnect,
or power loss. No A810 Lite transport, authentication, command, file-transfer,
stream, physical Raspberry Pi deployment, ESP32 board behavior, or camera/vehicle
transport is verified by this resource pack or by host-only tests. The overall
project remains **NOT PRODUCTION READY**.
