# MISSASI Godwit Foundation Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`  
**Vendored path:** `missasi/godwit/`  
**Source:** OS audit findings (P0-P1)

---

## Upstream Identification

- **Upstream:** TrailCurrent/TrailCurrentGodwit
- **Recorded commit:** `c63285a4e21ef073a00bd27c37c37ab3ef57e051`
- **Recorded license:** Unknown (conflicts with MIT attribution record)

---

## Local Modifications

The vendored tree contains MISSASI-specific recipes and image modifications despite documented prohibition against putting MISSASI-owned code inside it. CI checks only three vendored documentation/license files, parent README, and minimum file count of 1,900 — content identity with declared commit is not established.

---

## Integration Findings

| ID | Severity | Finding | Fix |
|---|---|---|---|
| G-001 | P0 | Yocto recipe declares USERADD_PACKAGES/USERADD_PARAM but does not inherit useradd; --group lacks explicit group name | Inherit useradd; define explicit system group/user; allocate static UID/GID |
| G-002 | P0 | Recipe uses S = "${WORKDIR}/git" while auxiliary files use ${UNPACKDIR}; mixes old/new Yocto layouts | Align S with actual Git unpack directory; configure HTTPS for Git fetcher |
| G-003 | P1 | Two materially different OS build paths (pi-gen Raspberry Pi OS vs AGL/Yocto Godwit) | Define separately named targets: missasi-pi-lite and missasi-godwit-agl |
| G-004 | P1 | Upstream provenance recorded but not verified; CI only checks file count and docs | Preserve verifiable upstream snapshot; move integration to meta-missasi layer; record tree digest |
| G-005 | P1 | Godwit image builds separately pinned MISSASI revision (4c3ab94e...) not corresponding to pi-gen commit or GITHUB_SHA | Provide immutable backend revision; record Godwit upstream and MISSASI backend revision in manifest |
| G-006 | P1 | Godwit HMI unconditionally installed; not optional for headless config | Introduce explicit image feature or separate image recipes; keep HMI out of headless target |
| G-007 | P0 | Source-unpacking layout inconsistent between recipe and auxiliary files | Align S with UNPACKDIR; verify pinned source tree contains expected Python project |

---

## Integration Boundaries

| Boundary | Direction | Status |
|---|---|---|
| MISSASI backend → Godwit HMI | Outbound | Not integrated (HMI optional, not in headless target) |
| MISSASI backend → Godwit board layers | Outbound | Not verified |
| MISSASI backend → Godwit dial firmware | Outbound | Not verified |
| MISSASI backend → Godwit radio tools | Outbound | Not verified |
| MISSASI backend → Godwit CAD | Outbound | Not verified |

---

## Recommendations

1. Do not modify vendored upstream code; use integration layers/adapters instead.
2. Move MISSASI-specific recipes out of `missasi/godwit/` into a separate `meta-missasi` layer.
3. Record upstream tree digest, license evidence, and intentional patches in a machine-readable lockfile.
4. Fail CI if any vendored file changes even when file count remains unchanged.
5. Build both pi-gen and Godwit targets independently; do not promote one as evidence for the other.
