# MISSASI product root

This directory vendors the complete TrailCurrent Godwit source tree used as the
Linux and Automotive Grade Linux foundation for MISSASI. MISSASI runs inside
MISSASI as a headless Python backend service.

## Upstream snapshot

- Repository: `https://github.com/trailcurrentoss/TrailCurrentGodwit`
- Branch: `main`
- Commit: `c63285a4e21ef073a00bd27c37c37ab3ef57e051`
- Upstream license: MIT, with additional third-party licenses documented in
  `godwit/THIRD_PARTY_LICENSES.md`

The vendored tree is intentionally kept under `missasi/godwit/` so its HMI,
board layers, dial firmware, radio tools, CAD, and image features remain
traceable to upstream. MISSASI-owned service code must not be added inside that
tree.

## MISSASI boundary

MISSASI uses Godwit as its operating-system, deployment and hardware-integration
foundation. MISSASI itself is a headless systemd service integrated into the
MISSASI image. The Qt HMI, display, touch, dials, radio, voice and navigation
components remain optional clients or image features and are not required for
camera recording or local diagnostics.

## Updating the snapshot

Review the upstream commit and its license changes before updating this copy.
Record the new commit here, update the repository's dependency and attribution
records, then run the headless MISSASI test and image-layer checks.

## Product boundary

MISSASI is the custom TrailCurrent Raspberry Pi OS head unit. MISSASI runs inside
MISSASI as a headless service. MISSASI-owned code must stay outside
`missasi/godwit/`; changes to the vendored tree must retain upstream attribution
and license records.

The default MISSASI service is loopback-only and read-only for status. Godwit HMI,
display, touch, dials, radio, voice, navigation, gateway, pairing, remote
access, assistant, diagnostics, camera, and vehicle transports are optional
clients or features. None is enabled by the default status installation.

Android is an optional diagnostic/control companion for the authenticated
gateway.
