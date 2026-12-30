# MISSASI Interactive Simulator Implementation Plan

## Decision

Build a native TypeScript/Vite static simulator under `simulator/`. It will be a MISSASI-owned browser product and will not modify the vendored `missasi/godwit/` foundation. Production Python, Android, and gateway contracts remain authoritative sources; browser adapters consume generated manifests and never open production transports.

## Boundaries

- Presentation lives in `simulator/src/components` and mode modules.
- Application state, event sequencing, persistence, and deterministic clocks live in `simulator/src/core`.
- Canonical-source adapters and generated manifests live in `simulator/src/adapters` and `simulator/public/generated`.
- Virtual hardware is state-machine code in `simulator/src/hardware`.
- Scenarios are data plus a deterministic runner in `simulator/src/scenarios`.
- Evidence classification is generated from `validation/register.toml` and remains separate from demonstrated simulator state.
- Browser APIs are isolated behind `simulator/src/adapters/browser`.
- The static build is the only GitHub Pages output; no Python service, Android runtime, Qt runtime, gateway, credentials, or vehicle transport is required at runtime.

## File map

### New simulator application

- `simulator/package.json`, `simulator/package-lock.json`, `simulator/tsconfig.json`, `simulator/vite.config.ts`: pinned build, test, lint, and project-prefix configuration.
- `simulator/index.html`: accessible application shell and static metadata.
- `simulator/src/main.tsx`, `simulator/src/app/App.tsx`, `simulator/src/app/routes.tsx`: application entry, mode routing, split view, build information, global controls.
- `simulator/src/core/types.ts`: serializable session, lifecycle, vehicle, media, companion, diagnostics, evidence, and scenario types.
- `simulator/src/core/store.ts`: immutable event-reduced session store with subscriptions and reset.
- `simulator/src/core/reducer.ts`: validated transitions for all cross-mode events.
- `simulator/src/core/clock.ts`, `simulator/src/core/eventBus.ts`, `simulator/src/core/seededRandom.ts`: deterministic time, event delivery, and reproducible fixtures.
- `simulator/src/core/persistence.ts`: versioned local storage schema, migration, corruption recovery, import/export, reset.
- `simulator/src/core/evidence.ts`: generated evidence lookup that never promotes capability status.
- `simulator/src/adapters/manifest.ts`, `simulator/src/adapters/contracts.ts`: generated resource, theme, screen, capability, and provenance readers.
- `simulator/src/adapters/browser/`: fullscreen, viewport, screenshot, online/offline, reduced-motion, browser metrics, and service-worker boundaries.
- `simulator/src/hardware/`: deterministic virtual Pi, display, audio, tuner, Bluetooth, Wi-Fi, GNSS, CAN/OBD, ignition, MCU, watchdog, USB, controls, camera, dashcam, lighting, and climate adapters.
- `simulator/src/scenarios/catalog.ts`, `simulator/src/scenarios/runner.ts`, `simulator/src/scenarios/*.ts`: the 30 required seeded scenarios, prerequisites, transitions, expected outcomes, cleanup, and pass/fail comparison.
- `simulator/src/diagnostics/`: event log, correlation, filtering, exports, service health, incident timeline, and runtime-versus-simulated metric labeling.
- `simulator/src/shared/`: tokens, labels, formatting, icon lookup, safety policy, accessibility helpers, and provenance presentation.
- `simulator/src/components/`: SassyGlass primitives, dialogs, status badges, controls, timeline, inspector, evidence cards, and responsive layout.
- `simulator/src/modes/os/`: head-unit home, lifecycle, navigation, media/audio, radio, phone/Bluetooth, camera, vehicle/power, Godwit applications, settings, and control surface.
- `simulator/src/modes/companion/`: pairing lifecycle, six Android tabs, recovery, assistant, diagnostics, gateway status, and secure-boundary notices.
- `simulator/src/modes/design-studio/`: component inventory, state matrix, responsive viewport lab, contrast, overflow, RTL, and component inspector.
- `simulator/src/modes/animation-lab/`: animation catalogue, frame player, timeline, onion skin, diff inspection, provenance, and quality report.
- `simulator/src/modes/engineering-lab/`: virtual hardware inventory, controls, fault injection, diagnostics, state/event inspectors, fixtures, and browser metrics.
- `simulator/src/styles/`: CSS variables, SassyGlass layout, responsive rules, high-contrast and reduced-motion rules.
- `simulator/public/`: favicon, PWA shell, generated assets, and build manifest only.

### Synchronization and validation

- `simulator/scripts/generate-resources.mjs`: deterministic generation from theme TOML, resource-pack ZIP, QML `DemoData.js`, Android screen inventory, HMI contracts, and `validation/register.toml`.
- `simulator/scripts/validate-resources.mjs`: hashes, schema validation, safe paths, decoded animation integrity, theme ranges, and provenance checks.
- `simulator/scripts/build-manifest.mjs`: commit, branch, timestamp, schema versions, source links, resource hashes, and evidence-register hash.
- `simulator/scripts/check-drift.mjs`: fails when canonical themes, assets, contracts, or inventories changed without regenerated manifests.
- `simulator/tests/unit/`: reducer, hardware, scenarios, theme validation, persistence, capability, animation, and fault tests.
- `simulator/tests/integration/`: OS/companion synchronization, theme propagation, reverse camera, gateway loss, ignition, interruptions, diagnostics, recovery, and resource compatibility.
- `simulator/tests/browser/`: Playwright workflows for desktop, mobile, touch, keyboard, refresh, direct links, offline, persistence, and failure fixtures.
- `simulator/tests/visual/`: deterministic screenshot matrix and intentional baseline policy.
- `simulator/tests/fixtures/`: original synthetic data only, never production credentials or personal data.

### CI and documentation

- `.github/workflows/pages-simulator.yml`: checks, build, artifact inspection, Pages artifact upload/deploy, and post-deploy smoke gate for authorized `main` runs; pull requests run checks without deployment.
- `docs/simulator.md`, `docs/simulator-architecture.md`, `docs/simulator-scenarios.md`, `docs/simulator-testing.md`, `docs/simulator-deployment.md`, `docs/simulator-limitations.md`: operational, architectural, testing, deployment, and truthfulness documentation.
- `simulator/README.md`: local development, adding modes/components/scenarios/adapters/themes/animations, and resource regeneration.
- `README.md`: prominent simulator link and truthful hosted-status wording.
- `docs/sassyglass-ui-inventory.json`, `docs/sassyglass-implementation-tracker.md`: regenerated inventory and phase evidence.

## Ordered implementation tasks

### Task 1: Phase 0 audit and tracker

1. Record `main`, `HEAD`, `origin/main`, and clean status.
2. Inventory dashboard, themes, resource pack, QML apps, Android tabs, platform contracts, capability register, existing tests, and workflows.
3. Record differences from reference `755981934412dc7681166fe621eb865a5640c3b0`.
4. Update the simulator implementation tracker with current SHA, verified existing surfaces, blockers, and phase acceptance criteria.
5. Run repository-safe read-only checks before adding files.

### Task 2: Phase 1 architecture and contracts

1. Add the Vite/TypeScript project with a locked dependency graph.
2. Define serializable session contracts and reducer/event semantics.
3. Implement the deterministic clock and seeded random source.
4. Implement the initial shell, routing, mode registry, global reset/pause/speed/screenshot controls, and visible simulated-state labeling.
5. Add unit tests for invalid transitions, serialization, and deterministic event ordering.

### Task 3: Phases 2-3 canonical resources and shared SassyGlass

1. Parse built-in theme TOML and validate the same identifiers, colors, safe fonts, ranges, and effects as `MISSASI/ui/theme.py`.
2. Extract resource-pack manifests and browser-readable PNG assets with source paths, hashes, schema versions, and provenance.
3. Generate screen/app inventories from `DemoData.js`, QML paths, Android source inventory, and HMI contracts without claiming native runtime execution.
4. Generate evidence manifest from `validation/register.toml` and preserve implementation/hardware/evidence levels.
5. Implement token-driven primitives with complete interaction and state variants, semantic HTML, focus, reduced motion, and high contrast.
6. Add drift and resource validation tests.

### Task 4: Phases 4-7 OS, controls, Remote, shared session

1. Implement lifecycle state machine and boot/recovery/safe-mode/error paths.
2. Implement OS home, status, app launcher, navigation fixture, media/audio, radio, phone/Bluetooth, camera views, vehicle/power, and applicable Godwit app previews.
3. Implement keyboard, mouse, touch, dual encoders, buttons, steering controls, long press, and intent normalization.
4. Implement companion onboarding, pairing outcomes, connection states, six tabs, recovery and diagnostics workflows as simulated previews.
5. Wire all modes to the same reducer/session; add synchronized event propagation and explicit simulated/native/hardware evidence notices.
6. Add OS, companion, and integration tests for cross-mode transitions.

### Task 5: Phases 8-11 Design Studio and animation laboratory

1. Build component inventory and state matrix using the shared primitives.
2. Implement viewport/device presets, orientation, text scale, safe area, RTL, touch target, contrast, overflow, and component inspection.
3. Implement validated theme editing, preset compare, undo/redo, reset, local save, compatible TOML import/export, duplicate themes, and side-by-side previews.
4. Implement animation catalogue, frame player, timing controls, onion skin, subject-region and decoded-frame diff, provenance, and reduced-motion preview.
5. Add quality gates for dimensions, duplicates, near-duplicates, meaningful subject motion, timing, loop continuity, flashing, jumps, decode failures, and missing approved artwork status.
6. Add unit/integration tests for themes and animation behavior.

### Task 6: Phases 12-15 Engineering Lab and scenarios

1. Implement virtual hardware state machines and resource/value controls.
2. Implement deterministic fault injection and explicit recovery or documented limitation for every listed fault.
3. Implement diagnostics event schema, correlation, sequence/session IDs, filters, timelines, exports, incident reports, and metric truthfulness.
4. Implement all 30 required scenarios with prerequisites, events, expected state/UI/diagnostic outcomes, cleanup, seeded reproducibility, pause/resume/step/reset, and pass/fail comparison.
5. Add unit and integration coverage for each adapter, fault, recovery, and scenario.

### Task 7: Phases 16-18 safety, persistence, offline, browser tests

1. Implement simulator driving restrictions and proposal labeling, accessible dialogs, labels, focus, contrast, scalable text, and reduced-motion alternatives.
2. Add versioned local storage, migrations, corruption recovery, import/export, and clear-all with no sensitive data persistence.
3. Add service worker with safe versioned cache and update/reload controls.
4. Add Playwright Chromium/Firefox/WebKit tests where available for primary workflows, mobile/touch, keyboard, refresh, direct links, offline, persistence, and failures.
5. Add deterministic screenshot baselines for representative OS, companion, Design Studio, Animation Lab, Engineering Lab, themes, warnings, mobile/tablet, reduced motion, and landscape layouts. Never auto-update baselines.

### Task 8: Phases 19-20 Pages and documentation

1. Add the Pages workflow with minimum permissions, concurrency, `main` deployment guard, PR check path, resource generation/validation, tests, build, artifact inspection, upload, deploy, and smoke verification.
2. Configure `/MISSASI/` base path and direct-navigation fallback.
3. Add documentation and README simulator link, including native-versus-browser parity and evidence limitations.
4. Update inventory and tracker with actual implementation and blockers.

### Task 9: Phase 21 final verification

1. Run simulator lint, type check, resource/theme/animation validation, unit, integration, browser, visual, and production build checks.
2. Run existing applicable Python, packaging, firmware, Android, and documentation checks without weakening them.
3. Inspect rendered browser behavior and failure artifacts.
4. Review the complete diff for unrelated changes, placeholders, TODO/FIXME substitutions, unsafe APIs, credential leakage, and evidence inflation.
5. Commit verified milestones on `main`, push without force, verify remote SHA and workflow results, and report unresolved external blockers precisely.

## Acceptance gates

- The five modes are reachable, interactive, responsive, and visibly identified as simulation.
- OS and companion share one session and cross-mode changes are observable.
- All browser state is derived from contracts and adapters; no production transport is opened.
- Canonical themes/resources/contracts generate manifests with hashes and provenance.
- Evidence levels remain exactly those in `validation/register.toml`.
- Every required fault and scenario is reproducible and tested.
- No placeholder, stub, dummy return, hidden unsupported feature, or fabricated hardware reading remains.
- Static build works under `/MISSASI/` and Pages deploys only from authorized `main` runs.
- Existing repository checks remain intact and any unavailable checks are reported as blocked, not passed.
