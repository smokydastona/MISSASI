# Animation Manifest Schema

**Status:** Draft schema; runtime artwork and rig completion is tracked separately
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

Each animation scene declares a complete manifest. The runtime automatically discovers available scenes — no hardcoding to four foundation animations.

## 2. Manifest Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| scene_id | string | Yes | Unique scene identifier |
| character_id | string | Yes | Character reference (e.g., "miss-sassy") |
| costume_id | string | Yes | Costume identifier |
| screen | string | Yes | Intended screen (home, media, camera, etc.) |
| event | string | Yes | Intended event (boot, wake, idle, warning, etc.) |
| frame_paths | array[string] | One source required | Ordered paths to actual rendered PNG frames; length must equal `frame_count` |
| rig_reference | string | One source required | Path to an existing, parseable rig with bones and animation tracks |
| dimensions | {w, h} | Yes | Frame dimensions in pixels |
| frame_count | integer | Yes | Number of frames |
| timing | {fps, duration_ms} | Yes | Timing information |
| loop | boolean | Yes | Loop behavior |
| anchor_points | {x, y} | Yes | Anchor point for placement |
| subject_region | {x, y, w, h} | Yes | Subject region for motion analysis |
| layer_order | array[string] | Yes | Layer composition order |
| dependencies | array[string] | No | Asset dependencies |
| reduced_motion_alternative | string | Yes | Reference to reduced-motion variant |
| source_provenance | string | Yes | Where the asset came from |
| licensing | string | Yes | License identifier |
| approval_status | string | Yes | Approval status (draft, approved, rejected) |
| resource_version | string | Yes | Version identifier |
| canonical_reference | object | Yes | Character ID, reference version and approved-master SHA-256 from `CHARACTER_CONTRACT.json` |
| anatomical_landmarks | array[string] | Yes | Complete quadrupedal landmark contract |
| attachment_anchors | array[string] | Yes | Hoof, facial, costume and prop attachment anchors |
| coverage | object | Yes | Non-empty pose, movement and reduced-motion coverage arrays |

At least one source must be present: a non-empty `frame_paths` list or a `rig_reference`. A production manifest also requires a valid rig reference. A declaration alone does not make a scene available. Frame files and rig files must exist, decode or parse, and match the declared timing and dimensions. The validator fails closed when the canonical contract, registered costume artwork, runtime derivatives, anatomical landmarks, attachment anchors, coverage, or runtime provenance are absent or inconsistent.

## 3. Example Manifest

```json
{
  "scene_id": "boot-cold-full",
  "character_id": "miss-sassy",
  "costume_id": "costume-signature-headphones",
  "screen": "boot",
  "event": "cold-boot",
  "frame_paths": ["generated/assets/animations/boot-cold-full/frame-00.png", ...],
  "dimensions": { "w": 1920, "h": 1080 },
  "frame_count": 48,
  "timing": { "fps": 24, "duration_ms": 2000 },
  "loop": false,
  "anchor_points": { "x": 960, "y": 540 },
  "subject_region": { "x": 700, "y": 300, "w": 520, "h": 600 },
  "layer_order": ["bg-environment", "character", "headphones", "fg-ui"],
  "reduced_motion_alternative": "boot-reduced-motion",
  "source_provenance": "MISSASI/assets/master/scenes/boot-cold-full/",
  "licensing": "MISSASI-original",
  "approval_status": "draft",
  "resource_version": "1.0.0"
}
```

## 4. Automatic Discovery and Validation

The generator scans `MISSASI/assets/manifests/` for all `*.json` scene manifests and builds an animation catalog. `ANIMATION_INDEX.json` must contain exactly the discovered scene IDs and count. `python MISSASI/tools/validate_animations.py` fails when a source or referenced asset is absent, invalid, or inconsistent. Missing draft artwork is an error, not a successful skipped check.

## 5. Approval Status

| Element | Status |
|---------|--------|
| Manifest schema | Draft (this document) |
| Manifest generator | Implemented for the simulator index |
| Asset integrity validation | Implemented; current artwork and rig references remain blocked |
| Visual review | Pending |
