# Animation Laboratory Overhaul Specification

**Status:** Phase 18 — Animation Laboratory Overhaul  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

Fully integrate the production asset pipeline into the existing GitHub Pages Animation Laboratory. Allow the project owner to inspect every available costume and animation from an ordinary browser.

## 2. Required Features

| Feature | Description |
|---------|-------------|
| Character wardrobe | Browse all costumes on Miss Sassy |
| Costume browser | Filter and select costumes |
| Scene browser | Browse all animation scenes |
| Pose gallery | View key poses per costume |
| Expression gallery | View all facial expressions |
| Skeletal preview | Preview rig (where runtime-compatible) |
| Frame-by-frame preview | Step through animation frames |
| Actual timed playback | Play animations at correct FPS |
| Timeline scrubbing | Drag through animation timeline |
| Playback speed | Adjustable playback speed |
| Onion skinning | See adjacent frames overlaid |
| Frame comparison | Compare two frames side by side |
| Subject-motion analysis | Highlight subject region movement |
| Scene transition testing | Test transitions between scenes |
| Theme comparison | Compare animations across themes |
| Lighting comparison | Compare lighting variations |
| Background selection | Change background environment |
| Reduced-motion preview | Preview reduced-motion variants |
| Asset provenance | View source and license info |
| Validation reports | View QA check results |
| Approval status | View approval state per asset |

## 3. Integration Points

- Reads manifests from `MISSASI/assets/manifests/`
- Loads frames from `MISSASI/assets/generated/spritesheets/`
- Uses themes from `MISSASI/ui/themes/builtin/`
- Displays validation reports from `MISSASI/tools/validation/`
- Runs in browser (GitHub Pages simulator)
- No external art-generation service required

## 4. Approval Status

| Element | Status |
|---------|--------|
| Lab spec | Draft (this document) |
| Implementation | Pending |
| Visual review | Pending |
