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
    - Partial: a CycloneDX 1.5 SBOM generator (`MISSASI.tools.sbom`) and a CI step are added, and the crypto threat-model section is documented in `docs/security.md`. Still open: the fuzzing record has not been run (malformed DER/ECDSA, replay, manifest/archive traversal, WireGuard config inputs), native OpenSSL/Rust versions inside the `cryptography` wheel are not yet captured from a build, and the SBOM has not been validated in a real CI run.

## Exit rule

A blocker is removed only by a recorded implementation plus the exact test or physical evidence named in the feature matrix and hardware register. Documentation alone does not remove a blocker.
