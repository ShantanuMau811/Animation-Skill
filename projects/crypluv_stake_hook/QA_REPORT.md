# QA report — Crypluv: Kuch Alag Karne Ka Time Hai (Stake hook cut)

Project: `projects/crypluv_stake_hook/` · Format: 9:16, 1080x1920, 25fps · 83.15s
Source: user-supplied VO `voice.mp3` (uploaded to repo, commit `4a7dcaf`), 28 shots.
Opening casino/betting phone uses the user-supplied Stake logo (`art/stake_logo.png`).

## Gates
- `captions.py`: 227 words, 59 cues — QA 0 critical / 0 major / 7 minor
  (READ_TOO_FAST on fast narration stretches; timings from audio envelope).
- `timeline.py --retime`: all 28 shots retimed to spoken word starts; final
  report 0 major (3 info SFX-in-pause notes only).
- Engine `check()`: clean. SFX plan: 19 events, all library sounds exist.
- `qc.py` on `final.mp4`: **PASS** — dimensions 1080x1920, duration 83.16s vs
  voice 83.15s, audio present (max -4.4 dB, mean -21.9 dB), 0 black frames,
  0 frozen cuts, mux lag +0.00s, caption-sync QA clean on extracted audio.
- Visual QA: 3 storyboard boards (28 shots) reviewed at full size; hood-scale
  mismatch and card occlusions fixed in two passes. Frame extracts in
  `qc_frames_check.jpg`.

## Deliverables
- `final.mp4` — 83.15s, voice + SFX mix, karaoke captions burned in.
- `thumbnail_1.jpg` — "ACCOUNT PHIR ZERO?" (Stake phone + shocked Crypluv).
- `thumbnail_2.jpg` — "KUCH ALAG KARNE KA TIME HAI" (Crypluv thumbs-up).
