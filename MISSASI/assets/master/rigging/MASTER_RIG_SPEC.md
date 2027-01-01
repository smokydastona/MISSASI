# Master Skeletal and Facial Rig — Miss Sassy

**Status:** Specification approved; implementation blocked pending layered artwork and rig production
**Branch:** main
**Repository:** smokydastona/MISSASI
**Canonical contract:** `MISSASI/assets/master/character/CHARACTER_CONTRACT.json`

## 1. Scope and truth status

This document defines the required quadrupedal rig. It is not evidence that a rig exists. No production rig, reusable animation clip set, or visual approval is currently present. The validator must fail closed until each referenced artifact exists and is reviewed.

The character remains a pink piglet with four legs. Front legs are not arms, and hooves are not hands or feet. No costume may change the anatomy or introduce human limbs.

## 2. Required hierarchy

```text
root
└── pelvis
    ├── chest
    │   ├── neck
    │   │   └── head
    │   │       └── face controls
    │   ├── front_leg_left
    │   │   └── upper → lower → hoof
    │   └── front_leg_right
    │       └── upper → lower → hoof
    ├── rear_leg_left
    │   └── upper → lower → hoof
    ├── rear_leg_right
    │   └── upper → lower → hoof
    └── tail.01 → tail.02 → tail.03
```

All hierarchy names are canonical and are listed in the character contract. A rig may add implementation-specific deform bones, but it may not omit or rename the required controls.

## 3. Controls

| Control ID | Part | Type | Contract |
|---|---|---|---|
| `rig-root` | Root | Transform | Global placement; no anatomy changes |
| `rig-pelvis` | Pelvis | Rotation + position | Weight shift and sit/stretch base |
| `rig-chest` | Chest | Rotation + position | Breathing and body follow-through |
| `rig-neck` | Neck | Rotation | Head lead and settle |
| `rig-head` | Head | Rotation + position | Turns, tilts, nods |
| `rig-front-leg-left` | Left front leg | Rotation | Quadrupedal gait and prop interaction |
| `rig-front-leg-right` | Right front leg | Rotation | Quadrupedal gait and prop interaction |
| `rig-rear-leg-left` | Left rear leg | Rotation | Walk, trot, sit, jump landing |
| `rig-rear-leg-right` | Right rear leg | Rotation | Walk, trot, sit, jump landing |
| `rig-hoof-front-left` | Left front hoof | Rotation | Ground contact and clearance |
| `rig-hoof-front-right` | Right front hoof | Rotation | Ground contact and clearance |
| `rig-hoof-rear-left` | Left rear hoof | Rotation | Ground contact and clearance |
| `rig-hoof-rear-right` | Right rear hoof | Rotation | Ground contact and clearance |
| `rig-tail-01` / `02` / `03` | Tail chain | Rotation + bend | Wag, curl and follow-through |
| `rig-ear-left` / `right` | Ears | Rotation + position | Twitch, perk, droop |
| `rig-eye-left` / `right` | Eyes | Rotation + position | Look direction |
| `rig-eyelid-left` / `right` | Eyelids | Scale + position | Blink, wink, sleep |
| `rig-eyebrow-left` / `right` | Brows | Rotation + position | Expression emphasis |
| `rig-mouth` | Mouth | Shape + position | Smile, frown, speaking shapes |
| `rig-snout` | Snout | Rotation + position | Snout and nostril movement |
| `rig-headphones` | Headphones | Rotation + position | Accessory follow and adjustment |
| `rig-prop-primary` / `secondary` | Prop anchors | Transform | Costume-specific prop interaction |

## 4. Anatomical landmarks and attachment anchors

Every scene and rig manifest must declare the contract landmarks: snout tip, both eyes, both ear bases, neck, chest, pelvis, both front shoulders and hooves, both rear hips and hooves, tail root and tail tip. Required anchors are the four hooves, headphones, two prop anchors, costume body, and costume head.

## 5. Garment clearance and prop interaction

- Garments must remain outside the deformation envelope of the neck, chest, pelvis, all four limb chains, and tail root.
- Front-leg garments must preserve a visible hoof and a full front-leg range of motion. No sleeve, glove, hand, or finger silhouette is permitted.
- Rear-leg garments must preserve four-point ground contact and must not merge the rear legs into a bipedal stance.
- Headwear and headphones must clear both ears, eyes, eyelids, snout, and facial controls through the full expression range.
- Props attach only to declared anchors. A prop may be held or worn by a front hoof, but the image and metadata must never call it a hand-held object or add a human hand.
- Props must not intersect the face, hooves, ground plane, garment clearance envelope, or another prop at any approved pose.
- Prop interaction must include a neutral pose and a reduced-motion fallback; missing either keeps the costume blocked.

## 6. Permitted movement coverage

The contract permits idle, breathing, blink, ear twitch, tail wag, walk, trot, jump, dance, sit, sleep, stretch, expression transition, and prop interaction. Each production scene must declare pose coverage, movement coverage, and reduced-motion coverage. Empty arrays are not coverage.

## 7. Data and validation requirements

Rig JSON must contain the canonical character identifier, reference version and SHA-256, the required bone hierarchy, attachment anchors, anatomical landmarks, garment-clearance constraints, prop constraints, and non-empty animation tracks. The manifest must retain source artwork and runtime derivative provenance.

## 8. Approval status

| Element | Status |
|---|---|
| Rig specification | **Specified; implementation blocked** |
| Layered character artwork | **Unavailable** |
| Rig implementation | **Pending** |
| Animation clips | **Pending** |
| Visual review | **Pending** |
| Contact sheets | **Pending; no canonical sheets present** |
