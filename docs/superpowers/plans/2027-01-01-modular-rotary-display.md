# Modular ESP32 Rotary Display UI and Simulator

## Goal

Make one rotary display the standard MISSASI control surface and make a second display an optional, independently configurable enhancement. The QML HMI, GitHub Pages simulator, dial firmware, and test suites must share the same logical device model and must degrade safely when a display is absent or disconnected.

## Constraints and decisions

- Work on `main` only. Do not create a branch.
- Preserve the existing production `Hmi.owner()` and `Hmi.act()` behavior wherever possible. The new layer chooses logical assignments and forwards actions into those existing handlers instead of duplicating application behavior.
- A single rotary configuration is the default. No essential workflow may require the second display.
- A physical device is never treated as hardware-verified by the simulator. Device status remains explicitly synthetic unless a real HMI probe reports otherwise.
- The protocol remains head-unit-owned: firmware reports raw input and capabilities, while the head unit owns context, menus, safety gating, hold timing, and assignment.
- Existing CrowPanel 240x240 and Waveshare 360x360 firmware projects remain supported. Board capability differences are represented as capabilities, not separate application architectures.
- Decorative boot and mascot animation never blocks readiness.
- Every phase ends with focused tests, rendered/manual inspection, implementation-tracker update, a commit, and a push to `origin/main` when permissions allow.

## Target architecture

### Shared logical model

Introduce a rotary contract with these concepts:

- `RotaryConfiguration`: `single` or `dual`, selected board profile per slot, physical placement, enabled slots, and assignment map.
- `RotaryDevice`: stable device id, logical slot, board profile, native resolution, input capabilities, LED/haptic capabilities, connection state, heartbeat, latency, firmware identity, and synthetic evidence classification.
- `RotaryContext`: the active context, menu id, selection index, value, unit, label, short status, pager state, gauge type, gauge position, costume id, and safety/availability state.
- `RotaryAction`: rotate, press, hold, turn-while-pressed, back, select, cancel, and value adjustment. Actions are dispatched through the shared application state.
- `RotaryFace`: a renderer-neutral 240x240 design descriptor with scalable rendering for 360x360 and custom previews.
- `RotaryAssignment`: a logical role such as media, radio, navigation, climate, phone, cameras, vehicle, launcher, or automatic priority. Assignments are independent of physical left/right naming.

Use immutable state transitions in the simulator. Mirror the wire-level pieces in `dial_protocol.h`, `hmi/src/dialprotocol.h`, and `docs/protocol.md`; do not create a second incompatible menu system.

## Phases

### Phase 0 — Contract, inventory, and tracker

**Files**

- `simulator/src/core/types.ts`
- `simulator/src/core/reducer.ts`
- `simulator/src/core/store.ts`
- `simulator/src/core/rotary.ts` (new)
- `missasi/godwit/dial-common/components/dial_usb/include/dial_protocol.h`
- `missasi/godwit/hmi/src/dialprotocol.h`
- `missasi/godwit/dial-common/docs/protocol.md`
- `docs/implementation-ledger.toml` or the existing rotary-related tracker location
- `docs/superpowers/plans/2027-01-01-modular-rotary-display.md`

**Work**

1. Audit every `owner`, `act`, `encs`, `faces`, and `ring` path in `Hmi.qml`, plus `dials.cpp` connection and feature handling.
2. Create a complete rotary inventory from production source, grouping media, radio, navigation, climate, phone, cameras, vehicle/additional applications, and system contexts.
3. Add protocol v2 metadata for stable device identity, board profile, native resolution, capabilities, heartbeat/latency, and connection status while keeping a v1-compatible parser path where practical.
4. Define the simulator's typed rotary state and events. Add device assignment and configuration events without changing existing application event semantics.
5. Record unsupported or synthetic-only behavior explicitly instead of presenting it as verified hardware behavior.

**Verification**

- Typecheck and unit tests for the new types and reducer invariants.
- Protocol compile checks for both C and C++ headers.
- Inventory test that every declared rotary context has a face descriptor and an action route.

**Commit**: `feat(rotary): define unified device and face contracts`

### Phase 1 — Single-rotary state machine and simulator faces

**Files**

- `simulator/src/core/rotary.ts`
- `simulator/src/core/reducer.ts`
- `simulator/src/core/types.ts`
- `simulator/src/components/rotary/RotaryDisplay.tsx` (new)
- `simulator/src/components/rotary/RotaryHousing.tsx` (new)
- `simulator/src/components/rotary/RotaryFace.tsx` (new)
- `simulator/src/components/rotary/rotaryFaces.ts` (new)
- `simulator/src/styles/app.css`
- `simulator/src/app/App.tsx`

**Work**

1. Make `single` the initial configuration.
2. Route one rotary through automatic priority selection using the production context inventory: safety prompts and incoming calls first, then active task context, then launcher/media fallback.
3. Support rotate, press, long press, turn while pressed, back, selection, adjustment, and cancellation through one event path.
4. Render true circular faces with radial gauges, segmented arcs, compact values, short labels, page indicators, theme tokens, and mascot placement that cannot obscure primary values.
5. Reuse existing `SassyAvatar` assets and costume ids. Mark unavailable assets as explicit fallback states.
6. Make all existing simulator OS state changes visible on the rotary immediately.

**Verification**

- Unit tests for priority order, action dispatch, hold timing, safety restrictions, and single-rotary essential workflows.
- Browser test for pointer rotation, press, hold, keyboard control, context switching, and shared state updates.
- Run the simulator locally and inspect the circular face at 240x240 and at the responsive browser size.

**Commit**: `feat(simulator): add single rotary circular control surface`

### Phase 2 — Optional dual rotary, assignments, and fallback

**Files**

- `simulator/src/core/rotary.ts`
- `simulator/src/core/reducer.ts`
- `simulator/src/components/rotary/RotaryConfigurationPanel.tsx` (new)
- `simulator/src/components/rotary/RotaryDisplay.tsx`
- `simulator/src/app/App.tsx`
- `simulator/src/app/ProductionShell.tsx`
- `simulator/src/styles/app.css`
- relevant simulator unit/browser tests

**Work**

1. Add selectable single and dual configurations.
2. Add independent board selection for CrowPanel, Waveshare, and a generic ESP32 profile, including mixed-board configurations.
3. Add configurable physical placement and logical assignments.
4. Render both displays independently while sharing one application state.
5. Reject or queue conflicting actions deterministically and show the active owner/context.
6. On disconnect, redistribute assigned functions to the remaining display without making essential functions unreachable. On reconnect, restore the configured assignment without losing current application state.

**Verification**

- Tests for single, dual, mixed-board, assignment changes, conflicts, disconnect, reconnect, and redistribution.
- Browser tests for immediate touchscreen-to-rotary and rotary-to-touchscreen synchronization.
- Visual inspection of both native board sizes and the disconnected/reconnected states.

**Commit**: `feat(simulator): support optional dual rotary configurations`

### Phase 3 — Complete face inventory and rotary Design Studio

**Files**

- `simulator/src/components/rotary/rotaryFaces.ts`
- `simulator/src/components/rotary/RotaryFace.tsx`
- `simulator/src/components/rotary/RotaryDesignStudio.tsx` (new)
- `simulator/src/app/App.tsx`
- `simulator/src/styles/app.css`
- `simulator/tests/unit/rotary-faces.test.ts` (new)
- `simulator/tests/browser/simulator.spec.ts`

**Work**

1. Implement dedicated circular faces for every applicable inventory item: media, radio, navigation, climate, phone, cameras, vehicle/additional applications, and system states.
2. Add the Design Studio workspace with gallery, direct face selection, native 240x240 and 360x360 previews, custom-resolution preview, theme editing, costume selection, typography inspection, circular clipping checks, gauge controls, LED preview, and screenshot comparison.
3. Propagate all seven SassyGlass themes through the rotary renderer.
4. Add explicit empty, unavailable, warning, recovery, standby, and shutdown faces.
5. Keep all synthetic labels and hardware boundaries visible in the laboratory UI.

**Verification**

- Inventory coverage test for every face, action, costume, theme, and fallback state.
- Browser tests that open every face directly from the gallery.
- Screenshot capture and visual review at 240x240 and 360x360. Record known visual blockers instead of claiming pixel parity without evidence.

**Commit**: `feat(simulator): add complete rotary face inventory and design studio`

### Phase 4 — QML HMI integration and coordinated boot

**Files**

- `missasi/godwit/hmi/qml/Hmi.qml`
- `missasi/godwit/hmi/qml/knob/KnobFace.qml`
- `missasi/godwit/hmi/qml/knob/KnobSim.qml`
- `missasi/godwit/hmi/qml/chrome/KnobPanel.qml`
- `missasi/godwit/hmi/qml/Simulator.qml`
- `missasi/godwit/hmi/qml/HeadUnit.qml`
- relevant boot/startup QML and HMI tests

**Work**

1. Replace fixed two-slot assumptions with a device registry and logical assignment layer while preserving `Hmi.owner()` and existing action handlers.
2. Make `encs`, `faces`, `ring`, and input connections derive from connected logical devices. Keep a single connected display fully functional.
3. Add automatic fallback and reconnection handling.
4. Add explicit configuration and placement state for simulator and production HMI.
5. Integrate one- and two-display boot choreography with independent initialization and readiness gating. Decorative animation must not delay readiness.
6. Ensure the QML face remains circular and context-sensitive rather than embedding rectangular touchscreen content.

**Verification**

- QML/static checks and existing HMI test suite.
- Desktop simulator inspection for one and two devices, including device loss and reconnect.
- Protocol integration tests against synthetic device reports.

**Commit**: `feat(hmi): make rotary assignments dynamic and single-device safe`

### Phase 5 — Firmware profiles, capabilities, and protocol interoperability

**Files**

- `missasi/godwit/dial-common/components/dial_usb/include/dial_protocol.h`
- `missasi/godwit/dial-common/components/dial_usb/src/dial_usb.c`
- `missasi/godwit/dial-common/components/godwit_dial/src/face.c`
- `missasi/godwit/dial-common/components/godwit_dial/src/face.h`
- board-specific `dial_board.h` and board initialization files
- `missasi/godwit/hmi/src/dials.cpp`
- `missasi/godwit/hmi/src/dialprotocol.h`
- `missasi/godwit/dial-common/docs/protocol.md`
- firmware tests and protocol fixtures

**Work**

1. Report board profile, native resolution, input capability, LED capability, haptic capability, firmware identity, heartbeat, and protocol version.
2. Preserve CrowPanel LED behavior and Waveshare haptic behavior without pretending unsupported hardware has the other capability.
3. Keep face rendering scalable from the 240x240 design to 360x360 and generic resolutions.
4. Add disconnect/reconnect heartbeat handling in the HMI driver.
5. Validate mixed-board interoperability and v1 behavior where possible.
6. Add resource-size and frame-budget checks for firmware-safe rendering.

**Verification**

- Firmware native tests and protocol parser tests.
- C/C++ compile checks for both board families.
- Interoperability fixtures for v1/v2 reports, mixed boards, missing capabilities, heartbeat timeout, and reconnect.
- No physical hardware verification claim unless a real board test is performed and recorded.

**Commit**: `feat(dial): add board capabilities and resilient protocol status`

### Phase 6 — Animation Laboratory, Engineering Lab, and resource pipeline

**Files**

- `simulator/src/app/App.tsx`
- new rotary laboratory components under `simulator/src/components/rotary/`
- `simulator/src/modes/animation/`
- `simulator/scripts/generate_resources.py`
- resource manifest/schema/tests
- `docs/implementation-ledger.toml`
- firmware asset packaging files as required

**Work**

1. Add rotary-specific animation entries to the Animation Laboratory: timed playback, frame stepping, loops, costumes, masks, native resolution, frame differences, boot synchronization, LED animation, theme comparison, and reduced motion.
2. Extend Engineering Lab with connected inventory, board identity, assignment, active face, input events, display state, LED/haptic state, protocol, firmware identity, heartbeat, latency, disconnect, reconnect, and failure injection.
3. Add automatic redistribution tests and a visible synthetic boundary.
4. Generate board-appropriate derivatives from canonical assets, tracking flash/RAM/image/frame budgets and icon caches.
5. Keep shared visual tokens and behavior aligned between browser, QML, and firmware.

**Verification**

- Resource generation, manifest validation, animation uniqueness, and reduced-motion tests.
- Browser tests for labs and failure injection.
- Review generated artifact sizes and document any assets that remain placeholders or synthetic.

**Commit**: `feat(rotary): add animation and engineering laboratories`

### Phase 7 — Release, Pages deployment, and evidence review

**Files**

- `.github/workflows/pages-simulator.yml` and related workflow files only if required
- `docs/implementation-ledger.toml`
- test reports or audit files generated by existing workflows

**Work**

1. Run the full simulator test, browser test, typecheck, lint, build, resource generation, firmware native tests, and relevant HMI checks.
2. Run the existing deployment workflow through the repository's normal GitHub Actions path.
3. Verify `https://smokydastona.github.io/MISSASI/` with the browser after deployment: single rotary, dual rotary, face gallery, shared context changes, disconnect fallback, themes, and synthetic hardware boundary.
4. Update the tracker with verified items, incomplete physical validation, and remaining blockers.
5. Do not claim completion for physical hardware, production mascot assets, or visual parity unless the corresponding evidence exists.

**Commit**: `chore(rotary): record verification and deployment evidence`

## Review gates

- Do not start implementation until this plan is approved.
- Do not move to the next phase until the current phase's focused checks and rendered inspection have fresh evidence.
- Do not commit or push a phase with known failing tests unless the failure and reason are recorded and the user explicitly accepts it.
- Keep all work on `main`; do not create branches or worktrees.
