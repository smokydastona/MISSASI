# MISSASI integration

This directory vendors the complete TrailCurrent Godwit source tree used as the
Linux and Automotive Grade Linux foundation for MISSASI, running Kenpi as a
headless service.

## Upstream snapshot

- Repository: `https://github.com/trailcurrentoss/TrailCurrentGodwit`
- Branch: `main`
- Commit: `c63285a4e21ef073a00bd27c37c37ab3ef57e051`
- Upstream license: MIT, with additional third-party licenses documented in
  `godwit/THIRD_PARTY_LICENSES.md`

The vendored tree is intentionally kept under `missasi/godwit/` so its HMI,
board layers, dial firmware, radio tools, CAD and documentation remain
traceable to upstream. Kenpi-owned service code must not be added inside that
tree.

## Kenpi boundary

MISSASI uses Godwit as its operating-system, deployment and hardware-integration
foundation. Kenpi itself is a headless systemd service integrated into the
MISSASI image. The Qt HMI, display, touch, dials, radio, voice and navigation
components remain optional clients or image features and are not required for
camera recording or local diagnostics.

## Updating the snapshot

Review the upstream commit and its license changes before updating this copy.
Record the new commit here, update the repository's dependency and attribution
records, then run the headless Kenpi test and image-layer checks.
