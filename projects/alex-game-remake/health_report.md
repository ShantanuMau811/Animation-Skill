# Health report - projects/alex-game-remake

Critical 0 | Major 1 | Minor 1

- [Major] CAPTION_SYNC_MAJOR: caption QA: {'Minor': 40, 'Major': 1} - see sync_report.json (safe repair: regen-captions)
- [Minor] VOICE_JSON_STALE: voice.json predates current analyser (no words_est); captions use audiocore instead
  Proposal (not auto-applied): Optional: re-run analyze_voice.py PROJECT voice.mp3 to refresh voice.json (same audio, same sentences).
