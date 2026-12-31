# Layered Character Artwork — Miss Sassy

**Status:** Phase 7 — Layered Character Artwork  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

High-resolution layered illustration of Miss Sassy with transparent character-part preparation. Editable master artwork is preserved; runtime derivatives are generated from masters.

## 2. Master Artwork Specifications

| Asset | Format | Resolution | Layers | Transparency |
|-------|--------|------------|--------|--------------|
| miss-sassy-master-full | PSD/XCF/KRA master | 2048×2048 | Full layer separation | Yes |
| miss-sassy-body | PNG transparent | 1024×1024 | Body base | Yes |
| miss-sassy-head | PNG transparent | 1024×1024 | Head base | Yes |
| miss-sassy-face | PNG transparent | 1024×1024 | Face features | Yes |
| miss-sassy-eyes | PNG transparent | 1024×1024 | Eyes, eyelids, brows | Yes |
| miss-sassy-snout | PNG transparent | 1024×1024 | Snout, nostrils | Yes |
| miss-sassy-ears | PNG transparent | 1024×1024 | Left and right ears | Yes |
| miss-sassy-tail | PNG transparent | 1024×1024 | Curly tail | Yes |
| miss-sassy-headphones | PNG transparent | 1024×1024 | Band and earcups | Yes |
| miss-sassy-limbs | PNG transparent | 1024×1024 | Front and rear legs | Yes |

## 3. Layer Naming Convention

All layer names use snake_case:
- `body_base`
- `body_shadow`
- `body_highlight`
- `head_base`
- `head_shadow`
- `face_features`
- `eye_left_base`
- `eye_left_glint`
- `eye_left_lid`
- `eye_right_base`
- `eye_right_glint`
- `eye_right_lid`
- `eyebrow_left`
- `eyebrow_right`
- `snout_base`
- `snout_shadow`
- `nostril_left`
- `nostril_right`
- `mouth`
- `cheek_left`
- `cheek_right`
- `ear_left`
- `ear_right`
- `tail`
- `headphone_band`
- `headphone_earcup_left`
- `headphone_earcup_right`
- `leg_front_left`
- `leg_front_right`
- `leg_rear_left`
- `leg_rear_right`

## 4. Export Requirements

- PNG with alpha channel for all transparent parts
- WebP derivatives for runtime (smaller file size)
- SVG for suitable vector components (logo, wordmark, simple icons)
- 4K background masters where applicable
- Transparent edges preserved; no atlas bleeding in sprite sheets
- Different resolutions for different display classes (Pi, Android, browser)

## 5. Costume Layer Integration

Each costume adds costume-specific layers on top of the base character:
- `costume_<id>_clothing_base`
- `costume_<id>_clothing_shadow`
- `costume_<id>_accessory_base`
- `costume_<id>_accessory_shadow`

Base character layers remain unchanged; costume layers toggle visibility.

## 6. Approval Status

| Element | Status |
|---------|--------|
| Layer specification | Draft (this document) |
| Master artwork files | Pending creation |
| Layer exports | Pending |
| Visual review | Pending |
