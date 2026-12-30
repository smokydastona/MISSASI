# SassyGlass implementation tracker

Baseline: `72ea9dadd12fe0bddda2be207f1e6a8cac54895a` on `main`
Execution branch: `main` only; no task branch or worktree is permitted
Classification remains **NOT PRODUCTION READY**; visual work must not promote capability evidence.

Status vocabulary: `existing-compliant`, `redesign`, `defective`, `missing`, `obsolete`, `duplicate`, `hardware-dependent`, `externally-blocked`.

## Phase 0 audit inventory

| Surface | Platform | Source | Current behavior | Status | Acceptance / dependency |
|---|---|---|---|---|---|
| Dashboard shell | Browser | `MISSASI/ui/index.html` | One semantic HTML document with seven hash-selected screen sections | redesign | Preserve semantic HTML, CSP, loopback/read-only boundary, and responsive layout |
| Dashboard renderer | Browser | `MISSASI/ui/dashboard.js` | Polls capability, health, status, optional vehicle/media/voice/events; explicit unavailable states | redesign | Preserve bounded refresh, stale handling, failed-refresh clearing, no fabricated values |
| Dashboard styling | Browser | `MISSASI/ui/dashboard.css` | Flat dark cards, single mobile breakpoint, sticky tabs | redesign | SassyGlass shell, states, focus, reduced motion, driving-safe simplification |
| Theme loader | Browser/backend | `MISSASI/ui/theme.py` | Validated TOML emits CSS variables; unsafe IDs/paths fall back to packaged default | existing-compliant / redesign | Preserve safe local fonts and raw CSS/HTML/JS rejection; add versioned tokens |
| Default theme | Browser/backend | `MISSASI/ui/themes/default/theme.toml` | One dark theme | missing | Add seven validated themes while retaining `default` compatibility |
| Static resource delivery | Backend | `MISSASI/api/app.py` | Serves HTML, CSS, JS, theme CSS, ZIP pack, and bounded packaged animation-frame routes | existing-compliant | Keep route and content contract; add safe resource metadata and consumer references |
| Resource generator | Python | `MISSASI/tools/resource_pack.py` | Generates primitive PNGs and declared animation frames; animation names fall through static drawing | defective | Meaningful frame generation, decoded hashes, manifest schema, deterministic ZIP |
| Resource archive | Python package | `MISSASI/ui/resource-packs/missasi-default.zip` | Packaged visual contract consumed by loopback dashboard frame routes | existing-compliant / redesign | Extend safe consumers without adding executable behavior |
| Resource tests | Python | `tests/test_resource_pack.py` | Checks archive names, PNG signatures, decoded movement, playback delivery, bounds, and reproducibility | existing-compliant / redesign | Extend subject-aware motion and runtime integration coverage |
| Theme tests | Python | `tests/test_theme.py` | Checks user theme parsing, fallback, route/CSS | redesign | Cover seven built-ins, token version migration, contrast metadata |
| Main dashboard screen | Browser | `index.html`, `dashboard.js` | Health/capability summary and preview container | redesign | Glass hero, truthful metrics, mascot never obscures critical information |
| Camera screen | Browser | `index.html`, `dashboard.js` | Capability, settings, recording state cards | redesign | Explicit blocked/not-verified states; no camera protocol or control invention |
| Media screen | Browser | `index.html`, `dashboard.js` | Media capability and supported file listing/playback links | redesign | Preserve actual data and unsupported state; no fake playback |
| System screen | Browser | `index.html`, `dashboard.js` | Health, network, diagnostics summaries | redesign | Add readable system status and stale/degraded states |
| Vehicle screen | Browser | `index.html`, `dashboard.js` | Capability and vehicle provider data | redesign | Preserve measured/unsupported distinction; no invented gauges |
| Diagnostics screen | Browser | `index.html`, `dashboard.js` | Health, events, report | redesign | Add structured timeline/status presentation without secrets |
| Assistant screen | Browser | `index.html`, `dashboard.js` | Feature-gated voice character/status information | redesign | Keep optional/off-by-default and capability truthful |
| Android app shell | Android Compose | `android/app/src/main/kotlin/com/MISSASI/companion/MainActivity.kt` | Pairing, waiting, paired tabs, generic Material 3 | redesign | Native SassyGlass tokens/components, no WebView, retain companion boundary |
| Android state model | Android | `android/app/src/main/kotlin/com/MISSASI/companion/AppModel.kt` | Lifecycle-aware gateway/session state and operations | existing-compliant | UI changes must not move protocol/business logic into Compose |
| Android core protocol | Pure JVM | `android/core/src/main/kotlin/com/MISSASI/gateway/` | Pairing, TLS pinning, session, live channel, camera probe | existing-compliant | No Android UI dependencies; preserve security and replay/revocation behavior |
| Android core tests | Pure JVM | `android/core/src/test/kotlin/com/MISSASI/gateway/` | Protocol and interop tests | existing-compliant | Run with documented core-only command |
| Godwit HMI | Vendored OS | `missasi/godwit/` | Upstream HMI and deployment foundation | existing-compliant | Use MISSASI-owned overlays/adapters; preserve attribution and snapshot |
| Godwit integration | OS/image | `missasi/godwit/os/meta-godwit/recipes-missasi/` and related layers | MISSASI package/status integration | redesign | Add visual resources through existing recipes; no vendored rewrite |
| Capability evidence | Cross-platform | `validation/register.toml` | Authoritative implementation/hardware/evidence register | existing-compliant | UI cannot upgrade blocked or E0 capabilities |
| Packaging | Python/CI | `pyproject.toml`, `.github/workflows/` | Wheel/resource and CI checks | redesign | Add resource/theme integrity and reproducibility gates |
| Documentation | Cross-platform | `DESIGN.md`, `docs/*.md`, `README.md` | Existing token, boundary, audit, Android, integration docs | redesign | Document actual SassyGlass contracts, tests, limitations, and provenance |

## Phase tracker

| Phase | State | Evidence required |
|---|---|---|
| 0 Repository audit | completed | Inventory, tracker, baseline SHA, branch, remote, current defects |
| 1 Resource defect remediation | completed | Failing regression first; explicit animation branches, decoded-pixel checks, and identical independent ZIP hashes |
| 2 Brand foundation | partial | Tested MISSASI/SassyGlass vector-safe dashboard mark; approved production mascot source and full art provenance remain blocked |
| 3 Shared design infrastructure | completed | Versioned-compatible token extensions, schema tests, CSS output, seven built-in themes |
| 4 Component/icon libraries | partial | Reusable browser shell/card/state styling; full cross-platform icon/component library remains pending |
| 5 Theme collection | partial | Seven themes load and render through the safe loader; persistence/studio/synchronization remain pending |
| 6 Mascot production system | blocked | No approved editable mascot source/rig/art package exists in the repository; human art review required |
| 7 Mascot animation library | pending | Meaningful-motion manifests/previews or explicit human-review blocker |
| 8 Motion infrastructure | pending | Event-driven priority/reduced-motion controller with bounded queues |
| 9 Atmospheric effects | pending | Configurable decorative effects distinguished from real telemetry |
| 10 Godwit integration | pending | MISSASI-owned overlay/resource integration and provenance checks |
| 11 Dashboard overhaul | pending | Browser rendering and state regressions |
| 12 Android overhaul | pending | Core tests; app build/lint/runtime only where actually available |
| 13 Theme studio | pending | Functional controls and safe persistence/synchronization boundaries |
| 14 Diagnostics | pending | Truthful resource/theme/rendering diagnostics with redaction |
| 15 Lifecycle branding | pending | Boot/recovery integration paths; no artificial readiness delay |
| 16 Accessibility and safety | pending | Focus, semantics, contrast, reduced motion, driving-safe policy checks |
| 17 Performance | pending | Measured cold/warm startup, frame/memory/package data where measurable |
| 18 Comprehensive testing | pending | Focused and full applicable test results |
| 19 Packaging | pending | Wheel, archive, APK/OS image packaging results and checksums |
| 20 Documentation | pending | Updated design, architecture, resource, Android, troubleshooting docs |
| 21 Final audit | pending | Reaudit, remaining defects, external blockers, evidence status |

## Current milestone evidence

- Phase 0 branch policy and baseline were verified against `origin/main` at `72ea9dadd12fe0bddda2be207f1e6a8cac54895a`.
- The resource generator has scene-specific mascot motion for four shipped identifiers, decoded-pixel validation, and deterministic ZIP packaging covered by focused tests.
- The loopback dashboard drives Miss Sassy scene states from real refresh outcomes: loading, connected, stale, and offline. It now consumes packaged PNG animation frames through bounded loopback routes, with inline SVG fallback and reduced-motion support.
- This milestone does not claim completion of the 186-scene production library, Android runtime validation, or physical automotive acceptance.

## Known blockers and limitations

- No physical MISSASI head unit, camera, vehicle, or reverse-camera bench is available in this environment; host tests cannot promote hardware evidence.
- Android core/app Gradle validation is currently blocked by the environment's Java toolchain detection: the project requests Java 17, while the active AndroidHarness Java installation reports 21 and the packaged openjdk-17 path also reports 21.
- The repository currently contains no approved raster/vector mascot source set; production-quality multi-view/rigged art requires a real source asset workflow and human visual review. Deterministic code-generated placeholders are not acceptable as a completed mascot system.
- Existing resource pack artwork is programmatic and must be replaced or explicitly labeled as foundation art until approved assets exist.
