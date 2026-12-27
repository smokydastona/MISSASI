# Release audit baseline

This file records the source tree used for the approved release-blocking audit.

- Branch: `implementation/commercial-infotainment`
- Commit: `bb0d0230ceb315083d72621a7fe394f6c5b6d751`
- Working tree: clean before this baseline record
- Indexed files: 5931
- Tracked files: 2278

## Scope

The audit includes Python services and tests, Android modules, firmware, deployment and OS-image files, CI workflows, documentation, configuration, validation reports, generated artifacts, hidden files, vendored Godwit content, HMI assets, CAD/EDA files, research data, and package/build outputs.

## Evidence policy

Every finding must cite an affected file and line, identify observed versus inferred behavior, and reference the verification command or test that supports it. Generated validation reports are not authoritative unless their commit and dirty-tree state match this baseline.

## Release disposition at baseline

`NOT READY`. The repository contains unresolved vehicle disconnect/recovery defects, gateway and backup robustness defects, Android lifecycle and protocol defects, stale validation metadata, incomplete supply-chain evidence, unsigned or partial artifact risks, and unverified physical hardware acceptance.
