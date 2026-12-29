# QC report - projects/alex-game-remake/final.mp4

Verdict: PASS (0 critical failures)

- PASS [exists] projects/alex-game-remake/final.mp4 14.6 MB
- PASS [dimensions] 1080x1920 (expected 1080x1920 for 9:16)
- PASS [duration] video 49.64s vs voice 49.63s
- PASS [audio_stream] audio stream present
- PASS [audio_level] max -3.4 dB, mean -22.4 dB
- PASS [no_black_frames] 0 black frame(s) at shot middles
- PASS [no_frozen_cuts] 0 suspected frozen cut(s)
- PASS [mp4_caption_sync] QA on MP4-extracted audio: {'Minor': 40, 'Major': 1} (SFX in the mix can add Minor notes)
- PASS [mux_lag] MP4 audio lag vs voice.wav: +0.00s
- FAIL [caption_sync_qa] captions QA counts {'Minor': 40, 'Major': 1} (source: audio-envelope alignment (audiocore: VAD + pauses + nuclei))

## Needs human eyes
- Visual relevance of each shot to its narration line (boards were approved pre-render; spot-check final.mp4)
- Caption word-highlight timing feel at fast passages (QA bounds are numeric, feel is human)
