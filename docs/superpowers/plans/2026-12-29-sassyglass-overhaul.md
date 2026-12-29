# SassyGlass overhaul implementation plan

## Baseline

- Starting branch: `main`
- Starting commit: `ecc2c7dce9ad6a053cb6f75e07c11304d48ca990`
- Remote baseline: `origin/main` at the same commit
- Execution branch: `main` only; no feature branch, backup branch, or worktree may be created
- Vendored Godwit boundary: `missasi/godwit/`; MISSASI-owned UI and adapters stay outside it.
- Product safety boundary: the local dashboard remains loopback-only/read-only; Android remains an authenticated companion; `validation/register.toml` remains authoritative for capability evidence.

## Execution units

1. **Audit and tracker**
   - Create machine-readable UI/resource inventory and human tracker.
   - Record actual files, routes, consumers, capability dependencies, tests, and blockers.
   - Acceptance: every currently discovered MISSASI browser, Android, resource, theme, Godwit integration, packaging, and CI surface appears in the inventory.

2. **Resource defect remediation**
   - Reproduce the four declared animation fallbacks.
   - Add decoded-pixel hashes, duplicate/near-duplicate checks, manifest validation, and deterministic ZIP checks.
   - Replace primitive brand rendering with a reusable vector-safe MISSASI mark and add a live consumer hook without changing service semantics.
   - Acceptance: focused resource tests fail before the fix, pass after it, and two independent builds have identical SHA-256 hashes.

3. **SassyGlass token foundation**
   - Extend the existing validated TOML schema and generated CSS variables; preserve legacy token names.
   - Add the seven packaged themes as validated manifests, with contrast metadata and reduced-motion/glow settings.
   - Generate browser tokens from the existing loader and document platform adapter seams for Compose/Godwit.
   - Acceptance: theme tests cover all built-ins, invalid imports still fall back safely, and CSS contains no user-provided executable content.

4. **Dashboard integration**
   - Redesign the existing HTML/CSS/JS shell, navigation, cards, status states, screen composition, and resource references.
   - Preserve truthful capability states, stale/failure clearing, bounded polling, semantic HTML, CSP, and read-only routes.
   - Acceptance: existing API/static tests pass; hash navigation, feature-gated Assistant, stale state, and theme delivery are covered.

5. **Android foundation**
   - Add native SassyGlass Compose tokens and reusable surfaces in `android/app`; keep `android/core` pure JVM.
   - Apply the system to existing pairing, waiting, paired status, assistant, diagnostics, and recovery surfaces without creating a second head unit.
   - Acceptance: core JVM tests remain independent of Android UI; app compilation/lint is run when SDK/dependencies are available; runtime status is reported honestly.

6. **Godwit/deployment integration and documentation**
   - Add only MISSASI-owned overlays/adapters and package resources through the existing image mechanisms; do not rewrite vendored HMI.
   - Update design, architecture, resource, Android, and troubleshooting docs with evidence limits and remaining blockers.
   - Acceptance: vendored snapshot/provenance checks pass; wheel/resource packaging and image integration paths remain intact.

7. **Verification and release gate**
   - Run focused tests first, then Python, resource, dashboard, Android core/app, package, and CI checks available in the environment.
   - Produce a final audit with passed, failed, unavailable, and externally blocked checks. Do not promote hardware evidence or production readiness.

## Explicit non-goals and blockers

- No speculative camera, vehicle, navigation, projection, or assistant protocols.
- No fabricated telemetry or hardware acceptance.
- No claim of a complete rigged mascot production pipeline when the repository has no approved source artwork or visual inspection workflow. The first implementation milestone will provide an original, deterministic vector mascot/brand foundation only where it can be tested and maintained in-repository; remaining art-production requirements stay explicitly tracked.
- Physical head-unit, camera, vehicle, and Android runtime validation remain environment-dependent and will be reported as such.

## Commit strategy

Commit after the audit/tracker, resource defect remediation, token/theme foundation, dashboard milestone, Android milestone, and final verification. Push `main` after each independently validated milestone when remote access permits; verify the current branch is `main` before every commit and push; never force-push or create another branch.
