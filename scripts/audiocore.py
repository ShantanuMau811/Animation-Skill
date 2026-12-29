#!/usr/bin/env python3
"""audiocore.py - audio-first timing for captions (no ML models, numpy + stdlib only).

Loads PROJECT/voice.wav, builds an energy/VAD map of the real recording, and anchors
script words to actual speech events: onsets/offsets, pauses between word groups, and
envelope nuclei (vowel-energy peaks). Word timing methods are tagged honestly:

  'asr'          word timestamps came from a speech model (voice.json 'words')
  'audio-pause'  word sits at a real speech chunk edge (pause-anchored)
  'audio-env'    boundary placed by envelope nuclei inside a speech chunk
  'audio-linear' syllable-proportional inside a real speech chunk (audio-bounded fallback)
  'estimated'    no audio available; syllable-uniform estimate (legacy behaviour)

Also provides qa_captions(): measures an existing captions.json against the audio
(early words, stale-in-silence, overlaps, dangling past speech end, missing/dup words).
"""
import json, os, re, wave
import numpy as np

HOP = 0.01  # 10 ms frames


def load_audio(path):
    """Any sample-rate/channels int16 wav -> (mono float32 array @16k, 16000)."""
    w = wave.open(path)
    n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n)
    w.close()
    if sw == 2:
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        x = np.frombuffer(raw, np.int32).astype(np.float32) / 2147483648.0
    elif sw == 1:
        x = (np.frombuffer(raw, np.uint8).astype(np.float32) - 128) / 128.0
    else:
        raise ValueError(f'unsupported sample width {sw}')
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    if sr != 16000:
        k = max(1, int(round(sr / 16000)))
        if k > 1 and abs(sr / k - 16000) < 1:  # exact decimation (48k -> 16k)
            x = np.convolve(x, np.ones(k) / k, 'same')[::k]
            sr = 16000
        else:  # generic case: smooth then linear-resample
            kk = max(1, k // 2)
            if kk > 1:
                x = np.convolve(x, np.ones(kk) / kk, 'same')
            m = int(len(x) * 16000 / sr)
            x = np.interp(np.arange(m) * sr / 16000.0, np.arange(len(x)), x).astype(np.float32)
            sr = 16000
    return x, sr


class AudioMap:
    """Energy/VAD map of one wav file, 100 frames per second."""

    def __init__(self, path):
        x, sr = load_audio(path)
        self.sr = sr
        self.dur = len(x) / sr
        hop = int(sr * HOP)
        win = int(sr * 0.025)
        n = max(0, (len(x) - win) // hop + 1)
        if n == 0:
            raise ValueError(f'audio too short: {path}')
        # frame RMS without materialising a huge strided copy path
        idx = np.arange(n)[:, None] * hop + np.arange(win)[None, :]
        idx = np.minimum(idx, len(x) - 1)
        r = np.sqrt((x[idx] ** 2).mean(1) + 1e-12)
        k = np.ones(5) / 5
        r = np.convolve(r, k, 'same')
        db = 20 * np.log10(r + 1e-9)
        hi = np.percentile(db, 90)
        lo = np.percentile(db, 4)
        self.th = max(hi - 26, lo + min(10, (hi - lo) * .3))
        self.env = np.clip(r / (np.percentile(r, 93) + 1e-12), 0, 1)
        self.vad = db >= self.th
        self.n = n
        self._segs = None
        self._pauses = None

    def t(self, frame):
        return frame * HOP

    def segments(self):
        """Speech runs, merging gaps < 60 ms and dropping runs < 40 ms."""
        if self._segs is not None:
            return self._segs
        segs, i = [], 0
        v = self.vad
        while i < self.n:
            if v[i]:
                j = i
                while j < self.n and v[j]:
                    j += 1
                segs.append([self.t(i), self.t(j)])
                i = j
            else:
                i += 1
        merged = []
        for s in segs:
            if s[1] - s[0] < 0.04:
                continue
            if merged and s[0] - merged[-1][1] < 0.06:
                merged[-1][1] = s[1]
            else:
                merged.append(list(s))
        self._segs = merged
        return merged

    def pauses(self, min_dur=0.07):
        """Silence runs >= min_dur strictly between first and last speech."""
        if self._pauses is not None:
            return self._pauses
        segs = self.segments()
        out = []
        if len(segs) > 1:
            for a, b in zip(segs, segs[1:]):
                if b[0] - a[1] >= min_dur:
                    out.append([round(a[1], 3), round(b[0], 3)])
        self._pauses = out
        return out

    def trim(self, a, b, search=0.4):
        """Actual speech onset/offset for span [a, b].

        Onset: start of the first segment ending after a-0.05 (never a previous
        sentence's segment); spans cutting into speech keep a. Offset mirrors this.
        `search` kept for signature compatibility (windows are tight by design so
        neighbouring sentences can never claim each other's audio).
        """
        segs = self.segments()
        if not segs:
            return a, b
        onset = a
        for s, e in segs:
            if e > a - 0.05:
                onset = s if s >= a - 0.05 else a
                break
        offset = b
        for s, e in reversed(segs):
            if s < b + 0.05:
                offset = e if e <= b + 0.05 else b
                break
        onset = min(onset, b)
        offset = max(offset, onset)
        return round(float(onset), 3), round(float(offset), 3)

    def nuclei(self, a, b, min_dist=0.07):
        """Envelope peak times (vowel-ish nuclei) inside [a, b]."""
        i0 = max(0, int(a / HOP))
        i1 = min(self.n, int(b / HOP) + 1)
        if i1 - i0 < 3:
            return []
        env = self.env[i0:i1].copy()
        top = np.percentile(env, 90)
        thr = max(0.18, 0.45 * top)
        peaks = []
        for i in range(1, len(env) - 1):
            if env[i] >= thr and env[i] >= env[i - 1] and env[i] >= env[i + 1]:
                lo = max(0, i - 3)
                hi = min(len(env), i + 4)
                if env[i] >= env[lo:hi].max() - 1e-9:
                    peaks.append((env[i], i))
        peaks.sort(reverse=True)
        chosen = []
        md = max(1, int(min_dist / HOP))
        for val, i in peaks:
            if all(abs(i - c) >= md for c in chosen):
                chosen.append(i)
        return sorted(round(self.t(i0 + i), 3) for i in chosen)

    def vad_fraction(self, a, b):
        i0 = max(0, int(a / HOP))
        i1 = min(self.n, max(i0 + 1, int(b / HOP)))
        return float(self.vad[i0:i1].mean()) if i1 > i0 else 0.0


def syl_count(w):
    """Syllable estimate for Latin and Devanagari tokens (lowercase assumed not required)."""
    if re.search(r'[\u0900-\u097F]', w):  # Devanagari: vowel signs + independent vowels
        signs = len(re.findall(r'[\u093E-\u094C\u0949-\u094C\u093C\u094D]', w))
        indep = len(re.findall(r'[\u0905-\u0914]', w))
        return max(1, signs + indep)
    return max(1, len(re.findall(r'[aeiouy]+', w.lower())))


def _interp_nuclei(ns, f):
    """Time at syllable-fraction f across nuclei list ns (f in 0..1)."""
    if not ns:
        return None
    if len(ns) == 1:
        return ns[0]
    pos = f * (len(ns) - 1)
    i = int(pos)
    if i >= len(ns) - 1:
        return ns[-1]
    return ns[i] + (pos - i) * (ns[i + 1] - ns[i])


def align_sentence(am, words, a, b):
    """Anchor one sentence's words to the audio inside span [a, b].

    Returns list of dicts {w, t0, t1, m}. Monotonic, clamped to real speech.
    """
    if not words:
        return []
    onset, offset = am.trim(a, b)
    if offset - onset < 0.05:
        onset, offset = a, b
    # speech chunks = span minus internal pauses >= 70 ms
    cuts = [(p[0], p[1]) for p in am.pauses() if p[1] > onset + 0.03 and p[0] < offset - 0.03]
    chunks = []
    cur = onset
    for ps, pe in cuts:
        if ps > cur + 0.04:
            chunks.append([cur, ps])
        cur = max(cur, pe)
    if offset > cur + 0.04:
        chunks.append([cur, offset])
    if not chunks:
        chunks = [[onset, offset]]
    syls = [syl_count(w) for w in words]
    total_syl = sum(syls) or 1
    # assign words to chunks by speech-time fraction of the word centre
    chunk_durs = [max(0.01, e - s) for s, e in chunks]
    tot_dur = sum(chunk_durs) or 1
    bounds = [0.0]
    for d in chunk_durs:
        bounds.append(bounds[-1] + d / tot_dur)
    assign = []
    acc = 0
    for w, sc in zip(words, syls):
        fc = (acc + 0.5 * sc) / total_syl
        ci = 0
        while ci < len(chunks) - 1 and fc > bounds[ci + 1]:
            ci += 1
        assign.append(ci)
        acc += sc
    # guarantee monotonic non-decreasing assignment and >=1 word per early chunk where possible
    for i in range(1, len(assign)):
        assign[i] = max(assign[i], assign[i - 1])
    out = []
    for ci, (cs, ce) in enumerate(chunks):
        idxs = [i for i, c in enumerate(assign) if c == ci]
        if not idxs:
            continue
        csyl = sum(syls[i] for i in idxs) or 1
        ns = am.nuclei(cs, ce)
        use_env = len(ns) >= max(2, 0.55 * csyl) and len(idxs) > 1
        pre_pause = ci > 0
        accs = 0
        for k, i in enumerate(idxs):
            if k == 0:
                t0 = cs
            else:
                f = accs / csyl
                if use_env:
                    t0 = _interp_nuclei(ns, f)
                    if t0 is None or t0 <= cs or t0 >= ce:
                        t0 = cs + (ce - cs) * f
                else:
                    t0 = cs + (ce - cs) * f
            accs += syls[i]
            if k == len(idxs) - 1:
                t1 = ce
            else:
                f = accs / csyl
                if use_env:
                    t1 = _interp_nuclei(ns, f)
                    if t1 is None or t1 <= cs or t1 >= ce:
                        t1 = cs + (ce - cs) * f
                else:
                    t1 = cs + (ce - cs) * f
            at_edge = (k == 0 and pre_pause) or (k == len(idxs) - 1 and ci < len(chunks) - 1)
            method = 'audio-pause' if at_edge else ('audio-env' if use_env else 'audio-linear')
            out.append({'w': words[i], 't0': round(float(t0), 3), 't1': round(float(max(t1, t0 + 0.03)), 3), 'm': method})
    # monotonic clamp pass
    for i in range(1, len(out)):
        if out[i]['t0'] < out[i - 1]['t0']:
            out[i]['t0'] = out[i - 1]['t0']
        if out[i]['t1'] <= out[i]['t0']:
            out[i]['t1'] = round(out[i]['t0'] + 0.03, 3)
    out.sort(key=lambda d: d['t0'])
    for d in out:  # per-word confidence from local audio evidence (not a probability of correctness)
        base = {'audio-pause': 0.92, 'audio-env': 0.82, 'audio-linear': 0.68}.get(d['m'], 0.5)
        vf = am.vad_fraction(d['t0'], d['t1'])
        if vf < 0.5:
            base -= 0.35
        elif vf < 0.75:
            base -= 0.15
        dps = (d['t1'] - d['t0']) / max(1, syl_count(d['w']))
        # >25 syl/s is near-physically implausible and usually means a misplaced
        # boundary. (Audit 2026-12-29: remake speaker median is 12.4 syl/s, p90 16.9,
        # so the previous >16.7 syl/s penalty fired on ~15% of normal words.)
        if dps < 0.04 or dps > 0.9:
            base -= 0.15
        d['conf'] = round(max(0.05, min(0.98, base)), 2)
    return out


def repair_spans(sents):
    # Fix degenerate (<0.1s) sentence spans produced by the voice splitter.
    # Such a span cannot contain its words (audit found one: 0.01s for a 6-word
    # sentence, which placed its words inside the preceding pause). Redistribute
    # the affected 3-sentence group syllable-proportionally between the group
    # start and the third sentence's end. captions.py delegates here.
    def _w(t):
        return re.findall(r"[^\W_]+(?:'[^\W_]+)?", t, flags=re.UNICODE)
    out = [list(s) for s in sents]
    for i in range(len(out)):
        a, b, s = out[i]
        if b - a >= 0.1 or i + 2 > len(out) - 1:
            continue
        lo, hi = a, out[i + 2][1]
        grp = [out[i][2], out[i + 1][2], out[i + 2][2]]
        allw = [w for t in grp for w in _w(t)]
        tot = sum(syl_count(w) for w in allw) or 1
        done = 0
        for j, t in enumerate(grp):
            acc = sum(syl_count(w) for w in _w(t))
            out[i + j] = [round(lo + (hi - lo) * done / tot, 2), round(lo + (hi - lo) * (done + acc) / tot, 2), t]
            done += acc
    return out


def align_project(P, sentences, wav_path):
    """Align all sentences [start, end, text] to PROJECT audio. Returns (words, stats).

    words: list of [t0, t1, word, sentence_index, method]
    """
    am = AudioMap(wav_path)
    words = []
    for si, (a, b, text) in enumerate(sentences):
        ws = re.findall(r"[^\W_]+(?:'[^\W_]+)?", text, flags=re.UNICODE)
        for d in align_sentence(am, ws, float(a), float(b)):
            words.append([d['t0'], d['t1'], d['w'], si, d['m'], d.get('conf', 0.5)])
    prev_t0 = 0.0
    for w in words:  # global monotonic safety net (adjacent spans must never interleave)
        if w[0] < prev_t0:
            w[0] = prev_t0
        if w[1] <= w[0]:
            w[1] = round(w[0] + 0.03, 3)
        prev_t0 = w[0]
    from collections import Counter
    cnt = Counter(w[4] for w in words)
    anchored = sum(v for k, v in cnt.items() if k.startswith('audio'))
    confs = [w[5] for w in words]
    stats = {'aligner': 'audiocore-1 (VAD + pauses + envelope nuclei)',
             'audio_duration': round(am.dur, 3),
             'pauses_found': len(am.pauses()),
             'methods': dict(cnt),
             'audio_anchored_pct': round(100.0 * anchored / max(1, len(words)), 1),
             'mean_conf': round(sum(confs) / max(1, len(confs)), 2),
             'low_conf_words': sum(1 for c in confs if c < 0.6),
             'tiers': {'A_phonetic_forced_alignment': 0,
                       'B_audio_anchored_estimate': sum(1 for w in words if w[4] in ('audio-pause', 'audio-env')),
                       'C_interpolated': sum(1 for w in words if w[4] in ('audio-linear', 'estimated'))}}
    return words, stats, am


def _norm_list(words):
    return [re.sub(r'[^a-z0-9]', '', w.lower()) for w in words]


def qa_captions(capdoc, voice, am, expected_words=None):
    """Measure captions against the audio map. Returns problems + counts + ok flag."""
    problems = []
    cues = capdoc.get('cues', [])
    dur = am.dur if am else float(voice.get('length', 0) or 0)
    flat = []
    for ci, c in enumerate(cues):
        lines = c.get('lines', [])
        ws = [w for ln in lines for w in ln]
        flat += [w['w'] for w in ws]
        if len(lines) > 2:
            problems.append({'cue': ci, 'type': 'LINES_GT2', 'sev': 'Major', 'detail': f'{len(lines)} lines'})
        for ln in lines:
            txt = ' '.join(w['w'] for w in ln)
            if len(txt) > 26:
                problems.append({'cue': ci, 'type': 'LINE_TOO_LONG', 'sev': 'Minor', 'detail': f'{len(txt)} chars: {txt!r}'})
        if ws:
            w0, w1 = ws[0]['t0'], ws[-1]['t1']
            if am is not None:
                onset, offset = am.trim(w0, w1)
                if w0 < onset - 0.10:
                    sev = 'Major' if onset - w0 > 0.25 else 'Minor'
                    problems.append({'cue': ci, 'type': 'EARLY_START', 'sev': sev, 'detail': f'cue starts {onset-w0:.2f}s before speech onset'})
                tail = c['t1'] - w1
                if tail > 0.35 and am.vad_fraction(w1, c['t1']) < 0.2:
                    sev = 'Major' if tail > 0.6 else 'Minor'
                    problems.append({'cue': ci, 'type': 'STALE_IN_PAUSE', 'sev': sev, 'detail': f'caption held {tail:.2f}s into silence after last word'})
                for w in ws:
                    for ps, pe in am.pauses():
                        if w['t0'] >= ps and w['t1'] <= pe and pe - ps >= 0.15:
                            problems.append({'cue': ci, 'type': 'WORD_IN_PAUSE', 'sev': 'Major', 'detail': f"word {w['w']!r} timed inside pause {ps}-{pe}"})
                            break
            disp = c['t1'] - c['t0']
            if disp < 0.35:
                problems.append({'cue': ci, 'type': 'SHORT_DISPLAY', 'sev': 'Minor', 'detail': f'displayed {disp:.2f}s'})
            chars = sum(len(w['w']) + 1 for w in ws)
            if disp > 0 and chars / disp > 26:
                problems.append({'cue': ci, 'type': 'READ_TOO_FAST', 'sev': 'Minor', 'detail': f'{chars/disp:.0f} chars/s'})
            low = [w for w in ws if w.get('conf', 1) < 0.6]
            if low:
                problems.append({'cue': ci, 'type': 'LOW_CONFIDENCE', 'sev': 'Major' if any(w.get('conf', 1) < 0.45 for w in low) else 'Minor',
                                 'detail': f"{len(low)} uncertain word(s): " + ', '.join(f"{w['w']}({w.get('conf')})" for w in low[:3])})
        if c['t1'] > dur + 0.02:
            problems.append({'cue': ci, 'type': 'PAST_SPEECH_END', 'sev': 'Critical', 'detail': f'cue ends {c["t1"]:.2f}s, audio ends {dur:.2f}s'})
        if ci + 1 < len(cues) and c['t1'] > cues[ci + 1]['t0'] + 0.001:
            ov = c['t1'] - cues[ci + 1]['t0']
            problems.append({'cue': ci, 'type': 'OVERLAP', 'sev': 'Major' if ov > 0.05 else 'Minor', 'detail': f'overlaps next cue by {ov:.2f}s'})
    if expected_words:
        got, exp = _norm_list(flat), _norm_list(expected_words)
        if got != exp:
            i = next((k for k in range(min(len(got), len(exp))) if got[k] != exp[k]), min(len(got), len(exp)))
            problems.append({'cue': None, 'type': 'WORD_MISMATCH', 'sev': 'Critical',
                             'detail': f'word stream differs from transcript at index {i}: captions {got[max(0,i-2):i+3]} vs transcript {exp[max(0,i-2):i+3]} (lens {len(got)}/{len(exp)})'})
    from collections import Counter
    counts = Counter(p['sev'] for p in problems)
    ok = counts.get('Critical', 0) == 0 and counts.get('Major', 0) == 0
    return {'ok': ok, 'counts': dict(counts), 'n_problems': len(problems), 'problems': problems}
