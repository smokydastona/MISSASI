# Miss Sassy — Master Character Bible

**Status:** Phase 4 — Character Bible  
**Branch:** main  
**Repository:** smokydastona/MISSASI  
**Source:** MISSASI/assets/master/concept/MISS_SASSY_CONCEPT.md

## 1. Overview

This document is the single authoritative reference for Miss Sassy, the MISSASI mascot. Every depiction of Miss Sassy across every platform (simulator, OS, Android companion, documentation, boot sequence, Animation Laboratory) must conform to this bible. The same character must remain recognizable in every scene.

## 2. Physical Description

Miss Sassy is a little pink piglet with:
- Soft, rounded body proportions
- Large expressive eyes with visible highlights
- Distinctive rounded snout with two nostrils
- Rounded, slightly floppy ears
- Small curly tail
- Oversized signature headphones
- Playful, affectionate, mischievous personality

## 3. Color Palette (Authoritative)

| Name | Hex | Usage |
|------|-----|-------|
| piglet-light | #FFD7E8 | Body highlights, inner cheeks |
| piglet-base | #FFC8DD | Main body color |
| piglet-deep | #EF83B8 | Body shadows, ear interiors |
| piglet-dark | #B84F87 | Deepest shadows, outline accents |
| snout-light | #FFE8F0 | Snout highlight |
| snout-base | #FFD7E8 | Snout main color |
| snout-deep | #EFB8C8 | Snout shadow |
| ink | #351B39 | Eyes, nostrils, mouth, primary outlines |
| highlight-white | #FFFFFF | Eye glints, shine accents |
| headphone-accent | #FF94D3 | Headphone band and ring highlights |
| headphone-base | #FFB6D9 | Headphone main color |
| headphone-deep | #EF83B8 | Headphone shadows |
| sassy-surface | #0B0D15 | OS background surface |

## 4. Proportions (Anatomical Reference)

All views must maintain these proportions:

- **Head-to-body ratio:** Head is approximately 40% of total height (large head, small body = cute/proportions rule)
- **Body:** Soft oval, approximately 60% of head width
- **Legs:** Short, rounded, approximately 25% of body height
- **Ears:** Positioned at top corners of head, approximately 35% of head height
- **Eyes:** Large, positioned in upper third of face, approximately 6% of head diameter each
- **Snout:** Centered lower face, approximately 35% of head width, 25% of head height
- **Tail:** Small curly, positioned at rear center, approximately 15% of body height
- **Headphones:** Oversized, band arcs over top of head, earcups extend beyond head width

## 5. Required Views

| View ID | Description | Status |
|---------|-------------|--------|
| bible-front | Front view, neutral expression | Required |
| bible-rear | Rear view, showing tail and back of headphones | Required |
| bible-profile-left | Left profile (90°) | Required |
| bible-profile-right | Right profile (90°) | Required |
| bible-3q-front-left | Three-quarter front from left | Required |
| bible-3q-front-right | Three-quarter front from right | Required |
| bible-3q-rear-left | Three-quarter rear from left | Required |
| bible-3q-rear-right | Three-quarter rear from right | Required |

Each view must show:
- Canonical pink piglet body
- Signature headphones (all views)
- Expressive eyes
- Snout with two nostrils
- Rounded ears
- Small curly tail (visible in rear and 3q-rear views)

## 6. Facial Expressions

| Expression ID | Name | Description | Use case |
|---------------|------|-------------|----------|
| expr-idle | Idle | Neutral, alert, soft smile | Default screen presentation |
| expr-happy | Happy | Wide smile, bright eyes, cheeks raised | Success states, media playing |
| expr-listening | Listening | Head tilted slightly, eyes focused | Voice input, phone calls |
| expr-navigating | Navigating | Eyes forward, focused expression | Navigation active |
| expr-warning | Warning | Slight frown, eyebrows lowered | Warnings, cautions |
| expr-recovery | Recovery | Gentle smile, reassuring eyes | System recovery |
| expr-waking | Waking | Eyes opening, yawn or stretch | Boot sequence |
| expr-sleepy | Sleepy | Half-closed eyes, relaxed | Standby/sleep mode |
| expr-curious | Curious | Head tilt, wide eyes, slight smile | Discovery, new features |
| expr-determined | Determined | Firm mouth, focused eyes | Mechanic, repair scenarios |
| expr-playful | Playful | Wink or smirk, raised eyebrow | Idle animations |
| expr-surprised | Surprised | Wide eyes, small open mouth | Unexpected events |

## 7. Linework Rules

- Outlines use `ink` (#351B39) or `piglet-deep` (#EF83B8) depending on area
- Line weight: consistent, approximately 2-3px at reference resolution (512px)
- No hard black outlines on body; use deep pink for softer edges
- Eye outlines are full `ink` (#351B39)
- Snout outline uses `snout-deep` (#EFB8C8)
- Headphone outlines use `headphone-deep` (#EF83B8)

## 8. Shading Rules

- Light source: top-left, soft and diffused (consistent across all views)
- Body shading: `piglet-base` → `piglet-deep` → `piglet-dark` for core shadows
- Cheek shading: `piglet-light` with soft opacity overlay
- Snout shading: `snout-base` → `snout-deep`
- Headphone shading: `headphone-base` → `headphone-deep`
- Highlight white used sparingly for eye glints and shine
- Soft ambient occlusion under body, ears, headphones
- No hard edges on shadows; all shading blends softly

## 9. Clothing and Accessory Rules

- The signature headphones are ALWAYS present unless a specific costume replaces them with equivalent headwear
- Costumes change only clothing/accessories, never the canonical piglet body, face, ears, snout, or tail
- Each costume preserves the same color palette for skin/snout/ears/tail
- Costume accessories must be readable at small sizes (app icon, favicon)
- Seasonal costumes (raincoat, winter, pyjamas) must still allow facial expressiveness

## 10. Character Poses

| Pose ID | Name | Description |
|---------|------|-------------|
| pose-signature | Signature pose | Standing, headphones on, gentle smile, ears relaxed |
| pose-trotting | Trotting | Mid-stride, ears bouncing slightly, tail curling |
| pose-sitting | Sitting | On haunches, headphones visible, tail curled around |
| pose-sleeping | Sleeping | Curled up, headphones still on, eyes closed |
| pose-waving | Waving | One front leg raised, friendly |
| pose-listening | Listening | Head tilted, ears perked, eyes focused |
| pose-thinking | Thinking | One hoof to chin, eyes up and to side |
| pose-dancing | Dancing | Body swaying, ears bouncing, tail wiggling |

## 11. Lighting References

- Primary light: soft, diffused, from upper-left (10 o'clock position)
- Fill light: soft, from lower-right, approximately 30% intensity of primary
- Rim light: subtle pink/white edge light on headphones and ear tips
- Ambient occlusion: soft, under body and accessories
- No harsh shadows on face; expression must always be readable

## 12. Animation Principles (Applied)

All Miss Sassy animation must demonstrate:
- Squash and stretch (body compresses on landing, stretches on movement)
- Anticipation (small counter-movement before major action)
- Staging (clear focus on the subject, readable silhouette)
- Follow-through (ears and tail continue moving after body stops)
- Overlapping action (head turns before body, ears move independently)
- Ease in/ease out (smooth acceleration and deceleration)
- Natural movement arcs (head turns arc, not linear)
- Secondary action (tail wags while walking, ears perk while listening)
- Timing (meaningful duration for each emotion/beat)
- Exaggeration (expressions readable at small sizes)
- Consistent volume (body mass doesn't change during deformation)
- Appeal (character is charming and engaging)

## 13. Scale References

| Context | Size | Notes |
|---------|------|-------|
| App icon | 1024×1024 master; derived 48×48, 32×32, 16×16 | Simplified, headphones prominent |
| Favicon | 32×32, 16×16 | Brand mark only, no full character |
| Shell header mini | 32×32 | Small avatar, face-focused |
| Shell header standard | 64×64 | Full head and shoulders |
| Shell header large | 128×128 | Full upper body |
| Boot screen | Full-screen cinematic | Full body, detailed environment |
| Animation Laboratory | Variable | Full rig preview |

## 14. Cross-Platform Consistency

The same Miss Sassy model is used across:
- GitHub Pages simulator (React/CSS)
- MISSASI OS (Qt/QML HMI)
- Android companion (Jetpack Compose)
- Design Studio
- Animation Laboratory
- Engineering Laboratory
- Boot experience
- Recovery experience

No platform-specific redesigns. Editable master assets are the single source of truth.

## 15. Approval Status

| Element | Status |
|---------|--------|
| Character concept | Approved (Phase 3 complete) |
| Character bible | Draft (this document) |
| Editable master artwork | Pending (Phase 7) |
| Rigging | Pending (Phase 8) |
| Visual review | Pending |
