# Master Skeletal and Facial Rig — Miss Sassy

**Status:** Phase 8 — Master Rigging  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

Reusable master character rig with controls for all major body parts, facial expressions, and costume accessories. Supports reusable animation clips and scene-specific animation tracks.

## 2. Rig Controls

| Control ID | Part | Type | Description |
|------------|------|------|-------------|
| rig-head | Head | Rotation + Position | Head turns, tilts, nods |
| rig-torso | Torso | Rotation + Position | Body squash/stretch, breathing |
| rig-arm-left | Front leg (left) | Rotation | Arm movement, gesturing |
| rig-arm-right | Front leg (right) | Rotation | Arm movement, gesturing |
| rig-leg-left | Rear leg (left) | Rotation | Walking, trotting, sitting |
| rig-leg-right | Rear leg (right) | Rotation | Walking, trotting, sitting |
| rig-ear-left | Left ear | Rotation + Position | Ear twitching, perking, drooping |
| rig-ear-right | Right ear | Rotation + Position | Ear twitching, perking, drooping |
| rig-tail | Tail | Rotation + Bend | Tail curling, wagging, movement |
| rig-eye-left | Left eye | Rotation + Position | Eye direction, looking around |
| rig-eye-right | Right eye | Rotation + Position | Eye direction, looking around |
| rig-eyelid-left | Left eyelid | Scale + Position | Blinking, winking, sleepy |
| rig-eyelid-right | Right eyelid | Scale + Position | Blinking, winking, sleepy |
| rig-eyebrow-left | Left eyebrow | Rotation + Position | Expression emphasis |
| rig-eyebrow-right | Right eyebrow | Rotation + Position | Expression emphasis |
| rig-mouth | Mouth | Shape + Position | Smiling, frowning, speaking shapes |
| rig-snout | Snout | Rotation + Position | Snout movement with head |
| rig-headphones | Headphones | Rotation + Position | Headphone movement with head |
| rig-costume-accessory | Costume accessory | Rotation + Position | Costume-specific props |

## 3. Required Animation Clips

| Clip ID | Name | Description | Frames (min) |
|---------|------|-------------|--------------|
| anim-blink | Blinking | Natural blink cycle | 8 |
| anim-breathing | Breathing | Gentle chest expansion | 12 |
| anim-look-around | Looking around | Eyes and head scan environment | 16 |
| anim-head-turn | Head turn | Left to right head rotation | 12 |
| anim-ear-twitch | Ear movement | Independent ear twitches | 8 |
| anim-tail-wag | Tail movement | Tail wagging | 10 |
| anim-walk | Walking | Four-legged walk cycle | 16 |
| anim-trot | Trotting | Faster trot with bounce | 16 |
| anim-jump | Jumping | Anticipation, jump, landing | 16 |
| anim-dance | Dancing | Body swaying, ear bouncing | 24 |
| anim-sit | Sitting | Lower to haunches, settle | 12 |
| anim-sleep | Sleeping | Eyes close, body relaxes | 16 |
| anim-stretch | Stretching | Full body stretch, yawn | 16 |
| anim-gesture | Gestures | Arm/leg gesturing | 12 |
| anim-expression-transition | Facial expression transitions | Morph between expressions | 12 |

## 4. Replacement Poses

Hand-drawn replacement poses used where skeletal deformation alone cannot produce convincing expressions or movement:
- Extreme expressions (surprise, laughter)
- Complex costume interactions
- Prop handling (camera, tools, instruments)
- Full-body extreme poses (jumping, dancing)

## 5. Facial Expression Rigging

Eyelids, eyebrows, mouth, and snout controlled independently for expression blending. Each expression from the character bible has a corresponding rig pose.

## 6. Costume Accessory Rigging

Each costume can have accessory-specific controls:
- DJ: Headphone adjustment, record scratching hand
- Explorer: Map holding, compass
- Mechanic: Tool holding, rag
- Photographer: Camera holding, shutter press
- Etc.

## 7. Data Format

Skeletal animation data exported as JSON with:
- Bone hierarchy
- Control parameters per frame
- Timeline and timing metadata
- Loop behavior
- Anchor points

## 8. Approval Status

| Element | Status |
|---------|--------|
| Rig specification | Draft (this document) |
| Rig implementation | Pending |
| Animation clips | Pending |
| Visual review | Pending |
