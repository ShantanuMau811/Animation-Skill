# Crypluv — remake storyboard (RENDERED)

Status: **RENDERED** after user approval. `final.mp4`: 1080×1920, 49.64s,
1,241 frames, 14.5 MB, captions burned in, studio SFX under the user's voice-over.

- 34 shots, 49.6 s, average 1.46 s/shot. Cuts follow `voice.json` sentence timings.
- Crypluv appears in ~38% of shots. The rest: factory conveyor, tear, phone UI,
  slot-machine UI (777 / 77-), glowing doorway, blueprint, colour bars, waveform,
  notification stack, classroom board, ecosystem icons, sticky-note wall,
  RULES book, shop, forest + trophy. Cameras: wide, OTS, tracking, push-ins.
- `filmBars: .055`. Captions ON: `captions.json` (192 words, 49 cues, max 2 lines)
  audio-envelope aligned from `voice.wav` via audiocore (`sync_report.json` QA: 0 critical/major); `captions.ass` + `captions.srt` exported alongside. Re-rendered 2026-12-29 with these timings.
  Preview: `captions_preview.jpg`; combined sheet: `APPROVAL_SHEET.jpg`.
- Boards: `storyboard/board_01.jpg` … `board_04.jpg` (real frames, captions burned in).
- Thumbnails: `thumbnail_1.jpg` … `thumbnail_3.jpg`.
- V1 (`projects/alex-game/`, rendered `final.mp4`) is untouched.

Word-stream audit (pre-render): script.txt = voice.json ASR sentences = captions =
story.js `vo` fields — all identical, 192 words. Audio is the user's 49.63s Crypluv
recording (md5-identical to the V1 voice file). Intra-sentence word timings are
syllable-weighted estimates; sentence boundaries are real.
