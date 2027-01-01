# MISSASI artwork and animation tool capability matrix

Audit date: 2027-01-01

| Tool | Availability | Version | License | Credentials/dependencies | Supported output | Demonstrated capability | Known limitation | Production suitability |
|---|---|---|---|---|---|---|---|---|
| Image generation | Available in the agent toolchain | Model-selected runtime, version not reported | Tool/service terms apply | None reported for the generated candidate | PNG | Produced one 1024×1536 RGBA pink-piglet candidate with floppy ears and oversized headphones | Version/model identity and full transparency provenance are not exposed; no editable layer source | Provisional reference and runtime derivative only |
| Reference-image conditioning | Available for candidate requests | Not reported | Tool/service terms apply | Image prompt context | PNG | A prior candidate was generated from the canonical palette and identity brief | No negative-space/character consistency benchmark | Suitable for review candidates, not final approval |
| Repository PNG pipeline | Available | Python 3.12 standard library | Repository license / original work | zlib, struct | RGBA PNG | Generated 2048×3072 master, 512×768 runtime, and vertical-slice frame sequences | Nearest-neighbor derivative scaling and frame transforms; no editable bones or paint layers | Suitable for reproducible runtime exports |
| Krita | Unavailable | Not installed | GPL-3.0 | Missing executable | ORA, PNG, PSD | Not demonstrated | Cannot perform artist cleanup or layer painting | Not available now |
| Inkscape | Unavailable | Not installed | GPL-3.0 | Missing executable | SVG | Not demonstrated | No vector finishing or logo redraw | Not available now |
| Blender | Unavailable | Not installed | GPL-3.0 | Missing executable | PNG, WebM, glTF | Not demonstrated | No Grease Pencil or skeletal production | Not available now |
| Aseprite | Unavailable | Not installed | Source/distribution terms vary | Missing executable | Aseprite, PNG, sheets | Not demonstrated | No sprite editing or pixel/frame workflow | Not available now |
| FFmpeg | Unavailable | Not installed | LGPL/GPL variants by build | Missing executable | Video, extracted frames | Not demonstrated | No cinematic encoding or frame extraction | Not available now |
| Spine/Synfig/OpenToonz/Godot | Unavailable | Not inventoried | Tool-specific | Missing tools/dependencies | Tool-specific | Not demonstrated | No rig or production playback demonstrated | Not available now |
| Browser screenshot tooling | Available | Playwright 1.55.0 in simulator dependencies | Apache-2.0 | Browser install may be required | PNG screenshots | Used only for subsequent UI verification, not yet for final visual approval | Actual browser availability and current screenshot baselines remain to be verified | Suitable for deterministic visual regression |

## Selection

The first reproducible pipeline uses the available image-generation candidate plus a standard-library PNG derivative pipeline. It is not a human-approved master, not a functional skeletal rig, and not a claim that the candidate has premium-family-feature finished quality. No paid service or runtime MCP dependency was introduced.
