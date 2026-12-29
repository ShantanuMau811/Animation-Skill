# Fix history

Applied fixes with verification. Newest last. (doctor.py appends its safe repairs here.)

## 2026-12-29 - Audio-first caption synchronization (CAP-SYNC-001/002)
- `scripts/audiocore.py` (new): WAV loading/downmix, 100fps VAD/envelope map, speech
  segments, pause detection, onset/offset trim, envelope nuclei, chunk-wise word
  alignment with per-word method tags, and `qa_captions()` (early/stale/overlap/
  dangling/missing-word checks against the real audio).
- `scripts/captions.py`: source chain ASR words -> audiocore audio alignment ->
  words_est -> uniform estimate; cues flush at sentence ends and pauses >0.22s;
  minimum readable display only into following silence (never across long pauses,
  never past next word); SRT export; `sync_report.json` QA on every run;
  `--qa-only` mode. ASS export and preview unchanged in behaviour.
- Verified: remake QA 6 Major/34 Minor -> 0 Major/34 Minor; word stream identical
  (192 words); methods: 126 audio-linear (in-chunk), 50 audio-env, 16 audio-pause,
  100% audio-anchored; `tests/test_sync.py` 7/7 pass; re-rendered MP4 frames viewed.

## 2026-12-29 - Timeline inspection + retime (TOOL-001)
- `scripts/timeline.py` (new): word-level shot<->audio matching, drift/SFX-in-pause/
  cue-crossing checks, `timeline_report.md/.json`; `--retime` rewrites shot times to
  first-word audio times with backup and a >=98% stream-match guard.
- Verified on remake: 34 shots, 0 Major, 2 Minor drifts.

## 2026-12-29 - Autonomous doctor: health check + safe repairs + preflight
- `scripts/doctor.py` (new): compiles all scripts, checks engine/project files, JSON
  validity, story vs voice length, caption staleness/source/QA state, shot-count vs
  sentences, final.mp4 state. Safe repairs (--repair): regenerate captions from audio,
  fix story.js length (with backup). Risky items become `doctor_proposals.md`, never
  auto-applied. `--preflight` exit codes 2/3/0 gate `render.py`.
- Verified: planted-error test (test_7) - preflight flags, repair fixes length +
  captions, preflight then exits 0. Remake preflight: 0 Critical/0 Major/1 Minor.

## 2026-12-29 - Render cache + post-render QC (RENDER-001)
- `render.py`: captions.json hash in shot cache key; doctor preflight before workers
  (`--approve-warnings` override, `--skip-preflight` escape); automatic `qc.py` run
  after export with non-zero exit on critical QC failure.
- `scripts/qc.py` (new): streams/dimensions/duration vs voice, audio level
  (volumedetect), black/frozen frames at shot middles, caption QA state.
- Verified: remake re-render DONE 1080x1920 49.64s; QC PASS on all checks
  (audio max -3.4 dB, mean -22.4 dB; 0 black frames; 0 frozen cuts).

## 2026-12-29 - Regression suite + reports
- `tests/test_sync.py`: 7 unittest cases (fast/slow Hinglish, long pause, mixed
  Hindi-English incl. Devanagari, punctuation breaks, duration change, QA detection
  of a shifted cue, doctor repair of planted errors). All pass in ~1.4s.
- `ERROR_LOG.md`, `FIX_HISTORY.md`, `TEST_REPORT.md`, `AUDIO_SYNC_REPORT.md` created
  with real run outputs.
