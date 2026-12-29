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

## 2026-12-29 16:57 - /tmp/syncproj_evq5r92h/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-165722); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 16:57 - /tmp/syncproj_dhtkd41q/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-165738); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 16:59 - /tmp/syncproj_xm6xr58f/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-165934); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 16:59 - /tmp/syncproj_57eq93vx/p9
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-165935); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 - Production audit: confidence, tiers, backup safety, MP4 QC
- `scripts/audiocore.py`: per-word `conf` (method base pause .92 / env .82 /
  linear .68; VAD-fraction penalties; syllable-rate penalty recalibrated to
  >25 syl/s on speaker-rate evidence - CONF-001); tier stats (A phonetic FA = 0,
  B audio-anchored = 66, C interpolated = 126 on the remake); LOW_CONFIDENCE QA
  (Major if any word conf < 0.45); `repair_spans()` moved here verbatim from
  captions.py (DATA-002).
- `scripts/captions.py`: propagates conf into cues; ASR-words source relabelled
  honestly as cross-attention estimates (Tier B), never forced alignment.
- `scripts/doctor.py`: timestamped `story.js.bak-doctor-*` and
  `captions.*.bak-doctor` backups before ANY --repair overwrite (test_9 asserts the
  backup is the verbatim pre-repair original).
- `scripts/qc.py`: caption-sync QA on the MP4's EXTRACTED audio track + mux-lag
  cross-correlation vs voice.wav (remake: +0.00s).
- `tests/test_sync.py`: test_8 (real-audio waveform-annotated ground truth via the
  production path; 39 boundaries, MAE 39ms, max 124ms) + test_9 (backup safety).
  `tests/verify_accuracy.py`: independent fast/slow accuracy - fast MAE 30ms,
  slow MAE 112ms but only 58% within 120ms (TEST_REPORT claim corrected).
  Suite 9/9 PASS (`tests/run_log.txt`, `tests/accuracy_log.txt`).
- Verified on the remake: captions regenerated with ALL 192 word times identical to
  the rendered a4882e0 captions; QA 0 Critical / 1 Major (cue 23 'ke' LOW_CONFIDENCE,
  pending listen-check) / 40 Minor; doctor preflight exit 3 by design; qc PASS incl.
  extracted-track checks. Full breakdown: PRODUCTION_AUDIT.md.

## 2026-12-29 17:35 - /tmp/syncproj_rd3kx6xl/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-173554); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 17:35 - /tmp/syncproj_1o6us3_0/p9
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-173555); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 - doctor shot-split gate fix + crypluv_vip_ban_story production
- `scripts/doctor.py`: SHOT_COUNT_MISMATCH (shots != sentences) downgrades
  Major -> Minor when a CURRENT timeline_report.json (matching shot/sentence
  counts) word-verifies the split with no Major problems; missing/stale/failing
  timeline keeps the Major. Regression: test_10. Suite now 10/10 PASS.
- `projects/crypluv_vip_ban_story/`: new Crypluv casino short built from the
  user-uploaded ElevenLabs VO (70.92s, 188 words). 28 shots / 7 scenes, custom
  props (roulette, chipstacks, balcard, glitchui, reviewui, vipcard, camsec,
  commentfeed, endcard, drinkglass, rope, chandelier). Captions QA 0C/0M/5m
  (Tier B 183 / C 5, mean_conf 0.84); timeline 0 Major; preflight exit 0;
  render DONE 1080x1920 70.92s; QC PASS on the exported MP4 incl. extracted-
  track QA and mux lag +0.00s; MP4 frames viewed (counting balance verified);
  2 thumbnails. Detail: project QA_REPORT.md.

## 2026-12-29 19:19 - /tmp/syncproj_n36b5h_5/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-191912); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 19:19 - /tmp/syncproj_zlvu15z2/p9
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-191912); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## Autonomous assets + Motion Graphics Engine (2026-12-29)
- engine/motion.js: easings/keyframes/seeded rng + 12 components (kinetic, counter,
  chart, HUD, particles, glitch screen, infographic, ring gauge, callout, transitions,
  animated bg, marker playbar) + createScene composer + storyProp film-time adapter.
  Loaded by engine/index.html as window.MG.
- scripts/render_motion.py: deterministic frame-step MP4 renderer; marker sounds mixed
  from the sfx library at exact times. Demo: projects/motion_demo (10s, inspected).
- scripts/asset_manifest.py: scene-by-scene asset manifest (reuse -> recipe -> motion
  -> generated image), GENERATED_PROMPTS.md queue, MISSING exits 2. --apply emits
  parametric prop painters into story.js. Fixes: entry separators (TOOL-003).
- projects/asset_test_unfamiliar: deep-sea vent colony from wholly unfamiliar subjects
  (6 generated props + AI backdrop art/deepsea.jpg + motion particles), board verified.
- tests/motion_test.js: 9 Node unit tests. Regression: python suite 10/10 OK.

## 2026-12-29 19:37 - /tmp/syncproj_rxyncbyf/p7
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-193716); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## 2026-12-29 19:37 - /tmp/syncproj_73slv5xq/p9
Detected: CAPTIONS_ESTIMATED(Major); LENGTH_MISMATCH(Major)
Applied: story.js length set to 3.37 (backup story.js.bak-doctor-20261229-193717); captions regenerated from audio (captions.py)
Verified by re-running doctor.py checks.

## Professional toolchain integration (Remotion/FFmpeg/Whisper/Earshot/Openverse/Shotcraft)
- scripts/media_ffmpeg.py (binary discovery incl. wheel fallback, probe incl.
  ffmpeg-i parsing, preview/final presets threads=2, concat-filter assembly,
  loudness, contact sheets); scripts/render.py + qc.py now use it for ffprobe.
- remotion/ module (4.0.552 pinned): ToolchainTitle/ToolchainStats compositions,
  programmatic render.mjs (concurrency=1, existing-Chromium reuse, local ffmpeg dir).
- scripts/whisper_tools.py: faster-whisper-first adapter, stub backend, no model
  downloads without --allow-download; analyze_voice gained ANIMATION_WHISPER_MODEL gate.
- scripts/earshot_tools.py: CPU catalogue `make` only (listen extra stays opt-in);
  two generated sounds used in the toolchain test film, opt-in per project.
- scripts/openverse.py: API client + attribution registry sidecars + license gate.
- references/shotcraft.md: adapted Video Shotcraft direction (Apache-2.0, pinned commit).
- projects/toolchain_test_crypluv: 19.5s proof film (Remotion title -> Crypluv studio
  segment w/ supplied VO excerpt + audiocore captions -> Remotion stats card), QC'd.
- tests/toolchain_test.py: 6 offline tests. Regression: test_sync 10/10 + motion 9/9.

## Full-potential showcase film - projects/rewind_ten_seconds ("Rewind 10 Seconds", 70.8s)
- 152-word original script -> demo narration (user-picked voice) -> analyze/captions
  (audiocore, QA 0 critical/major) -> asset manifest exit 0 -> story.js (31 shots,
  3 storyboard QA rounds) -> timeline 0 major -> doctor preflight (1 minor:
  intentional split-shot, --approve-warnings) -> render DONE + auto-QC PASS ->
  Remotion RewindTitle/RewindStats bookends -> FFmpeg concat-filter assembly,
  -16.4 LUFS, 9/9 sampled frames distinct. See project QA_REPORT.md.
- engine/motion.js components in-story via MG.storyProp: kinetic x5, counter,
  chart, particles; custom props: spill/stain/coldcup/crackedphone/dropphone/
  handphone/jokebubble. Earshot opt-in: rewind-whoosh + life-chime cues.
- remotion Compositions parameterized (subtitle / prefix / caption / chartLabel /
  flag) with unchanged defaults; RewindTitle/RewindStats registered in Root.jsx.
- Logged TOOL-008 (timeline.py double-quote vo parsing) with workaround.
