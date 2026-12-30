# QA Report — "What If You Could Rewind 10 Seconds?" (full-potential showcase)

A complete ~1-minute film built end-to-end with the whole toolchain: studio
animation + burned-in captions + motion-graphics inserts + Remotion bookend
cards + library/Earshot SFX + FFmpeg assembly, through every quality gate.

## Deliverables

| File | What |
|---|---|
| `full_film.mp4` | **Final assembled film — 70.80 s, 1080×1920, 21 MB, −16.4 LUFS** |
| `final.mp4` | Studio segment alone (63.76 s, auto-QC PASS) |
| `remotion_title.mp4` / `remotion_stats.mp4` | Remotion bookends (3.0 s / 4.0 s) |
| `thumbnail_1.jpg`, `thumbnail_2.jpg` | Rendered thumbnails (`thumbs.py`) |
| `timeline_map.jpg` | 9 sampled frames across all three segments |

Runtime build-up: Remotion title 3.0 s → studio film 63.76 s → Remotion stats
4.0 s. Script: 152 words / 17 lines (`script.txt`), written for this showcase.
Narration is a generated demo voice (`narration_demo.mp3`, voice picked by the
user from an audition) — the pipeline is identical with a user-supplied
recording; the picture still follows the voice exactly.

## Stack used

- **Studio engine** (`engine/play.js`): 31 shots — yard/road/kitchen/living/
  bedroom/meadow sets, boy/woman/grandmother cast, poses/faces/`do` acting,
  walking paths, `flash` rewind transitions, film bars.
- **Captions**: `analyze_voice.py` (audiocore sentence/VAD alignment, Whisper
  off) → `captions.py` audio-first cues (43 cues, karaoke burn-in).
- **Motion graphics** (`engine/motion.js` via `MG.storyProp`): kinetic
  REWIND cards ×3, failed-rewind card, counter ("REWINDS USED 24"), falling
  "AWKWARDNESS" chart, reminder headline, rising particles.
- **Custom props** (drawn in `story.js`): coffee spill + shirt stain, cold
  cup, cracked phone (item + insert), dropped phone, hand phone, joke bubble.
- **Sound**: recorded library cues (glass-break, pour, bed-clock/fire/birds,
  laugh-woman) + opt-in **Earshot** renders `sfx/rewind-whoosh.wav` (seed 11)
  and `sfx/life-chime.wav` (seed 5), mixed by the studio; whoosh also laid on
  the title→studio transition in assembly.
- **Remotion**: new `RewindTitle`/`RewindStats` compositions (existing
  components parameterized with backward-compatible defaults), rendered at
  scale 1 / CRF 18 / concurrency 1.
- **FFmpeg** (`media_ffmpeg` path): concat-filter assembly (per-input
  settb/fps/format), transition whoosh mix, `loudnorm` to −16 LUFS.

## Gates (all run, results recorded)

- Asset manifest: exit 0 (phone REUSED; rest director's discretion, all drawn
  from library/cat assets).
- Storyboard: 31 shots, inspected visually over 3 rounds (kinetic text
  sizing for 9:16, phone/spill/clock visibility, framing fixes applied).
- Captions QA: 0 critical / 0 major / 3 minor (READ_TOO_FAST cues on fast
  spoken fragments).
- Timeline: 0 major (2 minor drifts ≤0.42 s; Info: cues crossing cuts).
- Doctor preflight: 0 critical / 0 major / 1 minor (31 shots vs 30 sentences —
  intentional split of the 6 s grandmother sentence; timeline word-match
  verified). Render used `--approve-warnings` per the documented path.
- Studio render: DONE 1594 frames (resumable chunks, shot cache) →
  `final.mp4` auto-QC **PASS** on every check (dimensions, duration
  63.76 s vs voice 63.78 s, no black/frozen, caption sync on extracted MP4
  audio Minor 3, mux lag +0.00 s).
- Assembly verification: 9/9 sampled frames distinct md5 across segment
  boundaries (no collapsed segment); audio windows — title −91 dB silence,
  transition whoosh −20 dB mean, studio voice present, stats −91 dB;
  integrated loudness −16.4 LUFS measured.
- Regression after Remotion parameterization: `test_sync` + `toolchain_test`
  OK (GT MAE 39 ms), motion tests 9/9.

## Known minors (accepted, documented)

3 caption READ_TOO_FAST minors; 2 timeline minor drifts; storyboard
framing-repeat warning on shots 26→27 (intentional push-in on a matched
two-shot); doctor split-shot minor. See `sync_report.json`,
`timeline_report.md`, `health_report.md`, `qc_report.md`.
