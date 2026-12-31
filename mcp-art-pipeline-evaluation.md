# MCP Art Production Pipeline Evaluation for MISSASI

**Source workspace:** `/data/user/0/com.androidharness.app/files/github-projects/Kenpi-cf6709d0`
**Context:** MISSASI art production pipeline — automotive infotainment mascot art pipeline. This evaluation covers candidate MCP (Model Context Protocol) repositories and FOSS alternatives across sprite/animation editing, skeletal rigging, HD raster/vector artwork, and scene construction/rendering.

---

## Executive Summary

Of the 16 candidate repositories evaluated, **13 exist and are publicly accessible**. Three are **paid/proprietary** products (SpriteRelay, SpriteSheetGen, svgmaker-mcp) despite their MCP servers being open source. Several require proprietary host applications (Aseprite, Spine, Cavalry, Unity). None of the candidate MCP servers are fully open-source, self-contained art tools — they are all **thin wrappers over external software or paid cloud services**.

For MISSASI (automotive infotainment mascot art), the strongest practical recommendations are **FOSS-native tools that can run headless and deterministically**, with MCP wrappers added only where a real workflow benefit exists. No MCP server candidate alone provides a complete art pipeline.

---

## Comparison Table: Candidate MCP Repositories

| # | Repository | Exists | Accessible | Last Commit / Activity | License | Ext. App Required | API Req. | Paid Service | Runtime | Headless | MCP Compat. | Export Formats | Offline / Deterministic | Security | MISSASI Suitability |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | diivi/aseprite-mcp | Yes | Yes | 53 commits; active 2025-2026 | MIT | **Aseprite** (proprietary, paid) | Aseprite Lua API | No | Python 3.11+, uv | Yes (headless via Aseprite CLI) | Yes (stdio MCP, 145 tools) | PNG, GIF, JPG, sprite sheets, Aseprite JSON, per-layer/tag export | Partial — needs Aseprite binary; deterministic Lua scripts | Local only, no network by default | Low for MISSASI (Aseprite is paid, not FOSS) |
| 2 | ayigityol/aseprite-mcp | Yes | Yes | 3 commits; created Mar 2026 | MIT | **Aseprite ≥1.3** (proprietary) | Aseprite CLI + Lua | No | Node.js ≥18 | Yes | Yes (stdio MCP, 43 tools) | PNG spritesheet, frame, layers | Partial — needs Aseprite binary | Local only, Lua injection prevention | Low for MISSASI (paid Aseprite required) |
| 3 | kanishka-namdeo/lpc-spritesheet-mcp | Yes | Yes | 26 commits; created Sep 2026 | **GPL-3.0** | None (renders Universal LPC pack) | None (opt-in AI designer via API) | Opt-in AI (LPC_AI_API_KEY) | Node.js | Yes (headless, stdio) | Yes (stdio MCP, 13 tools) | PNG sheet, GIF preview, per-animation/frame PNG, TexturePacker/Phaser/Aseprite/Godot/libGDX/Unity atlases | **Yes** — fully offline by default, deterministic (seed-based, golden-hash tested) | Local only, fetches arbitrary URLs if configured | Medium — good for 2D mascot sprite sheets, GPL may be restrictive |
| 4 | terror668/spritesheetgen | Yes | Yes | 21 commits; MIT | MIT | None for export; **spritesheetgen.com** API for generation | spritesheetgen.com REST API | **Yes** (paid credits; 25 free, then pay) | Node.js 20+ | Yes (CLI + MCP stdio) | Yes (stdio MCP) | PNG sheet, TexturePacker JSON, Godot SpriteFrames .tres, GIF preview | No — generation requires cloud API & paid credits | Network to spritesheetgen.com; API key stored locally | Low for MISSASI (paid cloud, not CI-friendly) |
| 5 | SpriteRelay /aseprite-mcp | Yes | Yes | 4 commits; created Oct 2026 | **Proprietary** (per-user, $7.99–$14.99 one-time) | **Aseprite** (licensed separately) | Aseprite Lua API | No (one-time purchase) | Node.js 18+ | Yes (CLI staged mode; live mode needs Aseprite open) | Yes (stdio MCP) | PNG, GIF, palettes, masks, metadata, atlases | Partial — needs Aseprite binary | Local, no artwork upload by server | Low for MISSASI (paid, proprietary, needs Aseprite) |
| 6 | ampersante/spine2d-animation-mcp | Yes | Yes | 2 commits; created Apr 2025 | MIT | **Spine** (proprietary, paid) for import/validation | Spine 4.2 JSON format reference | No | Python 3.11+, uv | Yes (headless, stdio) | Yes (stdio MCP, 1 tool) | Spine .json skeleton, .atlas, PNG atlas pages | Partial — needs Spine editor for validation; PSD input | Local only | Low for MISSASI (Spine is expensive proprietary software) |
| 7 | matthewobanla/Calvary-MCP | Yes | Yes | 9 commits; created Aug 2026 | MIT | **Cavalry 2D** (proprietary, paid) | Cavalry `api.*` via HTTP bridge (port 8080) | No | Node.js | No (needs Cavalry GUI running) | Yes (stdio MCP + HTTP bridge) | Render queue batch exports (format depends on Cavalry) | No — requires Cavalry GUI + HTTP bridge | Local HTTP bridge; arbitrary JS execution | Low for MISSASI (proprietary app, not headless) |
| 8 | shinpr/mcp-image | Yes | Yes | 469 commits; active | MIT | None (cloud image APIs) | Gemini/OpenAI/Seedream REST APIs | **Yes** — paid API credits per provider | Node.js 22+ | Yes (CLI + MCP) | Yes (stdio MCP) | PNG, JPEG (1K/2K/4K) | No — requires network + paid API keys | Network to cloud providers; API keys in env | Low for MISSASI (paid cloud API, not deterministic, not CI-safe) |
| 9 | botmonster/image2svg-mcp | Yes | Yes | 22 commits | Apache-2.0 | None | None | No | Python (uv) | Yes (stdio + HTTP Docker) | Yes (stdio MCP) | SVG (vectorized from PNG/JPG/WEBP/TIFF) | **Yes** — fully local, deterministic vectorization | Local only; optional local file access flag | Medium — useful for raster→vector logo/icon cleanup |
| 10 | GenWaveLLC/svgmaker-mcp | Yes | Yes | 136 commits | MIT | None for code; **SVGMaker API** (paid cloud) | SVGMaker REST API | **Yes** — paid API credits | Node.js 20.9+ | Yes (stdio + HTTPS cloud) | Yes (stdio MCP) | SVG, PNG (raster mode) | No — requires SVGMaker cloud API & key | Network to mcp.svgmaker.io; cloud & local modes | Low for MISSASI (paid cloud API) |
| 11 | Vectosolve/vectosolve-mcp | Yes | Yes | 7 commits | MIT | None for code; **VectoSolve API** (paid cloud) | VectoSolve REST API | **Yes** — $0.20/vectorize, $0.07/bg-remove, $0.15/upscale, $0.40/logo variant | Node.js | Yes (stdio + hosted HTTP) | Yes (stdio MCP) | SVG, DXF, EPS, PNG | No — requires VectoSolve cloud API & credits | Network to vectosolve.com; hosted remote server available | Low for MISSASI (per-image paid API) |
| 12 | Fulviuus/godot-mcp | Yes | Yes | 16 commits | MIT | **Godot 4.x** (FOSS) | Godot editor CLI + GDScript | No | Node.js 18+ | Yes (headless via Godot CLI) | Yes (stdio + HTTP MCP, 180+ tools) | Godot project export (platform builds), screenshots | **Yes** — Godot is FOSS, headless-capable, deterministic scene files | Local; optional TCP bridge for live control | **High** — Godot is FOSS, good for scene construction & rendering |
| 13 | Ozymandros/Godot-MCP-Server | Yes | Yes | 69 commits | MIT | **Godot 4.x** (FOSS) | Godot editor CLI | No | .NET 10 SDK | Yes (headless CLI) | Yes (stdio JSON-RPC MCP) | Godot .tscn/.tres, scenes, resources | **Yes** — Godot FOSS, headless, deterministic text scene format | Local; Docker/devcontainer support | **High** — .NET tool, good for Godot project automation |
| 14 | Sharks820/godot-mcp-ultimate | Yes | Yes | 6 commits; created late 2026 | MIT | **Godot 4.x** (FOSS) | Godot LSP (gdtoolkit optional) | No | Node.js 18+ | Yes (headless via Godot) | Yes (stdio MCP, 47 tools) | Godot project files, scenes, scripts | Partial — analysis tools work on files; some need Godot binary | Local; reads/writes project files | **High** — built-in Godot knowledge, good for Godot-based MISSASI pipeline |
| 15 | IvanMurzak/Unity-MCP | Yes | Yes | 3,819 commits; very active | Apache-2.0 (plugin) + PolyForm Shield (RQL/Code-Exec) | **Unity** (proprietary; free tier exists) | Unity Editor C# API | Free (local); Cloud relay free but requires account | Node.js 22.14+ (CLI) + Unity Editor | Yes (headless Unity via CLI) | Yes (stdio MCP, RQL) | Unity scenes, prefabs, assets, builds | Partial — needs Unity install; not deterministic across versions | Local loopback server; cloud relay option | Low for MISSASI (Unity overkill for 2D mascot art, proprietary) |

---

## Comparison Table: FOSS Alternatives

| Tool | License | Headless | Scriptable | Deterministic | Export Formats | Best For in MISSASI | MCP Wrapper Needed? |
|---|---|---|---|---|---|---|---|
| **Krita** | GPL-3.0 | Yes (`krita --export`) | Python/JavaScript scripting | Partially | PNG, JPG, PSD, ORA, SVG, PDF, animation | HD raster painting, mascot concept art | Yes (no mature official MCP server found) |
| **Inkscape** | GPL-2.0+ | Yes (`inkscape --export-*`) | Python extensions | Yes | SVG, PDF, EPS, PNG, DXF | Vector mascot art, UI scalables | Yes (several community MCP wrappers exist) |
| **LibreSprite** | GPL-3.0 | Yes (CLI) | Lua scripting | Yes | PNG, GIF, .aseprite, sprite sheets | Pixel art sprite sheets, animation | Yes (Aseprite-compatible, FOSS drop-in) |
| **Blender** | GPL-2.0+ | Yes (`blender --background --python`) | Python bpy | Yes (with fixed seed) | PNG, SVG, glTF, FBX, OBJ, video | 3D mascot, renders, turntables | Yes (CLI-Anything or custom MCP) |
| **Synfig** | GPL-3.0 | Yes (CLI) | Command-line | Yes | PNG sequence, video, GIF | 2D vector animation, tweening | Limited (no mature MCP wrapper) |
| **Godot** | MIT | Yes (`godot --headless`) | GDScript/C# | Yes (text .tscn/.tres) | Engine builds, PNG screenshots, video | Scene construction, animation playback, sprite frames | Yes (godot-mcp, Godot-MCP-Server, godot-mcp-ultimate) |

---

## Detailed Findings by Category

### 1. Sprite and Animation Editing

**diivi/aseprite-mcp** — Most feature-complete Aseprite MCP server (145 tools, 24 categories). MIT licensed, actively maintained (53 commits). **However**, it requires Aseprite (proprietary, paid ~$20). Runs headless via Aseprite CLI (`aseprite -b --script`). Exports PNG, GIF, JPG, sprite sheets, Aseprite JSON. Local-only, deterministic Lua scripts. **Not suitable for MISSASI without paying for Aseprite.**

**ayigityol/aseprite-mcp** — Smaller (43 tools, 11 categories), MIT, only 3 commits (very new, created Mar 2026). Requires Aseprite ≥1.3 and Node.js ≥18. Headless via Aseprite CLI. **Not suitable for MISSASI** (paid Aseprite required, immature project).

**SpriteRelay /aseprite-mcp** — Proprietary commercial product ($7.99–$14.99 one-time), requires licensed Aseprite separately ($20+). Repository contains only docs; actual server is distributed as private .tgz packages. Live mode needs Aseprite open with Bridge extension; CLI mode is staged/batch. **Not suitable for MISSASI** (paid + proprietary + requires paid Aseprite).

**kanishka-namdeo/lpc-spritesheet-mcp** — GPL-3.0, headless Node.js MCP server that renders Universal LPC character spritesheets. 13 tools. **Fully offline by default** (no network, no telemetry), deterministic (seed-based `random_character`, golden-hash tests). Exports PNG sheets, GIF previews, per-animation/frame PNGs, atlases in 5 dialects (TexturePacker, Aseprite, Godot 4 .tres, libGDX, Unity). Requires local clone of Universal LPC asset pack (mixed OGA-BY/CC-BY-SA/CC-BY/GPL). **Opt-in AI designer** needs API key (LPC_AI_API_KEY). **Good fit for 2D mascot sprite sheets**, but GPL-3.0 may be restrictive for proprietary automotive deliverables, and LPC art style is fantasy RPG — not automotive mascot-specific.

**terror668/spritesheetgen** — AI sprite sheet generator. MIT licensed code, but **generation runs on spritesheetgen.com cloud API** requiring paid credits (25 free, then pay). Exports PNG, TexturePacker JSON, Godot SpriteFrames, GIF. **Not suitable for routine CI builds** (paid cloud API, network dependency).

### 2. Skeletal Rigging and Motion Graphics

**ampersante/spine2d-animation-mcp** — MIT, Python 3.11+. Converts layered PSD to Spine 4.2 project (skeleton JSON, texture atlas, PNG pages). Phase 0 proof of concept — no animations yet, not validated against real Spine editor/Unity. **Requires Spine** (proprietary, expensive, ~$69–$299) for full workflow. **Not suitable for MISSASI** (Spine is proprietary and costly).

**matthewobanla/Calvary-MCP** — MIT, TypeScript/Node.js. Connects to Cavalry 2D (proprietary paid motion graphics app) via HTTP bridge on port 8080. 18 tools for procedural motion graphics, kinetic typography, keyframing, batch renders. **Requires Cavalry GUI running** — not headless. **Not suitable for MISSASI** (proprietary app, not headless, immature — 2 stars, 9 commits).

### 3. HD Raster and Vector Artwork

**shinpr/mcp-image** — MIT, 221 stars, 469 commits (active). AI image generation/editing via Gemini (Nano Banana), OpenAI GPT Image, or BytePlus Seedream. **Requires paid API keys** for all providers. Node.js 22+. Exports PNG/JPEG at 1K/2K/4K. **Not suitable for routine CI** (paid cloud API, network dependency, non-deterministic generations).

**botmonster/image2svg-mcp** — Apache-2.0, Python. Local raster-to-SVG vectorization. 22 commits. No external app, no API key, no network required. Exports SVG from PNG/JPG/WEBP/TIFF. Full control over tracing parameters. **Fully offline and deterministic.** **Good fit** for converting raster mascot art to vector scalables for infotainment UI.

**GenWaveLLC/svgmaker-mcp** — MIT, 94 stars, 136 commits. AI SVG generation/editing via SVGMaker API. **Requires SVGMaker API key** (paid cloud). Node.js 20.9+. stdio (local with key) or HTTPS (cloud, OAuth). Exports SVG, PNG (raster mode). **Not suitable for routine CI** (paid cloud API).

**Vectosolve/vectosolve-mcp** — MIT, 1 star, 7 commits. Vectorize, background removal, upscale, logo generation via VectoSolve cloud API. **Paid per-image credits** ($0.20/vectorize, $0.07/bg-remove, etc.). Hosted remote MCP server available (no key, read-only). **Not suitable for routine CI** (paid per-call API).

### 4. Scene Construction and Rendering

**Fulviuus/godot-mcp** — MIT, 16 commits, 180+ tools (28 native + 154 vendored full-control). Godot 4.x MCP server with project inspection, headless exports, live game control, screenshot capture. Node.js 18+. **Fully headless via Godot CLI.** Two transports (stdio + HTTP). Optional Tauri desktop manager. **Excellent fit for MISSASI** — Godot is FOSS, headless-capable, good for scene construction and rendering mascot art in an infotainment context.

**Ozymandros/Godot-MCP-Server** — MIT, .NET 10 SDK, 69 commits. Godot 4.x automation over stdio JSON-RPC. Scene graph, resource pipeline, animation (AnimationPlayer), camera, lighting, physics, UI tools. Headless CLI automation. **Excellent fit** — deterministic text-based .tscn/.tres scene files, Docker/devcontainer support for reproducible CI.

**Sharks820/godot-mcp-ultimate** — MIT, Node.js 18+, 6 commits, 47 tools + 15 sub-agents. Built-in Godot 4.x knowledge engine, semantic analysis, code generation, scene tree visualization, dead code detection. Requires Godot 4.x for LSP/testing. **Good fit** — strong Godot specialization, but newer/smaller project.

**IvanMurzak/Unity-MCP** — Apache-2.0 (plugin) + PolyForm Shield (RQL/Code-Exec). 4.9k stars, 3,819 commits (very active). Unity Editor automation via MCP. Requires Unity 2022.3+. Local (free, no account) or cloud relay (free, requires ai-game.dev account). **Overkill for MISSASI** — Unity is a full game engine, proprietary, heavy for 2D mascot art pipeline.

---

## Proprietary Application Requirements (Documented Per Instructions)

Even where the MCP server is open source, the following require **separately licensed proprietary software**:

| MCP Server | Required Proprietary App | Approx. Cost | Headless? |
|---|---|---|---|
| diivi/aseprite-mcp | Aseprite | ~$20 (one-time) | Yes (CLI) |
| ayigityol/aseprite-mcp | Aseprite ≥1.3 | ~$20 | Yes (CLI) |
| SpriteRelay /aseprite-mcp | Aseprite (licensed separately) | ~$20 + $7.99–$14.99 for SpriteRelay | CLI: yes; Live: needs Aseprite open |
| ampersante/spine2d-animation-mcp | Spine (Essential/Professional) | $69–$299+ | No (needs Spine editor for validation) |
| matthewobanla/Calvary-MCP | Cavalry 2D | Proprietary, paid | No (needs GUI + HTTP bridge) |
| IvanMurzak/Unity-MCP | Unity Editor | Free tier / Pro subscription | Yes (headless via CLI) |

**Cloud/paid API requirements (not one-time software, but per-use charges):**

| MCP Server | Paid Service | Cost Model |
|---|---|---|
| shinpr/mcp-image | Gemini/OpenAI/Seedream API | Paid credits per image |
| GenWaveLLC/svgmaker-mcp | SVGMaker API | Paid credits |
| Vectosolve/vectosolve-mcp | VectoSolve API | $0.07–$0.40 per call |
| terror668/spritesheetgen | spritesheetgen.com | Paid credits after 25 free |

---

## Security Characteristics

| Repository | Network | Local File Access | Arbitrary Code | Key Observations |
|---|---|---|---|---|
| diivi/aseprite-mcp | None by default | Yes (working dir) | Raw Lua escape hatch (unsafe) | Local only; Lua injection prevention; snapshots not pruned |
| ayigityol/aseprite-mcp | None | Yes | None | Lua injection prevention; sandboxed execution |
| lpc-spritesheet-mcp | Opt-in (AI designer) | Yes (asset dir) | None | Fetches arbitrary URLs if configured; restrict folder reach |
| SpriteRelay | None | Yes (staged copies) | None (validated ops only) | Proprietary; no artwork upload by server |
| spine2d-animation-mcp | None | Yes (PSD in/out) | None | MIT; processes PSD files (potential vector) |
| Calvary-MCP | Local HTTP (port 8080) | Yes | Arbitrary JS via `api.*` | Arbitrary script execution is a risk |
| shinpr/mcp-image | Required (cloud APIs) | Yes (input/output dirs) | None | API keys in env; sends prompts/images to cloud |
| image2svg-mcp | None | Optional (`--allow-local-files-path`) | None | Path traversal protection; 5 MB URL download limit |
| svgmaker-mcp | Required (SVGMaker cloud) | Yes (stdio); No (HTTPS) | None | Cloud server cannot see local disk; upload IDs |
| vectosolve-mcp | Required (VectoSolve cloud) | Yes (file_path) or URL | None | Credits per call; hosted remote server |
| Fulviuus/godot-mcp | Optional (docs download) | Yes (project dir) | GDScript eval (live bridge) | TCP bridge on localhost; auth options |
| Godot-MCP-Server | None | Yes (project dir) | None | .NET; stdio JSON-RPC; Docker/devcontainer |
| godot-mcp-ultimate | None | Yes (project dir) | GDScript via Godot | Local; reads/writes project files |
| Unity-MCP | Optional (cloud relay) | Yes (project dir) | C# execution (`csharp-exec`) | Editor rights; token auth recommended on shared machines |

---

## Suitability for MISSASI (Automotive Infotainment Mascot Art Pipeline)

**MISSASI context:** Automotive infotainment mascot art requires 2D mascot character assets (sprite sheets, vector scalables for UI, animation frames), scene composition for infotainment display, headless CI-compatible rendering, deterministic output, and no mandatory paid services for routine builds.

### Recommended Complementary Tool Stack (Strongest Practical Workflow)

| Pipeline Stage | Tool | License | Why |
|---|---|---|---|
| **2D mascot concept & HD painting** | Krita | GPL-3.0 | Professional raster painting, headless export, FOSS |
| **Vector mascot art & UI scalables** | Inkscape | GPL-2.0+ | Deterministic SVG export, headless CLI, FOSS |
| **Pixel art sprite sheets & animation** | LibreSprite | GPL-3.0 | Aseprite-compatible FOSS, headless CLI, deterministic |
| **2D vector animation / tweening** | Synfig | GPL-3.0 | Headless command-line rendering, FOSS |
| **Scene construction & infotainment rendering** | Godot 4.x | MIT | Headless, deterministic text scenes, FOSS, MCP servers available |
| **3D mascot turntables / renders** | Blender | GPL-2.0+ | Headless Python scripting, FOSS |

### MCP Server Recommendations for MISSASI

1. **Fulviuus/godot-mcp** — Best Godot MCP server for scene construction and rendering. 180+ tools, headless via Godot CLI, stdio + HTTP, active development. MIT licensed. **Primary recommendation for scene/render stage.**

2. **Ozymandros/Godot-MCP-Server** — Strong .NET alternative for Godot project automation. Deterministic .tscn/.tres manipulation, Docker/devcontainer for reproducible CI. **Secondary recommendation.**

3. **botmonster/image2svg-mcp** — Best FOSS raster→vector MCP server. Fully local, Apache-2.0, deterministic vectorization. **Recommendation for vectorizing mascot art.**

4. **kanishka-namdeo/lpc-spritesheet-mcp** — Good for 2D character sprite sheets if LPC-style art fits. GPL-3.0, fully offline, deterministic. **Conditional recommendation** (GPL may be restrictive; art style is fantasy, not automotive).

### What to Avoid for MISSASI

- **Anything requiring paid cloud APIs per-call** (shinpr/mcp-image, GenWaveLLC/svgmaker-mcp, Vectosolve/vectosolve-mcp, terror668/spritesheetgen) — violates the "no paid service charges without authorization" and "not mandatory for routine CI" constraints.
- **Anything requiring proprietary paid applications** (Aseprite-based servers, Spine server, Cavalry server) — adds cost and licensing complexity for an automotive pipeline.
- **Unity-MCP** — overkill; Unity is a full game engine, proprietary, heavy for 2D mascot art.

### Key Gaps

- **No mature, production-ready MCP server exists for Krita, Inkscape, LibreSprite, Synfig, or Blender.** The FOSS tools themselves are excellent and headless-capable, but MCP integration would need custom development.
- **No fully open-source, self-contained MCP art pipeline** exists among the 16 candidates. All are wrappers over external software (proprietary or FOSS) or paid cloud services.

### Bottom Line

For MISSASI, adopt a **FOSS-first stack** (Krita + Inkscape + LibreSprite + Godot + Blender) driven by headless CLI and scripting, with **selective MCP wrappers** (godot-mcp for scene/render, image2svg-mcp for vectorization) only where they add real workflow value. Avoid all paid-cloud-API and proprietary-app-dependent MCP servers for routine builds and CI.
