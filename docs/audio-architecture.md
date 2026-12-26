# MISSASI audio architecture

`MISSASI.audio.AudioFocusService` is the deterministic policy layer for MISSASI audio. It owns source priority, focus leases, ducking state, and persisted-volume policy. It does not claim that an audio device exists and does not open ALSA or PipeWire transports.

## Priority

`alert` overrides `phone`, `phone` overrides `navigation`, and `navigation` overrides media and AI. Releasing a higher-priority lease restores the highest remaining source. A navigation, phone, or alert lease marks media as ducked.

## Adapter boundary

A future PipeWire/WirePlumber adapter must consume `AudioState`, report device and graph failures through `ServiceSnapshot`, and never bypass the focus service. Local media, USB, Bluetooth, navigation, phone, and AI clients must request a lease rather than changing the graph independently.

The current implementation is software-complete policy only. `audio_routing` remains partial at E0 until a concrete backend and physical output path are integrated and validated.
