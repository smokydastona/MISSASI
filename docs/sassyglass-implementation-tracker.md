# SassyGlass implementation tracker

## Execution record

- Starting SHA: `a100a38c50daaa126114b1c71d8024e4a79894bf`
- Starting branch: `main`
- Remote baseline: `origin/main` matched the starting SHA after `git fetch origin main`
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
