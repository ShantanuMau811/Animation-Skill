# Audio sync report - Crypluv remake (2026-12-29)

Project: `projects/alex-game-remake` - your 49.63s Crypluv voice-over, 192-word script.

## Root cause (old system)
`captions.py` never opened the audio. With no speech-model word times available
(`voice.json words` empty), it spread each sentence's words **uniformly by syllable
count** across the analyser's sentence span. Intra-sentence pauses, onsets and
speaking-speed changes were invisible to it, so the karaoke highlight drifted
early/late within sentences and words landed inside real pauses.

## New pipeline (audio-first)
1. Load `voice.wav` (48kHz stereo downmixed/decimated to 16kHz mono in numpy).
2. Build a 100fps RMS/VAD map with an adaptive threshold (same family as the analyser).
3. Per analyser sentence: trim to real speech onset/offset, split at pauses >=70ms
   into speech chunks, place word boundaries by envelope nuclei when available
   (else syllable-proportional inside the chunk). Every word is tagged:
   `audio-pause` (chunk edge at a real pause), `audio-env`, `audio-linear` (inside a chunk).
4. Cue building flushes at sentence ends and pauses >0.22s; a cue starts <=0.02s
   before its first word, ends 0.12s after its last word, extends toward 0.55s
   display **only** into following silence (never across a >0.5s pause, never past
   the next word), and is clamped to the audio length.
5. QA (`qa_captions`) measures the result against the audio and writes
   `sync_report.json`. Exports: `captions.json` (engine), `captions.ass`, `captions.srt`.

## Measured result on the remake
| Metric | Before (uniform estimate) | After (audiocore) |
|---|---|---|
| Source label | estimated (syllable-weighted) | audio-envelope alignment |
| QA Critical / Major / Minor | 0 / **6** / 34 | 0 / **0** / 34 (audit addendum: 0 / 1 / 40 after confidence QA; timings unchanged) |
| Major type | WORD_IN_PAUSE x6 | - |
| Word stream vs script | identical (192) | identical (192) |
| Cues | 49 | 52 |
| Word-start shift vs old | - | mean 0.058s, max 0.38s, 13 words >0.25s |

Method mix (192 words): audio-env 50, audio-pause 16, audio-linear-in-chunk 126;
100% bounded by real speech chunks; 39 pauses detected in the recording.
Remaining 34 Minors are readability notes on fast passages (27 READ_TOO_FAST -
the next word genuinely follows within ~0.3s; 7 SHORT_DISPLAY) - not sync errors.

## Timeline (audio master)
`timeline.py`: 34/34 shots matched to spoken words (word-level), 0 Major,
2 Minor drifts (+0.44s, +0.37s - those two shots open a hair after their first word).
30 cues span a shot cut (Info): the story deliberately cuts mid-sentence in places;
captions are drawn by time so they persist correctly across cuts.

## What is NOT claimed
- These are **not** phonetic forced-alignment timestamps. Inside a fast chunk,
  boundaries are interpolated between envelope nuclei / by syllable proportion.
  They are anchored to real onsets and pauses, which removes the early/late/stale
  failure modes, but ±1 word at 100-200ms in the fastest passages is possible.
- Speech-model word timestamps (e.g. faster-whisper) are cross-attention DTW
  estimates - usually closer than envelope interpolation, but **not** phonetic
  forced alignment. captions.py would tag them `asr` = Tier B (audio-anchored
  estimate), never Tier A. True Tier-A phonetic forced alignment (MFA/WhisperX
  class) is investigated in ERROR_LOG ENV-001: every route probes BLOCKED in
  this sandbox - pocketsphinx segfaults on iteration, MFA's pip build lacks
  `_kalpy` (conda-only), espeak-ng publishes no Linux binary, and model hubs
  (huggingface.co) are unreachable from here.
  pocketsphinx was tried in the sandbox and crashes (see ERROR_LOG.md ENV-001);
  it is not used.
- Sentence boundaries come from `analyze_voice.py`'s pause-matching DP (audio-based).
  If segmentation looks wrong, re-run the analyser - captions follow it.


## Production-audit addendum (2026-12-29)

- Per-word confidence (`conf` in captions.json): method base (pause .92 / env .82 /
  linear .68) minus VAD-fraction and syllable-rate penalties. Remake mean 0.73;
  8 words below 0.6. LOW_CONFIDENCE QA: **Major if any word in a cue has conf < 0.45**.
- Tiers (see PRODUCTION_AUDIT.md): A phonetic forced alignment **0 words**;
  B audio-anchored estimate 66; C interpolated-in-chunk 126.
- Current QA: 0 Critical / **1 Major** / 40 Minor. The Major is cue 23 'ke' (21.68s,
  conf 0.33, VAD fraction 0.14 in its own window) - flagged for a human listen-check;
  re-render gates on it (doctor preflight exit 3; `--approve-warnings` overrides
  explicitly). Word timings are unchanged from the rendered captions (verified
  identical) - this is a confidence label, not a proven misalignment.
- Degenerate-span guard (ERROR_LOG DATA-002): voice.json S14's span is 0.01s;
  production correctness depends on `repair_spans` (now in audiocore; test_8
  ground-truths S14's onset at 17.99s through the production path).
- Ground-truth check (test_8, waveform-inspection annotation, +-60ms analyst
  uncertainty): 39 boundaries, MAE 39ms, max 124ms. Slow-speech synthetic error is
  larger (MAE 112ms, p95 220ms) and is NOT detected by conf - see TEST_REPORT.md.

