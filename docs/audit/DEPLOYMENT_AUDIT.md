# MISSASI Deployment Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## Deployment Findings (from OS audit)

| ID | Severity | Finding |
|---|---|---|
| OS-01 | P0 | Raspberry Pi OS image installs unreadable service configuration (`/etc/MISSASI` mode 0750, `status.toml` mode 0640, no MISSASI group ownership) |
| OS-02 | P0 | Godwit Yocto recipe does not correctly provision service account (no useradd inheritance) |
| OS-03 | P0 | Godwit recipe uses inconsistent source-unpacking layout (S vs UNPACKDIR) |
| OS-04 | P1 | Two materially different OS build paths (pi-gen vs Godwit/Yocto) |
| OS-05 | P1 | Vendored Godwit provenance recorded but not verified |
| OS-06 | P1 | Godwit image builds separately pinned MISSASI revision |
| OS-07 | P1 | Godwit HMI not optional in image recipe |
| OS-08 | P1 | State directory permissions break one-shot safe mode |
| OS-09 | P1 | Updates stop working service before building replacement |
| OS-10 | P1 | Rollback changes code without restoring matching deployment metadata |
| OS-11 | P1 | Release assembly silently excludes staged Godwit tree |
| OS-12 | P1 | Bundle verification accepts incomplete/unlisted contents |
| OS-13 | P1 | Headless artifact checksum generation can include itself |
| OS-14 | P1 | Downloaded release installation scripts require absent Git checkout |
| OS-15 | P1 | Installed version and update identity inconsistent (VERSION=0.2 vs pyproject.toml=0.1.0) |

---

## Installation Readiness

- **Clean Raspberry Pi provisioning:** NOT VERIFIED — no image boot evidence
- **Documented installation procedures:** Partially documented in `docs/deployment.md` and `deploy/`
- **First-boot provisioning:** Not verified
- **Offline operation:** Not verified
- **OS image generation:** Builds succeed but bootability unverified
- **Image reproducibility:** Not verified
- **Image integrity:** Not verified
- **Update mechanisms:** Not verified
- **Rollback mechanisms:** Not verified
- **Interrupted-update recovery:** Not verified

---

## Manual Setup Steps Requiring Automation

1. Service account creation and configuration ownership (`/etc/MISSASI`, `/var/lib/MISSASI`)
2. Godwit service account provisioning in Yocto recipe
3. Source-unpacking layout alignment
4. Version consistency across VERSION, pyproject.toml, and release metadata
5. Bundle completeness verification
6. Checksum generation excluding self-referential files
7. Standalone installer without Git dependency
