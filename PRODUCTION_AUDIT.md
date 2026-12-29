# Production-readiness audit - final report (2026-12-29)

Scope: independent audit of the completed SUPERBRUTAL upgrade. No working components
were rebuilt; changes were limited to confidence scoring, backup safety, QC depth,
testability (`repair_spans` moved verbatim into audiocore), and documentation
corrections. The 192-word narration and Crypluv identity were not changed.
`projects/alex-game/` (v1) untouched.

**Bottom line: not 100% production-ready, and this report does not claim it.**
The shipped remake `final.mp4` remains valid (its caption timings are byte-identical
to the current code's output), the pipeline is regression-tested, and every timing
is now labelled by how it was derived. But true phonetic word-level alignment for
Hinglish (Tier A) covers **0 of 192 words** and every Tier-A route probed in this
sandbox is BLOCKED. Re-rendering is currently gated by one flagged-low-confidence
cue that needs a human listen-check (see Open items).

## Alignment tiers (what the timestamps actually are)

| Tier | Meaning | Words (remake) |
|---|---|---|
| A - phonetic forced alignment | boundaries from a pronunciation-model aligner (MFA/WhisperX class) | **0** |
| B - audio-anchored estimate | word/chunk edge snapped to a real pause or envelope nucleus in the recording | 66 (`audio-pause` 16 + `audio-env` 50) |
| C - interpolated estimate | syllable-proportional inside a real speech chunk (chunk edges are audio-true) | 126 (`audio-linear`) |
| estimated (no audio) | syllable-uniform fallback, no recording consulted | 0 (audio path used) |

faster-whisper timestamps, if ever available, are cross-attention DTW estimates:
**Tier B, never Tier A**. `captions.py` tags them `asr` and says so in its source label.

## VERIFIED (evidence in repo)

1. **End-to-end identity** - 192 words identical across script.txt, voice transcript,
   captions.json and story.js; Crypluv (not Alex) in narration/captions.
2. **Caption timings unchanged by audit patches** - regenerated captions.json word
   times are identical to the committed `a4882e0` captions that were rendered into
   `final.mp4` (checked programmatically, word-by-word). The `repair_spans` move and
   confidence recalibration changed labels/scores only, not timings.
3. **Regression suite 9/9 PASS** (`tests/run_log.txt`, ~2s): fast/slow Hinglish vs
   synthetic ground truth, 1.4s pause handling, mixed Latin/Devanagari tokens,
   punctuation breaks, duration-vs-estimate stretch, QA detection of a planted
   +0.9s shift, doctor repair of planted errors, **new** test_8 (real-audio
   hand-annotated ground truth) and **new** test_9 (doctor backup safety).
4. **Real-audio boundary accuracy** (test_8 vs `tests/ground_truth_remake.json`):
   39 annotated boundaries, **MAE 39ms, max 124ms**. Annotation method: waveform
   inspection (VAD segments, pause edges, envelope nuclei) with ~±60ms analyst
   uncertainty - not listening-based, not aligner output (see provenance in the GT file).
5. **Fast-speech accuracy** (independent texts, `tests/accuracy_log.txt`): MAE 30ms,
   100% of word starts within 120ms.
6. **Exported MP4 verified directly, not just intermediates** (`qc.py` now extracts
   the MP4's own audio track): 1080x1920, 49.64s, audio present (max -3.4 dB),
   0 black / 0 frozen frames at shot middles, caption QA on the extracted track
   matches captions QA (SFX in the mix does not corrupt it), **mux lag +0.00s**
   (cross-correlation vs voice.wav). Verdict PASS.
7. **Automatic repair cannot silently overwrite originals** (test_9): `doctor --repair`
   writes `story.js.bak-doctor-<timestamp>` (verbatim pre-repair original, asserted
   byte-equal) and `captions.*.bak-doctor` before touching anything; risky items go to
   proposals only. No user asset is deleted by any tool.
8. **Degenerate-span bug found and guarded**: `voice.json` S14 span is 0.01s
   (17.83-17.84) for a 6-word sentence. Production path repairs it via
   `audiocore.repair_spans` ('Uske' correctly at 17.99 = segment start after pause
   17.59-17.99); test_8 now exercises the production path and includes an S14 onset
   bound that fails if repair is bypassed. (ERROR_LOG DATA-002.)
9. **Render gate works**: `doctor --preflight` on the remake exits 3 (1 Major:
   LOW_CONFIDENCE cue 23) - uncertain boundaries are flagged, not hidden.
   Timeline: 0 Major, 2 known Minor drifts.

## ESTIMATED (labelled as such in captions.json - treat accordingly)

- All 192 word boundaries: Tier B/C above. Inside fast chunks, ±100-200ms error on
  individual words remains possible (GT max observed 124ms).
- **Slow speech**: independent synthetic check (0.38s/syllable) gave MAE 112ms but
  only **58% of word starts within 120ms** (p95 220ms). The earlier ">=85% within
  120ms at both tempos" claim is corrected in TEST_REPORT.md: it holds for the
  in-suite cases and for fast speech, not as a general slow-speech guarantee.
- Per-word `conf` scores are a local-evidence heuristic (method base 0.92/0.82/0.68,
  VAD-fraction and syllable-rate penalties), **not** a calibrated probability: on the
  GT sample, mid-range conf (0.67-0.92) did not predict error magnitude, and the slow
  synthetic case scored mean_conf 0.82 despite its 112ms MAE.
- S14 internal word boundaries: not annotatable from waveform inspection (fast
  continuous speech); only its onset is ground-truthed.

## UNVERIFIED (needs human / machine time this audit did not have)

- **Cue 23 'ke' (21.68s, conf 0.33)**: its window is 86% below VAD threshold - a very
  quiet 66ms schwa or a ~50-100ms misplacement; neighbors are pause/env-anchored, so
  perceptual impact is likely nil, but only listening settles it. This single Major
  is why preflight exits 3. Recommendation: listen-check that word; if it sounds
  right, the fix is a policy decision (threshold/override) for the user to approve -
  not a silent code change.
- Burned-in caption text was verified by viewing extracted MP4 frames at
  t=1.2/18.3/41.0s (pre-audit render; timings unchanged since). No OCR pass exists.
- Devanagari alignment on **real** audio (synthetic tokens only; the remake script is
  Latin Hinglish). `syl_count` handles Devanagari; boundary quality there is unmeasured.
- `timeline.py --retime` on a real project (tested on synthetic projects only; the
  remake's 2 Minor drifts were left as-is).

## BLOCKED (probed 2026-12-29, see ERROR_LOG ENV-001)

Tier-A phonetic forced alignment for Hinglish, in this sandbox:
- pocketsphinx 5.1.1: `Alignment` constructs but **segfaults on iteration (exit 139)**;
  its CMU dictionary is English-only (Hinglish OOV regardless).
- MFA 3.4.5 pip build: CLI dies `ModuleNotFoundError: _kalpy`; `kalpy` is not on PyPI.
  Realistic route: **conda-forge MFA on the render machine** (models via GitHub).
- espeak-ng 1.52.0 release: APK/MSI assets only, no Linux binary.
- faster-whisper: installs, but model download fails (huggingface.co unreachable from
  here, TLS EOF) - and would only be Tier B anyway.
- WhisperX/torch: same hub/GPU constraints; heavy for the target i5-7200U machine.

## Audit checklist vs the 10 requested steps

1. Reports inspected - done; wording corrected where they overstated (forced
   alignment, 120ms coverage, QA counts).
2. Claims re-verified with reproducible code + logs - `tests/run_log.txt`,
   `tests/accuracy_log.txt`, `sync_report.json`, `health_report.md`, `qc_report.md`,
   `timeline_report.md` in the remake project folder.
3. Tier separation - table above; `sync_report.json` carries per-tier counts (A=0).
4. Hinglish forced-alignment investigation incl. Devanagari - BLOCKED section;
   no route faked. Devanagari counted correctly by `syl_count` (synthetic-verified).
5. Confidence scores + uncertainty flags - DONE (`conf` per word in captions.json;
   LOW_CONFIDENCE QA: cue 23 Major; 7 cues flagged in total, 8 words below 0.6).
6. Ground-truth comparison test - DONE (test_8 + `tests/ground_truth_remake.json`).
7. 120ms claim independently re-verified - DONE, with correction (ESTIMATED section).
8. Exported MP4 itself verified - DONE (extracted-audio QA + mux lag in `qc.py`).
9. Repair overwrite safety - DONE behaviorally (test_9 verbatim backups).
10. Full regression after changes - DONE (9/9, plus doctor/timeline/qc rerun).

## Open items for the user

1. Listen-check cue 23 'ke' (~21.7s in `final.mp4`); decide threshold policy if the
   render gate should pass. Until then, re-renders are blocked by design (exit 3) -
   `--approve-warnings` exists in render.py if you explicitly want to override.
2. If Tier-A alignment is wanted: approve installing conda-forge MFA (or WhisperX)
   on your machine; Hinglish acoustic model + PronLex-style lexicon still needed for
   Devanagari/code-mixed words. Expected gain: Tier C (126 words) boundaries become
   phonetic; Tier B already audio-true at chunk edges.
3. Slow-spoken future recordings: expect word-boundary error up to ~±220ms (p95) with
   envelope alignment; a speech-model (Tier B) pass would help most there.

Known cosmetic issue (not a sync/audit blocker): running the test suite appends
doctor's auto-log entries for temp projects into root ERROR_LOG.md/FIX_HISTORY.md
(doctor logs to repo root by design). Harmless, slightly noisy.
