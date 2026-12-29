# Release audit baseline

This file records the source tree used for the approved release-blocking audit.

- Branch: `main`
- Commit: `171e5f7176fe87cbb093143dbcf0667e2ea0c631` — "Complete MISSASI path migration and harden API limits"
- Working tree: clean before this baseline record
- Tracked files: 2270

## Scope

The audit includes Python services and tests, Android modules, firmware, deployment and OS-image files, CI workflows, documentation, configuration, validation reports, generated artifacts, hidden files, vendored Godwit content, HMI assets, CAD/EDA files, research data, and package/build outputs.

## Evidence policy

Every finding must cite an affected file and line, identify observed versus inferred behavior, and reference the verification command or test that supports it. Generated validation reports are not authoritative unless their commit and dirty-tree state match this baseline.

## Release disposition at baseline

`NOT READY`. The repository contains unresolved camera protocol discovery (GATE A/B/C all blocked), unsigned or partial artifact risks, stale validation metadata, incomplete supply-chain evidence, no physical hardware acceptance (E0), gateway test modules blocked by `cryptography` ABI mismatch in this environment, and unverified Android physical-device acceptance.
