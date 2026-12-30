# Test report - audio sync + repair upgrade (2026-12-29)

Environment: sandbox venv (numpy, Pillow, Playwright, imageio-ffmpeg), 2 CPU cores.
Unit tests use synthetic speech-like audio (harmonic syllable bursts with known
ground-truth word times) so alignment accuracy is measurable without a TTS engine.

## Unit tests (`python -m unittest discover -s tests -v`) - 9/9 PASS in ~2s

(Tests 1-7 as originally run, plus test_8/test_9 added by the 2026-12-29
production audit - see the addendum at the end of this file.)

| # | Acceptance test | Before fix | After fix | Result |
|---|---|---|---|---|
| 1 | Hinglish, fast + slow speech | uniform spread: slow words squeezed, fast words stretched | audiocore: in-suite cases >=85% of word starts within 120ms at both tempos; independent re-verification with different texts (audit): fast MAE 30ms / 100% within 120ms, slow MAE 112ms but only 58% within 120ms (see addendum); 100% audio-anchored | PASS (fast) / PARTIAL (slow) |
| 2 | Long pause (1.4s mid-sentence) | word timed inside pause; cue held stale | no cue spans the pause; cue ends <=0.35s after last word; QA 0 Major | PASS |
| 3 | Mixed Hindi-English (+ Devanagari token) | Devanagari token syllable estimate = 1 (wrong) | token preserved, stream identical to script | PASS |
| 4 | Punctuation / sentence breaks | cue could mix sentences | every cue belongs to exactly one sentence | PASS |
| 5 | Duration differs from estimate (1.7x stretch) | timings tied to script proportions | last cue ends at last spoken word in both recordings; ratio preserved | PASS |
| 6 | Deliberate caption timing error (+0.9s shift) | no QA existed - silent | `--qa-only` exits non-zero; Major problem reported on the shifted cue | PASS |
| 7 | Deliberate safe errors (wrong `length:` + corrupted captions) | undetected | doctor preflight flags (exit 3); `--repair` fixes length + regenerates captions from audio; preflight then exits 0 | PASS |

Note: test_5 initially failed on a test bug (compared cue end to file length including
0.75s trailing silence). Fixed the assertion to compare against last spoken word;
aligner behaviour was correct. No aligner code changed for that fix.

## Acceptance 8 - full export with synchronized captions
- `captions.py projects/alex-game-remake`: 192 words, audio-envelope alignment,
  52 cues; SRT+ASS exported.
- QA before (old captions): 6 Major / 34 Minor. QA after: **0 Critical, 0 Major**,
  34 Minor (27 READ_TOO_FAST, 7 SHORT_DISPLAY - fast passages where the next word
  follows immediately; readability notes, not sync failures).
  After the audit added confidence QA (word timings unchanged): 0 Critical,
  **1 Major** (LOW_CONFIDENCE cue 23 'ke'), 40 Minor - see addendum.
- `timeline.py`: 34 shots matched at word level; 0 Major; 2 Minor drifts
  (+0.44s, +0.37s); 30 cues span a cut (Info - story cuts mid-sentence by design;
  captions are time-drawn so they persist correctly).
- `doctor.py --preflight` inside `render.py`: 0 Critical, 0 Major, 1 Minor
  (stale voice.json provenance) -> render proceeded without overrides.
- `render.py` full re-render: DONE, 1080x1920, 49.64s, 1241 frames, 15 MB.
- `qc.py` auto-run: **PASS** - dimensions, duration (49.64 vs 49.63s), audio stream,
  audio level (max -3.4 dB, mean -22.4 dB), 0 black frames, 0 frozen cuts.
- MP4 frames extracted and viewed at t=1.2s, 18.3s, 41.0s: highlighted word tracks
  the spoken word; t=18.3s is the exact spot ('Uske') the old captions mis-timed
  into a pause.

## Honest limitations
- No true forced alignment ran in this sandbox: pocketsphinx 5.1.1 `Alignment`
  crashes/hangs here (see ERROR_LOG ENV-001) and its dictionary is English-only.
  Default is audiocore envelope alignment - audio-based and honestly tagged, but
  word boundaries inside a fast chunk are interpolated, not phonetically aligned.
  Speech-model timestamps (faster-whisper) are cross-attention estimates (Tier B),
  not phonetic forced alignment; Tier A remains blocked in this sandbox
  (pocketsphinx segfaults, MFA needs conda/_kalpy, espeak-ng has no Linux binary,
  model hubs unreachable - see ERROR_LOG ENV-001).
- QC cannot OCR burned-in captions or judge shot<->line relevance; those stay
  pre-render QA + human approval (`qc_report.md` lists them explicitly).
- Timeline `--retime` and doctor repairs were tested on synthetic/temp projects;
  `--retime` was not run against the remake (drifts are Minor; not needed).


## Production audit addendum (2026-12-29)

- Suite grew 7 -> 9 tests (test_8 real-audio ground truth, test_9 doctor backup
  safety); **9/9 PASS in ~2s** (full log: `tests/run_log.txt`).
- test_8: audiocore via the production path (incl. `repair_spans`) vs
  waveform-inspection annotation of the remake (`tests/ground_truth_remake.json`;
  +-60ms analyst uncertainty, not listening-based, not aligner output):
  **39 boundaries, MAE 39ms, max 124ms**.
- Independent accuracy re-verification (`tests/verify_accuracy.py`, log:
  `tests/accuracy_log.txt`; texts/tempos differ from test_1): fast (0.07s/syllable)
  MAE 30ms, 100% of word starts within 120ms; slow (0.38s/syllable) MAE 112ms,
  p95 220ms, only **58% within 120ms**. So the test_1 row's ">=85% in both tempos"
  holds for the in-suite cases and for fast speech, but NOT as a general
  slow-speech guarantee: slow-speech boundary error can reach ~220ms (p95).
  Verdict by the MAE<=120ms criterion: PASS at both speeds; by coverage: slow FAILS.
- Confidence scores added (per-word `conf` in captions.json; LOW_CONFIDENCE QA).
  Two findings: (a) the syllable-rate penalty was miscalibrated for this speaker
  (median 12.4 syl/s, so >16.7/s fired on ~15% of normal words) and was recalibrated
  to >25 syl/s (ERROR_LOG CONF-001); (b) conf does NOT detect slow-speech error
  (slow synthetic mean_conf 0.82 despite MAE 112ms) and mid-range conf did not
  predict ground-truth error magnitude - conf is a tier/evidence heuristic,
  not a calibrated probability of correctness.
- Remake after audit patches: all 192 word timings **byte-identical** to the rendered
  a4882e0 captions (verified programmatically); QA 0 Critical / 1 Major (cue 23
  'ke', conf 0.33, VAD fraction 0.14 - flagged for listen-check) / 40 Minor;
  mean_conf 0.73; tiers A=0, B=66, C=126. `doctor --preflight` now exits 3 by design.
- `qc.py` now also runs caption-sync QA on the MP4's **extracted** audio track and a
  mux-lag cross-correlation vs voice.wav: remake lag +0.00s, extracted-track QA counts
  match captions QA. Note: qc's overall verdict stays PASS with a Major present
  (Major is non-critical in qc; doctor preflight is the blocking gate) - this
  asymmetry is documented in PRODUCTION_AUDIT.md.
- Full verified/estimated/unverified/blocked breakdown: `PRODUCTION_AUDIT.md`.


## Upgrade modules addendum (2026-12-30)

Integration matrix: `docs/reports/UPGRADE_MATRIX.md`. All seven modules were
license/dependency-audited first; nothing upstream was vendored except
npm/pip packages installed at test time (Rapier) or into the sandbox venv
(Librosa). The existing Remotion/FFmpeg pipeline is unchanged.

| Module | Install status (sandbox) | Test evidence (real 1080×1920 visual) | Render performance (2-core sandbox) |
|---|---|---|---|
| Librosa 0.11.0 (ISC) | `pip install librosa` OK in venv | Crypluv voice 83.148s → 123.05 BPM, 170 beats, 346 onsets (240 returned); synth bed read 99.38 BPM (target 100) | ~25s per 83s audio; bed+plan in ~5s |
| Pixel FX (original) | PIL+ffmpeg present | `coin` clip 3s@12fps (36f, ~11s); film shot 6 at 25fps | ~0.31 s/frame |
| Manim (MIT) | **native blocked**: pycairo no wheel, no system Cairo/Pango in sandbox | PIL-fallback BALANCE chart (film shot 2), backend honestly reported; native 9:16 scene code ships in adapter | fallback ~0.01 s/frame |
| Video Shotcraft (Apache-2.0, method-only) | n/a (studio MG stack) | 12s/300f recipe page (`projects/module_tests/shotcraft/`, `evidence/shotcraft_sheet.png`); film shots 1+3 | ~1.12 s/frame (336s/300f) |
| Lemo Opuscar (prompts CC BY-NC not vendored; presets original) | ffmpeg filters only | CRT + HUD grades verified visually (module clip + film shots 4, 6) | ~1-3s per short clip; grain trimmed after bitrate measurement |
| Blender MCP (GPL-3.0, not vendored) | **no Blender binary** in sandbox | three.js fallback story rendered (`projects/module_tests/blender_fallback/blender_fallback.png`); engine check only warns (6s single shot) | 1 still in ~9s incl. browser start |
| React Three Rapier (MIT/Apache-2.0) | `npm i three@0.188.0 @dimforge/rapier3d-compat@0.21.0` OK | Native WASM render: 26 rigid bodies fall/pile (`evidence/rapier_sheet.png`) | 100f/4s in 46.6s (~0.47 s/frame) |

### End-to-end pipeline test (`scripts/pipeline_test.py`)

Hinglish script (`projects/module_tests/upgrade_pipeline/script.txt`, 8 lines) → router
(2D×3, MG×2, Manim, 3D, Pixel; grades on shots 4/6) → Librosa beat snap
(99.38 BPM, cuts every 4.24s) → segments → ASS captions + synth bed mix →
`projects/module_tests/upgrade_pipeline/final_test_film.mp4`: **33.92s, 1080×1920@25fps,
27.4 MB**, contact sheet viewed (all 8 frames correct, no caption overlap).
First full run 777.8s (engine 433.7s/424f ≈1.0 s/f, MG 252.1s/212f).
Segments are cached; re-runs resume.

### Errors hit (all resolved or honestly degraded)

- `pycairo`/`manim` install fails in sandbox (no wheel, no system Cairo) →
  Manim runs its documented PIL fallback; native path needs system
  cairo/pango on the user machine (see `docs/reports/UPGRADE_MATRIX.md`).
- Sandbox Chromium needed `LD_LIBRARY_PATH=/tmp/al2023/lib` → launchers in
  `common.py`/`render_motion.py`/`rapier_tools.py` now add it when present
  (no-op elsewhere); `common.chrome()` also probes `CHROMIUM_PATH`/`/tmp/chromium`.
- Engine `check()` rejected prop `phone` (a rig hold, not a set prop) →
  pipeline story defines its own `testphone` prop (ACCOUNT $0).
- Lemo grain at first-pass strengths inflated film to 80.6 MB → preset
  noise levels roughly halved and final encode crf 20 (27.4 MB, grain still visible).
- Doctor initially reported `pixel_fx=fallback` (missing `status()`) → added;
  doctor now: librosa/pixel/shotcraft/lemo/rapier/router native,
  manim/blender fallback, core pipeline OK.

### Honest limitations

- Manim **native** and Blender **native** are unverified in this sandbox
  (fallback visuals only) — adapter code paths exist and are documented.
- Rapier PIL fallback sim is implemented but was not exercised (native worked).
- MG headline in the Shotcraft test page clips mid-roll by design (roll mask);
  pipeline page uses a smaller size so full lines fit.
- Timings are sandbox (2-core) numbers; the i5-7200U/16GB target with no GPU
  is the same class, so budget ~25-30s render per finished MG/3D second and
  keep renders sequential (one Chromium at a time, as the pipeline does).
