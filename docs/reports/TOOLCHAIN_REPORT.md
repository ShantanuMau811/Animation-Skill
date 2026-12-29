# Professional Video Production Toolchain — Integration Report

Animation-Skill now integrates Remotion, FFmpeg, Whisper, Earshot, Openverse and
Video Shotcraft as **independent, lazily-loaded modules** around the existing
tested studio/caption pipeline. Existing projects are untouched; the existing
caption synchronization and repair safeguards (`captions.py` + `audiocore.py`,
incl. `repair_spans`) remain authoritative. Narration is always user-supplied —
nothing in the toolchain generates replacement speech.

Status key: **VERIFIED** = runs in this repository with viewed/heard output ·
**ADAPTER** = code integrated and unit-tested, heavy/model part needs a one-time
opt-in fetch on the target machine (sandbox egress limits documented).

## Integration map (inspected upstream first)

| Module | Upstream | License | Key dependencies / compatibility | Our module | Status |
|---|---|---|---|---|---|
| Remotion | github.com/remotion-dev/remotion (v4.0.552 pinned) | Remotion License (free for individuals / ≤3-person orgs; company license beyond) | Node ≥16; React 18; needs a Chromium + FFmpeg for rendering | `remotion/` (compositions + `render.mjs`, concurrency=1, `REMOTION_CHROMIUM` reuse) | **VERIFIED** — both compositions rendered to MP4 here |
| FFmpeg | github.com/FFmpeg/FFmpeg (system binary; not vendored) | LGPL/GPL parts per build | system ffmpeg/ffprobe preferred; falls back to the `imageio-ffmpeg` wheel binary | `scripts/media_ffmpeg.py` (discovery, probe, presets, assembly, loudness, contact sheets); `render.py`/`qc.py` routed through it | **VERIFIED** — smoke, assembly, QC fallback all exercised |
| Whisper | github.com/openai/whisper (MIT) | MIT | Official package pulls **torch + triton (Linux x86_64)** — many GB, GPU-oriented. CPU path is **faster-whisper** (CTranslate2, int8), already used by `analyze_voice.py` | `scripts/whisper_tools.py` (faster-whisper first, openai-whisper supported if present, stub backend; **no model download without `--allow-download`**); `analyze_voice.py` gained `ANIMATION_WHISPER_MODEL` gate (default `small` unchanged) | **ADAPTER** — faster-whisper 1.2.1 imports here; model weights unreachable from this sandbox (HF TLS blocked), conversion proven via stub tests (6/6). One-time `--allow-download` on your machine |
| Earshot | github.com/Leonxlnx/earshot (v1.0.0) | MIT | Base: numpy/scipy/soundfile/soxr/numba, **CPU-only, no audio model, no network** for `make`. Listening models (CLAP/torch) are the opt-in `listen` extra — not installed | `scripts/earshot_tools.py` (CLI discovery, `make`, FFmpeg loudness check; never imported by the default pipeline) | **VERIFIED** — two sounds generated and used in the proof film. Install from git: PyPI name `earshot` is a different project |
| Openverse | github.com/WordPress/openverse (MIT monorepo; API in `api/`) | MIT (code); assets carry their own CC licenses | Public API `api.openverse.org` (anonymous rate limits apply) | `scripts/openverse.py` (`search` live or `--fixture`; registry sidecar per asset with license, license URL, source landing URL, attribution string; downloads default to cc0/by/by-sa only) | **VERIFIED (metadata)** — live query returned 153 results; registry entry written with full attribution. Binary download blocked by this sandbox's egress (recorded as `download_error` in the sidecar); works on a normal connection |
| Video Shotcraft | github.com/Vincentwei1021/video-shotcraft @ `7c8f06b` | Apache-2.0 | Node+Remotion recipes; we adopt **direction only** — demos/template/workbench not vendored | `references/shotcraft.md`; techniques in `remotion/src/Compositions.jsx` (spotlight-hero lock, vertical word-roll blur cycle, live chart/axis-rescale) | **VERIFIED (direction)** — techniques visible in the rendered title/stats clips |

## Script-to-video workflow (as integrated)

```
SCRIPT → story understanding (script.txt + voice.json sentences)
→ scene breakdown (storyboard.py / timeline.py gates) + asset manifest
  (scripts/asset_manifest.py: library → recipes → motion → generated art)
→ Shotcraft visual direction (references/shotcraft.md: hero/spotlight/roll/chart rules)
→ asset discovery (scripts/openverse.py registry, license-gated) + generated backgrounds (art/)
→ Crypluv character animation (existing studio: story.js/cast/props, play.js)
→ Remotion motion graphics (remotion/: title + stats cards, frame-accurate, concurrency=1)
→ user-provided ElevenLabs narration (untouched; excerpting only cuts, never re-voices)
→ Whisper timing support (OPTIONAL: whisper_tools.py / analyze_voice ANIMATION_WHISPER_MODEL;
  audiocore remains the authority when the script is known)
→ Earshot sound design (OPT-IN per project; recorded sfx/ library stays primary)
→ FFmpeg final assembly (scripts/media_ffmpeg.py assemble: concat-filter, presets)
→ automated QC (doctor preflight → render auto-qc.py → probe/contact-sheet/loudness)
→ final MP4
```

## Performance posture (i5-7200U / 16 GB / no GPU target)

- Remotion: `concurrency=1` default, `scale 0.5` preview / `1.0` final, x264 `veryfast`.
- FFmpeg: `-threads 2`, presets `preview` (veryfast/crf23) and `final` (medium/crf18).
- Studio render: `render.py --workers 2` recommended on the target machine.
- Whisper/Earshot-listening: never auto-downloaded, never imported unless invoked;
  no two AI stacks load at once (Whisper is CPU int8 CTranslate2; Earshot `make` has no model).
- Assets cached per project (`art/`, `assets_openverse/`, captions-hash shot cache).

## Benchmarks (this sandbox: 4 GB RAM container, SwiftShader CPU rendering)

| Stage | Result |
|---|---|
| Storyboard (4 shots, toolchain test) | 9.9 s |
| Studio render 12.5 s @1080×1920 (313 frames) | 185 s (≈14.8 s per film-second — the bottleneck; cached concat+QC re-run: 10 s) |
| Remotion title (75 f) / stats (100 f) @1080×1920, concurrency 1 | 10.1 s / 11.8 s incl. bundling |
| FFmpeg assembly (487 f, final preset, threads 2) | 12 s |
| Earshot `make` (per sound) | ~1–2 s |
| Toolchain unit tests (6) / regression (`test_sync` 10) / motion (9) | 0.4 s / pass / pass |

On the i5-7200U with 16 GB the Remotion/FFmpeg/Earshot stages should be comparable;
the SwiftShader studio render remains the slowest stage (same as before this integration).

## Rendered evidence — `projects/toolchain_test_crypluv/`

19.48 s proof film `toolchain_final.mp4` (1.77 MB, 1080×1920): Remotion spotlight
title → Crypluv studio segment over a generated casino backdrop (supplied ElevenLabs
narration excerpt 0–12.5 s, audiocore captions QA 0 problems, balance counter from
$200) → Remotion stats card (digit-roll counter, live chart with axis rescale, HUD
anomaly pop). Earshot whoosh (2.85 s, −16.8 dB window) and sparkle (18.4 s) mixed
opt-in; title window silent (−91 dB). Studio segment auto-QC: PASS, mux lag +0.00 s.
Openverse registry entry: `assets_openverse/image/c77b37e0….json` (CC BY 2.0,
Flickr/Wynn chandelier photo, full attribution; binary download sandbox-blocked).
Also kept: `timeline_map.jpg`, `toolchain_frames_check.jpg`, `qc_report.md`,
`ASSET_MANIFEST.md`, storyboard board. Two defects were found by sampled-frame
hashing and fixed en route: concat-demuxer timebase collapse (TOOL-006) and the
missing-ffprobe crash after good encodes (TOOL-007) — see `ERROR_LOG.md`.

## Enable on your machine (one-time, lazy)

```bash
python3 scripts/toolchain_doctor.py            # what's present
cd remotion && npm install                     # Remotion module
pip install -r requirements-toolchain.txt      # faster-whisper + earshot (git), optional
# Whisper weights once, when wanted:  ANIMATION_WHISPER_MODEL=tiny  (or scripts/whisper_tools.py --allow-download)
# System ffmpeg/ffprobe recommended for full ffprobe-based QC (wheel fallback works).
```

## Rule amendment (SKILL.md)

The standing "never synthesise a sound" rule now has one documented, opt-in
exception: Earshot catalogue renders for projects that explicitly choose them,
recorded in the project report. Recorded library sounds and user files remain
the default everywhere else.
