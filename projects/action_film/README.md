# Last Courier — action short (32s, 9:16)

Silent action short: a courier in a red hoodie races a glowing package
through the city while a villain in black chases him. No voiceover by
design (narration is user-supplied in this studio) — the film carries a
synth music bed (120 BPM), library SFX and burned Hinglish beat captions.

## Story beats (8 shots × 4s)

1. **Street** — package mil gaya; hero bag lekar daudta hai, taxi/scooter cross frame.
2. **Street (follow cam)** — villain peeche aa gaya; siren + horn.
3. **Parking** — villain crates par phisla (cheeks/shock pose, bang + glass sfx).
4. **Village square** — hero bheed (market stalls) ke beech se nikalta hai.
5. **Road (follow cam)** — log par chhalang, impact fx.
6. **Yard** — hero box ke peeche chhup gaya; villain dhoondhta hai.
7. **Street** — aakhri stretch, taxi tak daud.
8. **Village square** — delivery complete; confetti + balloon, hero/woman cheer.

## How it was made

- `story.js` — engine story: run poses + path movement, `cam follow` on
  chase shots, `hold: 'bag'`, library SFX events per shot.
- Segments rendered frame-by-frame via `common.studio` (`window.frame`)
  at 25fps, 1080×1920; SFX track built with `scripts/sfx.py` from the
  engine `sfxPlan()` (siren, car-horn, door-bang/close, glass-break,
  applause, alarm-bell).
- Music bed: `pipeline_test.synth_bed` (120 BPM) mixed under SFX;
  captions burned from `captions.ass` (one beat line per shot).

## QA

- Engine `check()`: **zero errors/warnings** (`[]`).
- `final.mp4` probe: 32.00s, 1080×1920@25fps h264 + AAC mono.
- Audio: mean −21.7 dB, max −8.1 dB (no clipping).
- Contact sheet (`contact_sheet.jpg`) viewed: all 8 beats read clearly,
  captions legible, no overlap.

## Files

- `final.mp4` — finished film
- `story.js` — storyboard/source (re-renderable via the studio pipeline)
- `captions.ass`, `contact_sheet.jpg`, `film_report.json` — caption/QA evidence

If a voiceover is recorded later, supply it and the studio retime/caption
pipeline will lock shots and karaoke captions to it.
