# Architecture

## Pipeline at a glance

```
script.txt ──► analyze_voice.py ──► voice.json ──► captions.py (+audiocore) ──► captions.json/.ass/.srt
                    ▲                      │                │  sync QA (sync_report.json)
        supplied narration (never generated, never re-timed)
                                               │
                              asset_manifest.py ──► ASSET_MANIFEST.md (reuse → recipe → motion → generated)
                                               │
                              story.js (shots/cast/props/sfx, timed to voice.json)
                                               │
                    timeline.py + doctor.py --preflight (drift & repair gates)
                                               │
                    storyboard.py ──► board images (human/agent approval)
                                               │
                    render.py ──► studio frames (engine/play.js in Chromium)
                                  + Remotion cards (remotion/render.mjs)   [optional segments]
                                  + sfx mix (library, or opt-in Earshot renders)
                                               │
                    FFmpeg assembly (media_ffmpeg.py) ──► final.mp4
                                               │
                    qc.py (streams, black/frozen, mux lag, caption sync) ──► qc_report.md
```

## Module boundaries

| Module | Responsibility | Talks to |
|---|---|---|
| `engine/play.js` + `rig.js`/`props.js`/`world.js` | Frame rendering: sets (Three.js), actors, props, captions, film bars. Pure function of `(story.js, t)` — deterministic | `voice.json` env (lip), `captions.json` |
| `engine/motion.js` | Canvas motion-graphics components + `createScene`/`storyProp` adapters for in-studio use | `window.MG` in studio page |
| `remotion/` | Frame-accurate React compositions for data/typography cards (title, stats) | Chromium + local FFmpeg dir via `render.mjs` |
| `scripts/audiocore.py` | Audio-first word alignment + `repair_spans` safeguards, confidence/tier tagging | `voice.json`, produces caption timings |
| `scripts/captions.py` | `captions.json` (engine) + `.ass`/`.srt`, karaoke cues, sync QA | audiocore, voice.json |
| `scripts/asset_manifest.py` | Per-sentence visual-element resolution: library → recipes → motion → generated art; `GENERATED_PROMPTS.md` queue; MISSING exits 2 | `story.js` props, `engine/motion.js`, `<project>/art/` |
| `scripts/storyboard.py` / `timeline.py` / `doctor.py` | Board rendering, shot/cue/SFX drift vs audio, preflight repairs (timestamped backups, logged to root `ERROR_LOG.md`/`FIX_HISTORY.md`) | studio page, voice/captions |
| `scripts/render.py` | Shot-by-shot render with captions-hash caching, audio mix (voice + sfx + optional music ducking), auto-QC | gallery of PNG frames → FFmpeg concat |
| `scripts/media_ffmpeg.py` | All FFmpeg/ffprobe discovery, encode presets, concat-filter assembly, loudness, contact sheets | system ffmpeg or imageio wheel |
| `scripts/whisper_tools.py` | Optional supplied-audio analysis only (faster-whisper int8 preferred; openai-whisper supported; stub for tests). No downloads without `--allow-download` | writes optional `voice_whisper.json` in analyze_voice format |
| `scripts/earshot_tools.py` | Optional catalogue SFX renders (CPU, no model); listening extra stays upstream opt-in | `earshot` CLI, loudness via media_ffmpeg |
| `scripts/openverse.py` | Openverse API discovery; per-asset license/source/attribution registry sidecars; license-gated downloads | `<project>/assets_openverse/` |
| `scripts/toolchain_doctor.py` | Lazy availability report for all of the above (no heavy imports) | — |

## Runtime contracts (do not move casually)

- `scripts/common.py` serves the repo root and maps `/project/*` → the active
  project folder, everything else → repo root. Hence `engine/` at root,
  `engine/index.html` loading `/engine/play.js`, and story files importing
  `/engine/rig.js`. Existing projects depend on these paths.
- Prop painters receive **global film time**; shot-local clocks use an explicit
  offset (`o.from`, or `MG.storyProp(..., shotT)`).
- `play.js` depth-sorts props painter-style: full-screen backdrop props belong
  at far z (`at:[0,-25]`), foreground particles at `at:[0,0]`.
- `voice.json` schema: `{length, sentences:[[start,end,text]], words:[[start,end,word]]|null, words_est, env, pauses, speech, method}`.
- Living logs `ERROR_LOG.md` / `FIX_HISTORY.md` stay at the repo root because
  `doctor.py` appends to them by path; finished reports live in `docs/reports/`.

## Extension points

- New character: `cast` entry in `story.js` (see `references/engine.md`).
- New prop/set/pose: `export const props/sets/poses` in `story.js`, or a
  parametric recipe in `scripts/asset_manifest.py` (`RECIPES` + lexicon entry).
- New motion graphic in-studio: component in `engine/motion.js` + registry entry.
- New Remotion card: composition in `remotion/src/Compositions.jsx` + `Root.jsx`.
- New toolchain adapter: `scripts/<tool>.py` following the lazy pattern
  (find binary/spec without importing heavy stacks; explicit opt-in downloads;
  offline fixture/stub test in `tests/toolchain_test.py`).

## Quality gates

caption sync QA (0 critical/major to render) → timeline drift (0 major) →
doctor preflight (0 critical; majors need `--approve-warnings`) → storyboard
visual approval → render auto-QC on the exported MP4 (mux lag ≈ 0). Assembled
multi-segment timelines are additionally verified by sampled-frame hashing —
duration alone does not prove segment order (see TOOL-006 in `ERROR_LOG.md`).
