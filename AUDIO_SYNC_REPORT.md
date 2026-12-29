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
| QA Critical / Major / Minor | 0 / **6** / 34 | 0 / **0** / 34 |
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
- Forced alignment becomes available automatically if a speech model is installed:
  `pip install faster-whisper` on the render machine -> `analyze_voice.py`
  (re-run) writes real word timestamps -> captions.py uses them first (tagged `asr`).
  pocketsphinx was tried in the sandbox and crashes (see ERROR_LOG.md ENV-001);
  it is not used.
- Sentence boundaries come from `analyze_voice.py`'s pause-matching DP (audio-based).
  If segmentation looks wrong, re-run the analyser - captions follow it.
