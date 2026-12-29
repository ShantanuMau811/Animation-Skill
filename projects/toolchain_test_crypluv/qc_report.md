# QC report - projects/toolchain_test_crypluv/final.mp4

Verdict: PASS (0 critical failures)

- PASS [exists] projects/toolchain_test_crypluv/final.mp4 4.6 MB
- PASS [dimensions] 1080x1920 (expected 1080x1920 for 9:16)
- PASS [duration] video 12.48s vs voice 12.50s
- PASS [audio_stream] audio stream present
- PASS [audio_level] max -5.1 dB, mean -23.6 dB
- PASS [no_black_frames] 0 black frame(s) at shot middles
- PASS [no_frozen_cuts] 0 suspected frozen cut(s)
- PASS [mp4_caption_sync] QA on MP4-extracted audio: {} (SFX in the mix can add Minor notes)
- PASS [mux_lag] MP4 audio lag vs voice.wav: +0.00s
- PASS [caption_sync_qa] captions QA counts {} (source: audio-envelope alignment (audiocore: VAD + pauses + nuclei))

## Needs human eyes
- Visual relevance of each shot to its narration line (boards were approved pre-render; spot-check final.mp4)
- Caption word-highlight timing feel at fast passages (QA bounds are numeric, feel is human)
