# Five Skills Reel — Midnight Studio remake

49s vertical explainer rebuilt in this studio's own **midnight-studio**
style (deep indigo stage, spotlight cone, glowing podium, robot mascot,
bottom skill-tracker), using the **exact same audio track** as the
user-supplied reference (`Reference.mp4`, uploaded to `main` in commit
`ea7c249`).

## What changed vs the reference

- Beige curtain + blue podium → dark studio stage with dotted grid,
  spotlight sway, accent glow per skill and a small bot mascot.
- Same Hinglish script, but captions are karaoke-highlighted word-by-word
  and upcoming words stay dimmed until spoken.
- Each skill gets its own colour and animated stage object: falling
  chess pieces (hook), wallet/coins (2027), film strips + scissors
  (FFmpeg), morphing page→video card (HyperFrames), microphone +
  timestamp grid + caption card (Whisper), bouncing TEXT/CARD cards and
  a drawing chart (GSAP), code window → rotating cube → city/river/game
  (Three.js), gift-box twist, then COMMENT / DM / FOLLOW cards.
- Bottom tracker fills 1–5 as each skill completes.

## Audio (identical by design)

`reference_audio.m4a` is a stream copy of the reference audio — no
re-encode, no level change. Verified: final and reference both measure
mean −16.9 dB / max −0.8 dB.

Scene timings in `page.html` were matched to the supplied audio with
pause-based sentence alignment (`voice.json`, 182 wpm). The page is a
deterministic `window.__frame(t)` canvas (1,230 frames @25fps,
1080×1920) rendered with `scripts/render_motion.py`, then muxed with
the reference audio.

## Files

- `final.mp4` — finished film (49.11s, 1080×1920@25fps, AAC stereo)
- `page.html` — re-renderable source (scenes, timings, painters)
- `script.txt` / `voice.json` — transcript + alignment evidence
- `reference_audio.m4a` — original soundtrack (stream copy)
- `contact_sheet.jpg` — frames pulled from the final encode
