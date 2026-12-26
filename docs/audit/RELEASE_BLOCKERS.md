# MISSASI release blockers

These blockers prevent a commercial production-ready designation. They are not hidden by passing host tests.

1. No physical Raspberry Pi image boot, display/touch, thermal, storage or 24-hour soak evidence.
2. No protected automotive power-system bench validation or auxiliary-controller HIL evidence.
3. No verified audio output/DSP, AM/FM tuner, Bluetooth telephony, GPS/navigation or phone-projection acceptance.
4. No actual parking-camera capture/reverse-trigger validation or four-camera surround-view calibration.
5. The mandatory 70mai A810 Lite gates are all unverified: setting readback, decoded video, and touchscreen interaction.
6. No authorized vehicle CAN/OBD bench evidence or vehicle-specific signal validation.
7. Full local pytest cannot collect gateway tests because the preinstalled `cryptography` extension cannot resolve `EVP_PKEY_cmp`; CI-equivalent supported environments must provide the authoritative result.
8. Local Android build cannot select the requested Java 17 toolchain on this Android host; CI and a compatible build environment must provide build evidence.
9. No selected signed image-update system with interrupted-update rollback and recovery evidence.
10. No final threat-model closure, authorized fuzzing report, reproducible release bundle verification, or complete SBOM/license audit for all production dependencies.

## Exit rule

A blocker is removed only by a recorded implementation plus the exact test or physical evidence named in the feature matrix and hardware register. Documentation alone does not remove a blocker.
