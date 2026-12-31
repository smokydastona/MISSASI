# HD-2D Environmental Art Specification

**Status:** Phase 10 — HD-2D Environment Production  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

Layered hand-drawn environments where appropriate, supporting foreground, background, midground, parallax, dynamic shadows, soft lighting, reflections, atmospheric particles, glowing accents, weather effects, day/night variations, and subtle depth of field.

## 2. Layer Structure

| Layer ID | Description | Parallax Factor | Use |
|----------|-------------|-----------------|-----|
| bg-sky | Background sky (day/night variants) | 0.0 | Far background |
| bg-distant | Distant hills/buildings | 0.1 | Background depth |
| mid-ground | Midground elements (trees, structures) | 0.4 | Mid depth |
| fg-character | Character layer (Miss Sassy) | 1.0 | Subject |
| fg-foreground | Foreground illustrations (frames, UI edges) | 0.7 | Foreground depth |
| fx-particles | Atmospheric particles (dust, snow, rain) | 0.5 | Effects |
| fx-lighting | Soft environmental lighting overlays | 0.0 | Lighting |
| fx-reflections | Reflections (water, glass, polished surfaces) | 0.3 | Reflections |
| fx-glow | Glowing accents (headphones, buttons) | 0.2 | Glow effects |
| fx-weather | Weather effects (rain, snow, fog) | 0.6 | Weather |

## 3. Supported Effects

- Parallax scrolling between layers
- Dynamic shadows (character casts shadow on ground)
- Soft environmental lighting (ambient + directional)
- Reflections on reflective surfaces
- Atmospheric particles (dust motes, snow, rain)
- Glowing accents (headphone lights, screen glows)
- Weather effects (rain, snow, fog)
- Day/night variations (palette swaps, lighting changes)
- Subtle depth of field (blur on foreground/background)

## 4. Godot Evaluation

Evaluate 2D billboard sprites positioned within optional 3D scene environments using Godot. Pre-rendered results or lightweight runtime representations as appropriate for each target.

**Targets:**
- Raspberry Pi: Pre-rendered backgrounds, lightweight sprites
- Android companion: Pre-rendered, optimized atlases
- GitHub Pages simulator: CSS-based or canvas-rendered, no heavy engine

Do not require a heavyweight game engine for the entire production infotainment interface unless independently justified.

## 5. Resolution Targets

| Display Class | Background Resolution | Character Resolution |
|---------------|----------------------|---------------------|
| Raspberry Pi (7" display) | 1024×600 | 512×512 |
| Android companion (phone) | 1920×1080 | 1024×1024 |
| GitHub Pages simulator (browser) | 1920×1080 | 1024×1024 |
| Master artwork | 4K (3840×2160) | 2048×2048 |

## 6. Approval Status

| Element | Status |
|---------|--------|
| Environment spec | Draft (this document) |
| Background masters | Pending |
| Parallax implementation | Pending |
| Visual review | Pending |
