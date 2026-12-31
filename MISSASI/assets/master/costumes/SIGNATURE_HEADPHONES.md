# Signature Headphone Costume — Miss Sassy

**Status:** Phase 5 — Signature Costume  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

The signature headphone costume is Miss Sassy's primary and default appearance. It is the official mascot identity used across all MISSASI platforms: logo, application icon, OS branding, media interface, boot sequence, home screen, simulator identity, companion branding, and documentation artwork.

## 2. Design Specification

### Headphones
- **Style:** Oversized, over-ear, playful and chunky (not realistic)
- **Band:** Arcs over the top of the head, wider than the head itself
- **Earcups:** Large circular rings that frame but don't cover the ears entirely
- **Color:** `headphone-base` (#FFB6D9) with `headphone-accent` (#FF94D3) highlights and `headphone-deep` (#EF83B8) shadows
- **Position:** Always present unless a costume replaces them with equivalent headwear

### Canonical Piglet (unchanged)
- Pink body, large expressive eyes, distinctive snout, rounded ears, small curly tail
- All bible proportions and colors apply

## 3. Required Assets

| Asset ID | Description | Format | Resolution |
|----------|-------------|--------|------------|
| costume-headphones-full | Full-color brand illustration | PNG (master) | 2048×2048 |
| costume-headphones-vector | Simplified vector logo | SVG | Resolution-independent |
| costume-headphones-small | Small-size logo variant | PNG | 128×128 |
| costume-headphones-mono | Monochrome logo | SVG/PNG | Resolution-independent |
| costume-headphones-transparent | Transparent logo | PNG | 1024×1024 |
| costume-headphones-app-icon | App icon | PNG | 1024×1024 master |
| costume-headphones-favicon | Favicon | PNG | 32×32, 16×16 |
| costume-headphones-wordmark | MISSASI wordmark | SVG | Resolution-independent |
| costume-headphones-lockup-horizontal | Horizontal lockup | SVG | Resolution-independent |
| costume-headphones-lockup-vertical | Vertical lockup | SVG | Resolution-independent |

## 4. Small-Scale Variations

Small-scale variations are designed intentionally, not created by shrinking complex illustrations:

- **App icon (1024×1024):** Full Miss Sassy with headphones, face-centered, simplified details
- **Favicon (32×32):** Brand mark only (headphones + silhouette), no text
- **Shell mini (32×32):** Face-focused avatar, headphones visible
- **Shell standard (64×64):** Head and shoulders, headphones prominent

## 5. Usage by Platform

| Platform | Usage | Asset |
|----------|-------|-------|
| MISSASI OS | Shell header avatar, boot screen, home screen | costume-headphones-full |
| Android companion | App icon, branding | costume-headphones-app-icon |
| GitHub Pages simulator | Header avatar, brand mark | costume-headphones-vector |
| Design Studio | Identity reference | All assets |
| Animation Laboratory | Character preview | Full rig + costume |
| Documentation | Cover art, figures | costume-headphones-full |

## 6. Animation Context

In the signature costume, Miss Sassy:
- Breathes (gentle chest expansion)
- Blinks naturally
- Looks around (eyes and head move independently)
- Ears twitch and perk
- Tail curls and uncurls slightly
- Smiles and settles into signature pose

## 7. Approval Status

| Element | Status |
|---------|--------|
| Costume concept | Approved |
| Editable master artwork | Pending |
| Vector logo | Pending |
| Visual review | Pending |
