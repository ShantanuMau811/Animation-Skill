# Animation-Skill — Professional Video Creation Toolchain

**Script → storyboard → animated film → QC'd MP4**, built around a tested 2.5D
animation studio, a frame-accurate motion-graphics engine, and lazy optional
modules (Remotion, FFmpeg, Whisper, Earshot, Openverse, Video Shotcraft) — all
designed to run well on a CPU-only machine (reference profile: Intel i5-7200U,
16 GB RAM, no GPU).

Your narration is always supplied by you (e.g. an ElevenLabs recording). The
picture follows the voice; captions are aligned audio-first and QA-checked
before anything renders.

## Quickstart

```bash
pip install -r requirements.txt          # core: numpy, Pillow, Playwright, FFmpeg fallback
python3 animation.py toolchain           # what's present (FFmpeg, Remotion, Whisper, Earshot…)

mkdir -p projects/my-film
# 1. put script.txt + your narration recording in projects/my-film/
python3 animation.py analyze projects/my-film RECORDING.mp3
python3 animation.py captions projects/my-film          # timed captions + sync QA
python3 animation.py manifest projects/my-film          # scene-by-scene asset plan
python3 animation.py storyboard projects/my-film        # boards to approve (write story.js first)
python3 animation.py render projects/my-film            # doctor preflight → shots → auto-QC → final.mp4
```

Every `animation.py` command is a thin, pass-through alias for the scripts in
`scripts/` (run `python3 animation.py --help`). Motion-graphics cards render via
`node remotion/render.mjs` (concurrency 1 by default); final assembly and
verification via `scripts/media_ffmpeg.py`.

## What's inside

| Layer | Where | What |
|---|---|---|
| Studio engine | `engine/` | Three.js + Canvas 2D puppet studio (`play.js`), character rig, props/sets, film bars & burned-in captions |
| Motion graphics | `engine/motion.js`, `remotion/` | Canvas components (kinetic type, counters, charts, HUD, particles, glitch…) and frame-accurate Remotion compositions |
| Pipeline CLI | `scripts/` | Voice analysis, audio-first captions (`audiocore`), asset manifest, storyboard, timeline/doctor gates, render, QC, thumbnails |
| Toolchain adapters | `scripts/media_ffmpeg.py`, `whisper_tools.py`, `earshot_tools.py`, `openverse.py`, `toolchain_doctor.py` | Lazy, independently testable integrations — nothing heavy downloads or imports unless invoked |
| Skill & direction | `SKILL.md`, `references/` | Agent workflow, engine reference, visual catalogue, style and Shotcraft direction notes |
| Showcase projects | `projects/` | Finished films and proof projects (see below) |

Full map, licenses and benchmarks: [`docs/reports/TOOLCHAIN_REPORT.md`](docs/reports/TOOLCHAIN_REPORT.md).
System design: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Showcase

- `projects/crypluv_vip_ban_story/` — complete 70.9 s cinematic short (28 shots, supplied VO, QA'd captions, thumbnails, `QA_REPORT.md`)
- `projects/toolchain_test_crypluv/` — full toolchain proof film: Remotion title → Crypluv studio segment → Remotion stats card, Earshot transitions, FFmpeg assembly
- `projects/motion_demo/` — 10 s motion-graphics engine demo (kinetic type, counter, chart, HUD, glitch, SFX markers)
- `projects/asset_test_unfamiliar/` — autonomous asset generation on subjects that didn't exist in the repo (octopus engineer, glass dome, submarine…)
- `projects/module_tests/upgrade_pipeline/` — 33.9 s end-to-end upgrade test film (Hinglish script → router → per-module renders, beat-snapped cuts, burned captions); see `docs/reports/UPGRADE_MATRIX.md`. Sibling folders hold the Blender-fallback and Shotcraft recipe tests.

## Quality gates (nothing renders ungated)

`doctor.py --preflight` → `timeline.py` drift report → caption sync QA
(`sync_report.json`) → storyboard approval → render → `qc.py` on the exported
MP4 (streams, black/frozen frames, mux lag, caption sync on extracted audio).
Regression suites: `python3 -m unittest tests.test_sync tests.toolchain_test`
and `node tests/motion_test.js` (also in CI: `.github/workflows/tests.yml`).

## Performance posture

Low-concurrency by default (Remotion concurrency 1, FFmpeg `-threads 2`, preview
scale 0.5), per-project asset/shot caching, lazy optional dependencies
(`requirements-toolchain.txt`), and no model downloads without explicit opt-in.

## Repository layout

```
Animation-Skill/
├── README.md                  ← you are here
├── SKILL.md                   ← agent skill entry + production workflow
├── animation.py               ← single CLI entry point (all pipeline commands)
├── requirements.txt           ← core Python deps
├── requirements-toolchain.txt ← optional: faster-whisper, Earshot (git)
├── engine/                    ← studio runtime (play.js, rig.js, props.js, world.js, motion.js)
├── remotion/                  ← Remotion compositions + programmatic renderer
├── scripts/                   ← pipeline stages + toolchain adapters
├── references/                ← engine/style/Shotcraft docs + visual catalogue
├── assets/  sfx/  vendor/     ← artwork, recorded sound library, three.js + font
├── projects/                  ← one folder per film/proof project (never overwritten)
├── tests/                     ← sync, toolchain and motion-engine suites
├── docs/                      ← ARCHITECTURE.md + reports/ (audits, toolchain, sync)
└── ERROR_LOG.md / FIX_HISTORY.md  ← living logs (doctor.py appends here)
```

Notes on stability: `engine/`, `scripts/` and the `/engine` + `/project` URL
space served by `scripts/common.py` are runtime contracts — existing projects
and tests depend on them, so they stay put while docs/reports/CI layer around.

No root license file yet; per-module licenses (Remotion, Whisper/MIT, Earshot/MIT,
Openverse/MIT, Shotcraft/Apache-2.0, FFmpeg per-build) are tabulated in
`docs/reports/TOOLCHAIN_REPORT.md`.
