# Animation Quality Assurance Specification

**Status:** Phase 17 — Automated Animation Validation  
**Branch:** main  
**Repository:** smokydastona/MISSASI

## 1. Overview

Automated checks for animation quality. Automated image differences cannot determine whether character acting is genuinely expressive — visual review is mandatory.

## 2. Automated Checks

| Check ID | Check | Description | Severity |
|----------|-------|-------------|----------|
| qa-duplicate-frames | Exact decoded duplicate frames | No two frames in a sequence are pixel-identical | Error |
| qa-near-duplicate | Near-duplicate frames | Frames that differ only trivially | Warning |
| qa-subject-movement | Subject-region movement | Subject actually moves between key frames | Error |
| qa-frame-alignment | Frame alignment | All frames aligned to common anchor | Error |
| qa-proportions | Inconsistent proportions | Character proportions consistent across frames | Error |
| qa-missing-frames | Missing frames | All declared frames exist | Error |
| qa-dimensions | Incorrect dimensions | All frames match declared dimensions | Error |
| qa-transparent-edge | Transparent-edge contamination | No color bleeding into transparent areas | Error |
| qa-timing | Invalid timing | Timing values valid and consistent | Error |
| qa-loop-transition | Broken loop transitions | Loop end matches loop start smoothly | Warning |
| qa-flashing | Excessive flashing | No strobe/flash patterns that could trigger seizures | Error |
| qa-broken-references | Broken references | All frame paths and rig references resolve | Error |
| qa-rigging-defects | Rigging defects | Rig bones and controls valid | Error |
| qa-atlas-bleeding | Atlas bleeding | No sprite atlas edge bleeding | Error |
| qa-missing-costumes | Missing costumes | All required costumes have artwork | Warning |
| qa-reduced-motion | Missing reduced-motion alternatives | Every animation has reduced-motion variant | Warning |

## 3. Output Formats

- Contact sheets (PNG grid of all frames in a sequence)
- Animated previews (WebM or GIF for inspection)
- Frame-difference visualizations (side-by-side diffs)
- Validation reports (JSON)
- Human review checklist

## 4. Frame Requirements

- Every full expression or action scene: at least 16 meaningful rendered frames
- No duplicate frames within authored animation sequences
- Intentional holds represented through timing metadata, not duplicated image files
- No meaningless frame changes merely to defeat duplicate detection

## 5. Approval Status

| Element | Status |
|---------|--------|
| QA spec | Draft (this document) |
| Validation tooling | Pending |
| Contact sheet generation | Pending |
| Visual review integration | Pending |
