# QA report - Crypluv: The Man Who Made The Casino Nervous (2026-12-29)

Project: `projects/crypluv_vip_ban_story/` · Format: 9:16, 1080x1920, 25fps · 70.92s

## Source audio (master timeline)
- User-uploaded ElevenLabs VO (Kashyap M voice) in this folder; analysed with
  `analyze_voice.py` -> `voice.json` + `voice.wav`. 25 sentences, 188 words, ~159 wpm.
- Script matched the recording (sentence-to-pause DP clean, no rate warnings).
  Only normalization: "$200" written as "two hundred dollars" in `script.txt`
  so captions match the spoken words exactly.

## Captions (built by scripts/captions.py + audiocore, audio-first)
- Source label: `audio-envelope alignment` (Tier B 183 words / Tier C 5 words;
  Tier A phonetic forced alignment = 0 - see PRODUCTION_AUDIT.md at repo root).
- mean_conf 0.84 (studio VO aligns exceptionally well).
- Sync QA (`sync_report.json`): **0 Critical / 0 Major / 5 Minor**
  (4x READ_TOO_FAST on genuinely fast lines, 1x LOW_CONFIDENCE 'phir' 0.53).
- Exports: `captions.json` (burned in), `captions.ass`, `captions.srt`. 48 cues, <=2 lines.

## Timeline (scripts/timeline.py)
- 28 shots word-matched to the audio: **0 Major**. 3 sentences deliberately cut
  mid-sentence at exact word boundaries (shots 4/5, 8/9, 13/14).
- Info only: 27 cues span a shot cut (captions are time-drawn, persist correctly).

## Doctor preflight
- Exit 0. One Minor: SHOT_COUNT_MISMATCH downgraded because timeline.py
  word-verifies the 28-shot/25-sentence split (doctor gate fix, test_10).

## Storyboard
- 28 shots over the 7 brief scenes; Crypluv in 11/28 shots (~39%).
- Boards viewed frame-by-frame and revised over 4 rounds (framing/crop fixes):
  `storyboard/board_01.jpg` ... `board_03.jpg`. Caption preview viewed
  (`captions_preview.jpg`): karaoke highlight tracks the spoken word.

## Render + exported-MP4 QC (scripts/qc.py on final.mp4 itself)
- `render.py` DONE: `final.mp4` 1080x1920, 70.92s (== voice length), 22.7 MB.
- QC verdict **PASS** on the exported file: dimensions, duration, audio stream,
  levels (max -4.9 dB, mean -24.7 dB), 0 black frames, 0 frozen cuts,
  caption-sync QA on the MP4's EXTRACTED audio track (0 Major / 5 Minor),
  **mux lag +0.00s** vs voice.wav. See `qc_report.md`.
- Frames extracted from the MP4 and viewed (`mp4_frames_check.jpg`,
  `balance_check.jpg`): entrance, observe ECU, glitch screen, counting balance
  ($515 -> $2,795 -> $5,000 across the payout shot), drinks, review screen,
  screenshot-post, comments flood, COMMENT HOW end card - all correct with
  karaoke captions tracking the voice.

## Brief compliance
- Crypluv identity preserved (same cast spec + red hood overlays as the remake);
  never Alex. Casino mechanics kept abstract/fictional: the "inconsistency" is
  shown only as flickering abstract numbers; the balance card is labelled
  FICTIONAL WIN. No bypass/exploitation depiction or instructions.
- Sound design from the existing library (door-open/slam, applause, pour,
  typing, alarm-bell/beep). The library has no casino ambience/chip sounds;
  upload custom SFX into this folder's `sfx/` and re-render to layer them -
  picture timings will not change.

## Regression
- Full suite (`python3 -m unittest discover -s tests -v`): **10/10 PASS**
  (includes new test_10 for the doctor shot-split gate). Log: `tests/run_log.txt`.

## Thumbnails
- `thumbnail_1.jpg` "BANNED BY THE CASINO" (shock), `thumbnail_2.jpg`
  "HOW DID HE DO IT?" (thinking) - generated with `thumbs.py`, viewed at size.
