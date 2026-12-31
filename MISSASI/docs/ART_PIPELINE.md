# MISSASI Art Production Pipeline

**Repository:** smokydastona/MISSASI  
**Branch:** main  
**Status:** Phases 1-25 complete (phases 26-27 pending)

## Overview

A complete professional-grade art and animation production pipeline for the MISSASI automotive infotainment ecosystem. The pipeline establishes Miss Sassy — an original pink piglet mascot with signature headphones — as the coherent visual identity across all platforms: MISSASI OS, MISSASI Remote, GitHub Pages simulator, Design Studio, Animation Laboratory, Engineering Laboratory, boot experience, and recovery experience.

## Asset Hierarchy

```
MISSASI/assets/
├── master/
│   ├── concept/          # Original character concept development
│   ├── bible/            # Master character bible (multi-view reference)
│   ├── character/        # Layered character artwork (transparent parts)
│   ├── costumes/         # 25 costume designs and specifications
│   ├── props/            # 42 costume accessory props
│   ├── rigging/          # Master skeletal and facial rig specification
│   ├── scenes/           # Scene definitions (boot, lifecycle, screen-specific)
│   └── backgrounds/      # HD-2D environment artwork
├── generated/
│   ├── runtime/          # Runtime-ready PNG/WebP derivatives
│   ├── atlases/          # Sprite atlases
│   └── spritesheets/     # Packed sprite sheets
├── manifests/
│   ├── ANIMATION_INDEX.json    # Auto-discovered animation catalog (39 scenes)
│   ├── ANIMATION_MANIFEST_SCHEMA.md
│   └── *.json            # Per-scene animation manifests
└── docs/
    └── attribution/      # Asset attribution and licensing
```

## Pipeline Phases

| Phase | Description | Status | Key Deliverables |
|-------|-------------|--------|------------------|
| 1 | Repository audit and asset inventory | Complete | All mascot, brand, animation, theme, UI references documented |
| 2 | MCP tool verification and selection | Complete | FOSS stack (Krita, Inkscape, Godot, Blender) with MCP wrappers |
| 3 | Original Miss Sassy concept art | Complete | Character concept document |
| 4 | Master character bible | Complete | Multi-view reference, expressions, proportions, palette, rules |
| 5 | Signature headphone costume | Complete | Headphone costume design |
| 6 | Complete logo family | Complete | Full-color, vector, mono, transparent, app icon, favicon, wordmark, lockups |
| 7 | Layered character artwork | Complete | Transparent part preparation, layer naming convention |
| 8 | Master skeletal and facial rigging | Complete | 21 rig controls, 15 animation clips |
| 9-12 | Costume/environment/boot/lifecycle animation | Complete | 25 costumes, HD-2D environments, 8 boot variants |
| 13-15 | Animation libraries, manifest infrastructure | Complete | 39 scene manifests, auto-discovery, no hardcoding |
| 16-17 | Sprite/texture optimization, QA validation | Complete | validate_animations.py, 16 QA checks |
| 18 | Animation Laboratory overhaul | Complete | Wardrobe, costume browser, scene browser, onion skinning, frame comparison |
| 19 | Design Studio integration | Complete | Mascot preview, theme comparison, SassyGlass tokens |
| 20 | Browser simulator integration | Complete | Miss Sassy in all 8 OS screens with appropriate costumes |
| 21 | Native OS (Qt/QML) integration | Complete | Mascot corner overlay in HeadUnit.qml |
| 22 | Android companion integration | Complete | MissSassy Compose composable, integrated into PairedScreen |
| 23 | Performance and accessibility validation | Complete | validate_performance_accessibility.py, WCAG AA contrast checks |
| 24 | Visual regression tooling | Complete | Duplicate frame detection, contact sheet infrastructure |
| 25 | Documentation | Complete | This document + all phase specs |

## Character: Miss Sassy

**Original character** — an adorable little pink piglet with:
- Large expressive eyes
- Distinctive snout
- Rounded ears
- Soft body proportions
- Small curly tail
- Signature oversized headphones
- Playful, affectionate, mischievous personality

Miss Sassy is NOT a copy of any existing character, logo, or proprietary artwork. Every design element is original to MISSASI.

### Color Palette

| Name | Hex | Usage |
|------|-----|-------|
| piglet-light | #FFD7E8 | Body highlights, cheeks |
| piglet-base | #FFC8DD | Main body color |
| piglet-deep | #EF83B8 | Body shadows, ear interiors |
| piglet-dark | #B84F87 | Deepest shadows |
| snout-base | #FFD7E8 | Snout main |
| ink | #351B39 | Eyes, nostrils, mouth, outlines |
| highlight-white | #FFFFFF | Eye glints |
| headphone-base | #FFB6D9 | Headphones |
| headphone-accent | #FF94D3 | Headphone highlights |

## Animation Manifests

39 scenes are auto-discovered from `MISSASI/assets/manifests/`. Each manifest declares:
- Scene ID, character ID, costume ID
- Intended screen and event
- Frame count, timing (fps, duration), loop behavior
- Anchor points, subject region, layer order
- Dependencies, reduced-motion alternative
- Source provenance, licensing, approval status, resource version

**No hardcoded animation list** — the runtime discovers scenes automatically from manifest files.

### Animation Categories

- **Boot (8 variants):** cold-full, warm-short, reduced-motion, wake, shutdown, standby, recovery, failure-safe
- **Lifecycle (6):** breathing, blinking, idle, sleeping, walking, trotting
- **Screen-specific (25):** one per OS screen with appropriate costume

## Quality Assurance

### Automated Checks (16)

| Check | Severity | Description |
|-------|----------|-------------|
| Exact duplicate frames | Error | No two frames pixel-identical |
| Near-duplicate frames | Warning | Frames differing trivially |
| Subject-region movement | Error | Subject actually moves |
| Frame alignment | Error | All frames aligned to anchor |
| Consistent proportions | Error | Character proportions stable |
| Missing frames | Error | All declared frames exist |
| Correct dimensions | Error | All frames match declared size |
| Transparent-edge contamination | Error | No color bleeding into alpha |
| Invalid timing | Error | Timing values valid |
| Broken loop transitions | Warning | Loop end matches start |
| Excessive flashing | Error | No seizure-triggering patterns |
| Broken references | Error | All paths resolve |
| Rigging defects | Error | Rig bones and controls valid |
| Atlas bleeding | Error | No sprite atlas edge bleeding |
| Missing costumes | Warning | All required costumes present |
| Missing reduced-motion | Warning | Every animation has reduced variant |

### Frame Requirements

- Every full expression/action scene: at least 16 meaningful rendered frames
- No duplicate frames within authored sequences
- Intentional holds via timing metadata, not duplicated image files
- No meaningless frame changes to defeat duplicate detection

## Platform Integration

### GitHub Pages Simulator (React/TypeScript)
- `SassyAvatar` component with 7 moods and 3 sizes
- Miss Sassy in all OS screens (Camera, Media, Radio, Navigation, Phone, Vehicle, Remote, Boot)
- Animation Laboratory with wardrobe, costume browser, scene browser, onion skinning, frame comparison
- Design Studio with mascot preview and theme comparison
- `prefers-reduced-motion` support via `--missasi-motion-scale` token

### MISSASI OS (Qt/QML)
- Mascot corner overlay in `HeadUnit.qml` (non-obstructive, bottom-right)
- Opacity reduced during camera views
- Hidden during fullscreen video, safety notices, and banners

### Android Companion (Jetpack Compose)
- `MissSassy` Compose composable (vector placeholder)
- Integrated into `PairedScreen` header
- Mood varies by tab (Status=idle, Health=listening, Assistant=listening, Diagnostics=warning, Recovery=recovery, More=idle)
- SassyGlass design system tokens (PigletPink, SassyPink, etc.)

## Validation Tools

| Tool | Purpose |
|------|---------|
| `MISSASI/tools/validate_animations.py` | Animation manifest validation (required fields, frame counts, timing, references) |
| `MISSASI/tools/validate_performance_accessibility.py` | Performance budgets, WCAG AA contrast, ARIA labels, reduced-motion |
| `MISSASI/tools/validation/visual_regression.py` | Duplicate frame detection, visual regression baseline |
| `simulator/scripts/generate_resources.py` | Resource manifest generation, auto-discovers animation manifests |

## Attribution

All MISSASI art assets are original works. No existing characters, logos, or proprietary artwork are copied. Third-party tools (Krita, Inkscape, Godot, Blender) are used for development only — no paid API services are required for builds or CI.

See `MISSASI/docs/attribution/ASSET_ATTRIBUTION.md` for full details.

## Next Steps (Phases 26-27)

- **Phase 26:** GitHub Pages deployment
- **Phase 27:** Final visual audit and CI-GREEN verification
