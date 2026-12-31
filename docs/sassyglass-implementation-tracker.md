# SassyGlass implementation tracker

## Execution record

- Starting SHA: `e63e531105566a8d9041dff3de849f31f7118bee`
- Starting branch: `main`
- Remote baseline: `origin/main` matched the starting SHA after `git pull --ff-only origin main`
- Branch inventory at start: `main`, `origin/main`, `origin/HEAD -> origin/main`
- Execution branch: `main` only; no task branch or worktree is permitted
- Product classification: **NOT PRODUCTION READY**
- Capability evidence source: `validation/register.toml`
- Vendored boundary: `missasi/godwit/`; MISSASI-owned integrations stay outside it

Status vocabulary: `existing-compliant`, `redesign`, `defective`, `missing`, `obsolete`, `duplicate`, `hardware-dependent`, `externally-blocked`.

## Phase 0 audit result

The refreshed machine-readable inventory is `docs/sassyglass-ui-inventory.json` (schema version 2). It records browser, Android, pure-JVM gateway, theme, resource, HMI, Godwit, packaging, CI and documentation surfaces; current implementation; dependencies; missing states; accessibility and safety requirements; animation quality; blockers; and acceptance criteria.

The shipped archive `MISSASI/ui/resource-packs/missasi-default.zip` was inspected directly:

- 64 entries: 30 elements, 30 animation frames, `manifest.toml`, and `README.md`.
- Four animation sequences: `loading-spinner` (12), `stale-pulse` (6), `status-pulse` (6), and `tab-glow` (6).
- All four sequences now have unique decoded frames after the subject-motion fix, and animation manifests include dimensions and a subject-region policy.
- These sequences remain foundation art, not an approved production scene library; visual review and the requested 140-scene inventory are still blocked.
- No approved editable mascot source, rig, reference sheet, vector logo family, or human visual review record exists.
- Resource-pack generation is deterministic and the browser consumes bounded packaged frames, but the assets remain foundation art and not approved production art.

## Simulator execution tracker

Plan: `docs/superpowers/plans/2026-12-29-missasi-interactive-simulator.md`

| Simulator phase | Scope | State | Acceptance gate |
|---|---|---|---|
| 0 | Latest main audit and source inventory | completed | HEAD and origin/main both `7559819`; canonical dashboard, themes, resource ZIP, QML, Android, contracts, register, and CI inspected |
| 1 | Simulator architecture and contracts | completed | Vite/TypeScript build, shared serializable session contracts, reducer with deterministic seed/tick, route shell, and failing-then-passing contract tests |
| 2 | Canonical theme/resource synchronization | completed | generated `themes.json`, `resource-manifest.json`, `evidence.json`, `screen-inventory.json`, and `build-manifest.json` from canonical sources; manifest tests pass |
| 3 | Shared SassyGlass primitives | completed | token bridge, canonical theme picker, safety-relevant state labels, reusable surfaces, badges, action buttons, and responsive shared CSS are implemented and verified |
| 4 | MISSASI OS simulator | in progress | lifecycle, home, camera and vehicle preview foundation is live; remaining application surfaces are in progress |
| 5 | Rotary and automotive controls | completed | virtual volume/menu encoder rotation and press events, home mapping, keyboard bindings, touch/mouse button inputs, and clamped volume state are implemented and tested |
| 6 | MISSASI Remote simulator | in progress | six tabs and synthetic pairing approval/rejection are implemented; full recovery and diagnostics surfaces remain in progress |
| 7 | Shared OS/companion session | completed | one external-store session drives OS, Remote, lifecycle, gateway, pairing, media, phone, navigation, camera, and event-log views |
| 8 | Design Studio and component playground | completed | interactive state matrix, component controls, viewport presets, and evidence boundary are live |
| 9 | Theme editor | in progress | canonical theme selection and safe TOML export/validation functions exist; full editor import/export, undo/redo, and contrast UI remain in progress |
| 10 | Miss Sassy Animation Laboratory | completed | all four current foundation sequences load from generated assets with frame scrubbing, looping, restart, provenance disclaimer, and reduced-motion-compatible controls |
| 11 | Animation quality gates | in progress | decoded resource manifest and deterministic frame validation are present; near-duplicate, timing, flashing, and visual-review reports remain in progress |
| 12 | Virtual hardware adapters | completed | deterministic component inventory, connection/fault/evidence state, and shared reducer integration are implemented |
| 13 | Engineering Laboratory | completed | virtual inventory, scenario stepper, structured event diagnostics, and synthetic-metric boundary are live |
| 14 | Fault injection and recovery | completed | deterministic inject/recover events cover component faults with explicit diagnostic records and camera propagation |
| 15 | Deterministic scenarios | completed | all 30 required scenario definitions and stepwise seeded runner are implemented and tested |
| 16 | Accessibility and automotive policies | pending | semantic controls, focus, contrast, reduced motion, driving restrictions |
| 17 | Persistence and offline support | pending | versioned storage, migration, corruption recovery, service worker and reload control |
| 18 | Browser and visual testing | pending | Playwright workflows and intentional deterministic screenshot baselines |
| 19 | GitHub Pages build | pending | validated artifact deployment from authorized main runs under `/MISSASI/` |
| 20 | Documentation and repository integration | pending | simulator docs, README link, inventory and tracker reconciliation |
| 21 | Final verification | pending | simulator and existing checks run; diff reviewed; remote SHA and CI results verified |

## Phase matrix

| Phase | Scope | Current state | Evidence / next gate |
|---|---|---|---|
| 0 | Repository audit | completed for current checkout | inventory v2, tracker, ZIP inspection; commit and push required |
| 1 | Brand foundation | partial | add documented token/logo seams; approved art remains external blocker |
| 2 | Character production | externally-blocked | editable multi-view/rig source and human visual review are unavailable |
| 3 | Shared design infrastructure | partial | extend validated browser tokens and add cross-platform token contract without weakening fallbacks |
| 4 | Components and icons | partial | browser primitives exist; Android/HMI component adapters remain incomplete |
| 5 | Theme completion | partial | seven browser TOML presets exist; cross-platform adapters, previews and customization remain |
| 6 | Animation production infrastructure | partial | deterministic PNG/ZIP and duplicate checks exist; scene schema and inspection reports missing |
| 7 | Mascot scene library | externally-blocked | four foundation sequences exist; requested production library is not present or visually approved |
| 8 | Animation runtime | partial | bounded browser state selection exists; shared state machine and Android/HMI runtime missing |
| 9 | Atmospheric effects | partial | browser waves/glass/ambient effects exist; safety profiles and genuine data binding incomplete |
| 10 | Browser dashboard | partial | all seven sections render truthful data; visual/component overhaul remains |
| 11 | Automotive HMI | contract-only | typed `HmiCommand`/`HmiState` boundary exists; physical integration remains blocked |
| 12 | Android overhaul | partial | native Compose pairing and six-tab companion now use a reusable SassyGlass `GlassSurface`; shared generated tokens, responsive layouts and runtime validation remain |
| 13 | Customization/synchronization | missing | no functional theme studio or authorized cross-platform sync |
| 14 | Diagnostics | partial | health/events/export exist; theme and animation inspectors missing |
| 15 | Accessibility/safety | partial | semantic browser shell and reduced motion exist; responsive/driving profiles and Android UI tests missing |
| 16 | Performance | unmeasured | no current physical-device or rendered frame-budget report |
| 17 | Testing | partial | Python/resource/gateway tests exist; visual, animation, Compose and screenshot coverage missing |
| 18 | Packaging | partial | wheel/resource and Android workflows exist; pi-gen dependency metadata now matches `pyproject.toml`, and release bundles now carry a named Godwit component; Yocto/image validation remains |
| 19 | Documentation | partial | design/integration docs exist; several audit and Android claims need current-state reconciliation |
| 20 | Final release audit | pending | requires final pushed SHA, applicable CI results, and explicit external blockers |

## Safe implementation order after audit

1. Add a versioned shared SassyGlass token contract and browser-generated semantic variables, preserving legacy names and safe fallback.
2. Add manifest-level animation scene metadata and decoded-pixel quality reports; reject identical animation sequences without changing capability behavior.
3. Improve the browser dashboard shell and state components using only current API data.
4. Add a native Android SassyGlass component layer around existing truthful screens; do not modify `android/core` protocol boundaries.
5. Reconcile packaging and documentation defects identified by the architecture audit.
6. Run focused validation, then broader available checks; commit and push each validated milestone on `main`.

## Non-negotiable safety and truthfulness constraints

- The dashboard stays loopback-only and read-only by default.
- Android stays an authenticated companion, not a second head unit.
- No arbitrary shell, unrestricted management, invented camera protocol, fabricated telemetry, fake preview, or fake desktop stream.
- Visual work cannot promote camera, vehicle, display, Pi, or other hardware evidence.
- Unknown driving state uses a conservative policy; decorative animation must not delay critical information.
- No generated placeholder art may be called approved production art.

## Known blockers and limitations

- No physical MISSASI head unit, camera, vehicle, or reverse-camera bench is available; host tests cannot promote hardware evidence.
- Android runtime validation depends on CI SDK/dependency resolution or an available device/emulator.
- No approved mascot source/rig/art package exists; production-quality multi-view artwork requires editable source assets and human visual review.
- The pi-gen chroot dependency assertion and the Yocto/release bundle ownership paths require reconciliation before image packaging can be claimed complete.
- Remote CI status for the current SHA is not asserted until the push and workflow results are observed.

## Phase 2/5 corrective milestone — consumer shell and mascot

- Replaced the default dashboard/sidebar shell with `ProductionShell`; the consumer OS opens by default and developer workspaces remain opt-in.
- Removed persisted developer workspace selection from startup so GitHub Pages always opens the OS experience.
- Reworked the home surface around route, media and vehicle actions without exposing raw event logs or engineering controls.
- Replaced the text-labeled placeholder avatar with an original editable SVG piglet silhouette with ears, snout, eyes, bow and mood motion. This is simulator artwork, not owner-approved production art.
- Focused checks: typecheck, lint, 25 unit tests and production build passed.
- Baseline screenshot capture remains blocked because AndroidHarness could not foreground the browser preview.

## Phase 6–12 corrective milestone — interactive OS surfaces

- Navigation now renders a synthetic map scene with route progress, destination selection, rerouting controls and GPS loss/recovery states.
- Radio now has an FM/AM tuner presentation, manual tuning, presets, signal state and play/pause behavior.
- Phone now has a paired-contact presentation with incoming, accept, decline and end-call flows that remain synthetic.
- Vehicle now has gauge surfaces, gear selection, ignition controls and a clear reverse-camera safety note.
- Focused checks: typecheck, lint and 25 unit tests passed. Browser interaction verified navigation start and route state in the local simulator.

## Phase 15–19 corrective milestone — laboratories and scenario outcomes

- Design Studio now measures actual preview overflow, applies selected viewport dimensions to a real preview container and exposes component states.
- Animation Laboratory discovers animation entries from `generated/resource-manifest.json`, provides play/pause, frame scrubbing, speed and loop controls, and labels foundation art honestly.
- Engineering Laboratory renders the full current virtual inventory, supports selecting any known component for deterministic fault injection/recovery, and reports the last scenario transition outcome.
- Scenario runner now returns `applied`, `rejected` or `completed`; rejected transitions keep the step index unchanged. Gateway session expiry uses a dedicated `gateway.expire` event instead of masquerading as disconnect.
- Focused checks: typecheck, lint, 26 unit tests and production build passed.

## Phase 21–24 corrective milestone — browser contract and release validation

- Browser tests now resolve the real `/MISSASI/` project-site base path and cover the consumer OS boundary, workspace switching, navigation, radio, phone, vehicle controls and theme persistence.
- Pages validation now runs ESLint before typecheck, unit, browser and production-build gates.
- Documentation now describes the consumer-first shell, synthetic application behavior, scenario outcomes, media hosting limits and Playwright Android limitation.
- Browser integration execution is blocked locally by Playwright's unsupported `android` Node platform. CI remains the authoritative desktop browser runner. No screenshot baseline was fabricated while the browser preview was not visible.

## Provenance hardening

- `generate_resources.py` now emits deterministic commit timestamp, resource-pack hash, theme-schema version and validation-register hash in `build-manifest.json`.
- Resource manifest tests now verify the provenance fields are present and shaped as SHA-256 values.
- Focused checks: typecheck, lint, 27 unit tests and production build passed.

## CI browser failure correction

- GitHub Pages validation for `b88cd1a` ran lint, typecheck and unit tests successfully but browser tests failed in the new OS application flow and mobile toolbar overlay.
- Corrected `media.play` to honor the requested source and made the browser flow close/reopen the developer overlay around companion interaction.
- Local focused checks after the correction: typecheck, lint, 27 unit tests and diff check passed. Desktop Playwright rerun remains CI-only on this device.

## CI browser failure correction 2

- GitHub Pages run for `c8bc989` passed 6 of 8 browser tests; the remaining two failed because the single-letter gear locator matched `radio`, `cameras`, the developer toggle and the gear button.
- Corrected the test to use an exact `R` role name. No product behavior changed.

## CI browser failure correction 3

- GitHub Pages run for `2a26564` confirmed the reverse gear test was reaching the vehicle surface while the session was still cold; the reducer correctly rejected the unsafe transition.
- Added an explicit developer-only `Complete boot` control and updated the browser flow to reach `ready` before selecting reverse. This preserves the lifecycle safety rule rather than weakening it.
- Local focused checks after the correction: typecheck, lint, 27 unit tests and diff check passed.

## CI browser failure correction 4

- Local browser verification showed reverse gear intentionally changes the active application to the rear parking view, so the browser assertion was incorrect rather than the reducer behavior.
- Updated the assertion to require `Rear parking view` and `Feed available`, preserving the reverse-camera transition contract.
