# Crypluv — remake storyboard (PENDING APPROVAL)

Status: **not rendered**. Awaiting user approval of the storyboard and the caption style.
Do not render `final.mp4` until approved.

- 34 shots, 49.6 s, average 1.46 s/shot. Cuts follow `voice.json` sentence timings.
- Crypluv appears in ~38% of shots. The rest: factory conveyor, tear, phone UI,
  slot-machine UI (777 / 77-), glowing doorway, blueprint, colour bars, waveform,
  notification stack, classroom board, ecosystem icons, sticky-note wall,
  RULES book, shop, forest + trophy. Cameras: wide, OTS, tracking, push-ins.
- `filmBars: .055`. Captions ON: `captions.json` (192 words, 49 cues, max 2 lines)
  from `voice.json` estimated timings (`words_est`); `captions.ass` exported alongside.
  Preview: `captions_preview.jpg` (real engine frames).
- Boards: `storyboard/board_01.jpg` … `board_04.jpg` (real frames, captions burned in).
- Thumbnails: `thumbnail_1.jpg` … `thumbnail_3.jpg` (regenerated for the remake).
- V1 (`projects/alex-game/`, rendered `final.mp4`) is untouched.

To render after approval: `python3 scripts/render.py projects/alex-game-remake`
(captions burned in by default; `--no-captions` to render clean).
