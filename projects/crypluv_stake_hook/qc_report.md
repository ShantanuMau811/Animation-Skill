# QC report - projects/crypluv_stake_hook/final.mp4

Verdict: PASS (0 critical failures)

- PASS [exists] projects/crypluv_stake_hook/final.mp4 22.2 MB
- PASS [dimensions] 1080x1920 (expected 1080x1920 for 9:16)
- PASS [duration] video 83.16s vs voice 83.15s
- PASS [audio_stream] audio stream present
- PASS [audio_level] max -4.4 dB, mean -21.9 dB
- PASS [no_black_frames] 0 black frame(s) at shot middles
- PASS [no_frozen_cuts] 0 suspected frozen cut(s)
- PASS [mp4_caption_sync] QA on MP4-extracted audio: {'Minor': 7} (SFX in the mix can add Minor notes)
- PASS [mux_lag] MP4 audio lag vs voice.wav: +0.00s
- PASS [caption_sync_qa] captions QA counts {'Minor': 7} (source: audio-envelope alignment (audiocore: VAD + pauses + nuclei))

## Needs human eyes
- Visual relevance of each shot to its narration line (boards were approved pre-render; spot-check final.mp4)
- Caption word-highlight timing feel at fast passages (QA bounds are numeric, feel is human)
