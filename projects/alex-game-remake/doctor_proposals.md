# Doctor proposals (require approval)

## VOICE_JSON_STALE [Minor]
voice.json predates current analyser (no words_est); captions use audiocore instead

Proposed: Optional: re-run analyze_voice.py PROJECT voice.mp3 to refresh voice.json (same audio, same sentences).
