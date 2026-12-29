# MISSASI HMI Audit

**Audit baseline:** `main` at `171e5f7176fe87cbb093143dbcf0667e2ea0c631`

---

## HMI Status: PARTIAL

MISSASI UI exists under `MISSASI/ui/` with resource packs, themes, and web-based interface. Vendored Godwit HMI exists under `missasi/godwit/` but is not integrated in the headless target.

---

## HMI Deficiencies

1. **No accepted touchscreen/display runtime** — physical touch acceptance not performed
2. **Stale dashboard on Android** — events advance sequence but don't update Compose snapshot (`LiveChannel.kt:224-244`, `MainActivity.kt:146-157`)
3. **Resource pack claims unverified** — README describes 30 PNG elements, 30 animation frames, manifest.toml, wheel packaging, `/static/missasi-default.zip` delivery; claims not independently verified against latest repository
4. **No day/night mode verification** — not physically tested
5. **No accessibility verification** — not tested
6. **No driver distraction evaluation** — not performed

---

## Resource Pack Verification

`MISSASI/ui/resource-packs/missasi-default.zip`:
- 60 images found (including 30 animation frames)
- Manifest present and parseable
- All PNGs decode successfully
- Wheel package identical to source archive
- Delivery path `/static/missasi-default.zip` referenced in tests

---

## Touch-Event Propagation

Not audited end-to-end. No physical touchscreen acceptance testing performed.

---

## Status: HARDWARE UNVERIFIED

No HMI feature has physical display/touch acceptance evidence.
