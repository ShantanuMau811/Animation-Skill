# Upgrade integration matrix (2026-12-30)

Seven optional modules were audited (license, dependencies, compatibility)
and integrated as **independent adapters** behind `scripts/scene_router.py`.
The existing Remotion/FFmpeg studio pipeline is untouched and remains the
default; the router picks a module per script line only when the line's
content calls for it. A module is marked integrated only after it produced
a real 1080×1920 visual in this sandbox (evidence paths below).

| # | Module | Upstream (license) | Adapter | Native status in sandbox | Fallback when unavailable | Visual evidence | Status |
|---|--------|--------------------|---------|--------------------------|---------------------------|-----------------|--------|
| 1 | Librosa (audio analysis / beat sync) | librosa/librosa (ISC) | `scripts/librosa_tools.py` | `librosa 0.11.0` installed in venv; analyzed the 83.148s Crypluv voice (123.05 BPM, 170 beats) and the synth bed (99.38 BPM vs 100 target) | Fixed grid (`--bpm`) in router | `projects/module_tests/upgrade_pipeline/plan.json`, `pipeline_report.json` | **Integrated (native)** |
| 2 | Pixel FX | original procedural sprites (no upstream code) | `scripts/pixel_fx_tools.py` | PIL + ffmpeg; coin sprite renders at 1080×1920 | n/a (self-contained) | film shot 6 (`contact_sheet.jpg`); module clip tested at 12 fps | **Integrated** |
| 3 | Manim | ManimCommunity/manim (MIT) | `scripts/manim_tools.py` (native 9:16 scene included) | **Blocked**: `pycairo` has no wheel and system Cairo/Pango are absent in the sandbox | PIL chart render (same storyboard beats), honestly labelled `backend` | film shot 2 (BALANCE chart → $0) | **Integrated (fallback)**; native needs system cairo/pango on the user machine |
| 4 | Video Shotcraft | Vincentwei1021/video-shotcraft (Apache-2.0) | `scripts/shotcraft_tools.py` recipe router → `engine/motion.js` MG via `render_motion.py` (method only, nothing vendored) | n/a (uses studio MG stack) | n/a | `projects/module_tests/shotcraft/page.html` (12s/300-frame render, `evidence/shotcraft_sheet.png`); film shots 1, 3 | **Integrated** |
| 5 | Lemo Opuscar styles | lemomo-ai/lemo-opuscar (code MIT; style prompts CC BY-NC 4.0 — **not vendored**) | `scripts/lemo_tools.py` — 6 original ffmpeg grade presets | ffmpeg `eq/hue/noise/vignette/unsharp` | No grade (router may pick none) | film shots 4 (hud_keynote), 6 (crt_broadcast) | **Integrated** |
| 6 | Blender MCP | ahujasid/mcp-for-blender (GPL-3.0 — **not vendored**, external subprocess pattern only) | `scripts/blender_mcp_tools.py` | **Blocked**: no Blender binary in sandbox | three.js engine story (same storyboard contract) | `projects/module_tests/blender_fallback/blender_fallback.png` | **Integrated (fallback)**; native needs a local Blender install |
| 7 | React Three Rapier (3D physics) | pmndrs/react-three-rapier (MIT) over @dimforge/rapier3d-compat (Apache-2.0) + three (MIT) | `scripts/rapier_tools.py` (framework-free three+Rapier, maps 1:1 to R3F) | three 0.188.0 + rapier3d-compat 0.21.0 (npm, `/tmp/rapier_test`), WASM physics rendered headless | PIL gravity sim (implemented; not exercised because native worked) | `evidence/rapier_sheet.png` (26 falling/piling rigid bodies) | **Integrated (native)** |
| — | Scene router | this studio | `scripts/scene_router.py` + `scripts/pipeline_test.py` | pure logic + Librosa snap | fixed 4.2s/line grid | `projects/module_tests/upgrade_pipeline/plan.json` | **Integrated** |

## Routing policy (per line, never forced)

- data explanation (chart/graph/compound/…) → **Manim**
- gaming/retro beats → **Pixel FX** (kind from keywords: coin/heart/gem/burst)
- money milestones & keyword hooks → **MG** (Shotcraft counter-burst / chart-live-moves / vertical-word-roll)
- physics verbs (falling/pile-up/rigid bodies) → **Rapier**; premium-3D keywords → **Blender** (fallback: engine sets)
- landscapes/travel → **3D engine sets**; character/phone/dialogue → **2D engine** (OTS / push-in recipes)
- mood keywords add a **Lemo grade**; Librosa beat grid snaps every cut when audio is supplied.

## Native install notes (user machine, i5-7200U-friendly)

```bash
pip install librosa                      # module 1 (ISC)
# module 3: Manim also needs system libraries, e.g. Debian/Ubuntu:
#   sudo apt install libcairo2-dev libpango1.0-dev pkg-config ffmpeg
#   pip install manim
npm i three @dimforge/rapier3d-compat    # module 7 (or set RAPIER_NODE_MODULES)
# module 6: install Blender from blender.org, then the upstream MCP addon
#           (GPL-3.0, kept external by design - see blender_mcp_tools.py)
```

All heavy renders run **sequentially** (one Chromium/ffmpeg at a time);
segments are cached by `pipeline_test.py` so a stopped run resumes.
Measured sandbox rates (2-core): MG frame-step ≈1.1 s/frame, engine
`window.frame` ≈1.0 s/frame, Rapier ≈0.5 s/frame, Pixel FX ≈0.3 s/frame,
Manim-fallback ≈0.01 s/frame. The i5-7200U target is the same class —
budget roughly 25–30 s of render per finished second for MG/3D shots and
use `--preview` storyboards before committing to full renders.
