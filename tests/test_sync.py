#!/usr/bin/env python3
"""Acceptance tests for the audio-first caption sync system (audiocore + captions.py + doctor.py).

Synthetic speech-like audio: harmonic bursts with syllable-shaped envelopes and known
ground-truth word times, so alignment accuracy is measurable. Run:
    python3 -m unittest discover -s tests -v
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile, unittest, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import numpy as np
import audiocore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 16000


def synth_sentence(x, start, words, base=0.16, gap=0.04, long_pause=None):
    """Append syllable bursts for words; return (end_time, ground_truth [(w,t0,t1)])."""
    rng = np.random.default_rng(11)
    t = start
    gt = []
    for wi, w in enumerate(words):
        ns = audiocore.syl_count(w)
        dur = max(0.12, base * ns)
        w0 = t
        for j in range(ns):
            s0 = t + dur * j / ns
            sd = dur / ns
            n = int(sd * SR)
            tt = np.arange(n) / SR
            env = (0.25 + 0.75 * np.sin(np.pi * np.arange(n) / max(1, n)) ** 1.5)
            sig = np.zeros(n)
            for fh in (110, 220, 330, 440):
                sig += np.sin(2 * np.pi * fh * tt) / (fh / 110)
            sig = sig / sig.max() * 0.55 * env + rng.normal(0, 0.03, n) * env
            a = int(s0 * SR)
            x[a:a + n] += sig
        t += dur
        gt.append((w, round(w0, 3), round(t, 3)))
        t += long_pause[1] if (long_pause and long_pause[0] == wi) else gap
    return t, gt


def build_project(d, sentences):
    """sentences: [{text, base, gap, long_pause:(word_idx, secs)|None}] -> gt list.
    Writes script.txt, voice.json, voice.wav into dir d (a temp project)."""
    os.makedirs(d, exist_ok=True)
    total_words = []
    for s in sentences:
        total_words += re.findall(r"[^\W_]+(?:'[^\W_]+)?", s['text'], flags=re.UNICODE)
    est = sum(max(0.12, s['base'] * audiocore.syl_count(w)) + s['gap']
              for s in sentences for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", s['text'], flags=re.UNICODE))
    total = est + 2.0
    x = np.zeros(int(total * SR))
    t = 0.4
    gt, spans, pauses = [], [], []
    rng_note = None
    for s in sentences:
        ws = re.findall(r"[^\W_]+(?:'[^\W_]+)?", s['text'], flags=re.UNICODE)
        s0 = t
        t, g = synth_sentence(x, t, ws, base=s['base'], gap=s['gap'], long_pause=s.get('long_pause'))
        spans.append([round(s0, 3), round(g[-1][2], 3), s['text']])
        # internal long pause records
        if s.get('long_pause'):
            wi, secs = s['long_pause']
            pauses.append([g[wi][2], round(g[wi][2] + secs, 3)])
        pauses.append([round(g[-1][2], 3), round(t, 3)])  # trailing gap before next sentence
        gt += g
        t += 0.45
    dur = t + 0.3
    x = x[:int(dur * SR)]
    wav_path = os.path.join(d, 'voice.wav')
    w = wave.open(wav_path, 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()
    json.dump({'length': round(dur, 3), 'speech': [spans[0][0], spans[-1][1]], 'method': 'synthetic test',
               'pauses': pauses, 'sentences': spans, 'words': [], 'words_est': [],
               'env': []}, open(os.path.join(d, 'voice.json'), 'w'), ensure_ascii=False)
    open(os.path.join(d, 'script.txt'), 'w', encoding='utf-8').write(' '.join(s['text'] for s in sentences))
    return gt, spans


def run_captions(d, *extra):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'captions.py'), d, *extra],
                       capture_output=True, text=True, timeout=300)
    return r


def flat_words(capdoc):
    return [w for c in capdoc['cues'] for ln in c['lines'] for w in ln]


class TestAudioAlignment(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='syncproj_')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_1_fast_and_slow_hinglish(self):
        d = os.path.join(self.tmp, 'p1')
        gt, spans = build_project(d, [
            {'text': 'Ruko phir wahi stickman', 'base': 0.09, 'gap': 0.03},
            {'text': 'Lekin jitna woh system ko samajhta gaya', 'base': 0.30, 'gap': 0.09},
        ])
        v = json.load(open(f'{d}/voice.json'))
        words, stats, am = audiocore.align_project(d, v['sentences'], f'{d}/voice.wav')
        self.assertEqual(len(words), len(gt))
        errs = [abs(words[i][0] - gt[i][1]) for i in range(len(gt))]
        ok = sum(e <= 0.12 for e in errs)
        self.assertGreaterEqual(ok / len(errs), 0.85, f'only {ok}/{len(errs)} starts within 120ms: {errs}')
        self.assertEqual(stats['audio_anchored_pct'], 100.0)

    def test_2_long_pause_no_stale_caption(self):
        d = os.path.join(self.tmp, 'p2')
        gt, spans = build_project(d, [
            {'text': 'Uske dimaag mein ek sawaal aaya', 'base': 0.20, 'gap': 0.05, 'long_pause': (2, 1.4)},
        ])
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cap = json.load(open(f'{d}/captions.json'))
        ws = flat_words(cap)
        pause_word_end = gt[2][2]  # 'mein' ends, then 1.4s silence
        for c in cap['cues']:
            cws = [w['w'] for ln in c['lines'] for w in ln]
            if 'mein' in cws:
                self.assertNotIn('ek', cws, 'cue spans the long pause')
                self.assertLessEqual(c['t1'], pause_word_end + 0.35, 'cue held stale into the pause')
        sr = json.load(open(f'{d}/sync_report.json'))
        self.assertEqual(sr['counts'].get('Major', 0), 0, sr['problems'][:3])

    def test_3_mixed_hindi_english_tokens(self):
        d = os.path.join(self.tmp, 'p3')
        text = 'Yeh hai Crypluv system design game experience aur कितना sach hai'
        gt, spans = build_project(d, [{'text': text, 'base': 0.22, 'gap': 0.05}])
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cap = json.load(open(f'{d}/captions.json'))
        got = [w['w'] for w in flat_words(cap)]
        self.assertEqual(got, re.findall(r"[^\W_]+(?:'[^\W_]+)?", text, flags=re.UNICODE))

    def test_4_punctuation_sentence_breaks(self):
        d = os.path.join(self.tmp, 'p4')
        gt, spans = build_project(d, [
            {'text': 'Ruko!', 'base': 0.20, 'gap': 0.05},
            {'text': 'Phir wahi stickman?', 'base': 0.20, 'gap': 0.05},
            {'text': 'Yeh hai Crypluv.', 'base': 0.20, 'gap': 0.05},
        ])
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cap = json.load(open(f'{d}/captions.json'))
        sent_of = {}
        k = 0
        for si, s in enumerate(spans):
            for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", s[2], flags=re.UNICODE):
                sent_of[k] = si
                k += 1
        idx = 0
        for c in cap['cues']:
            owners = set()
            for ln in c['lines']:
                for w in ln:
                    owners.add(sent_of[idx]); idx += 1
            self.assertEqual(len(owners), 1, f'cue mixes sentences: {[w["w"] for ln in c["lines"] for w in ln]}')

    def test_5_duration_differs_from_estimate(self):
        outs = []
        for name, base in (('normal', 0.18), ('stretched', 0.31)):
            d = os.path.join(self.tmp, name)
            gt, spans = build_project(d, [
                {'text': 'Har colour har sound har notification', 'base': base, 'gap': 0.06}])
            v = json.load(open(f'{d}/voice.json'))
            r = run_captions(d)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            cap = json.load(open(f'{d}/captions.json'))
            # captions must end at the last SPOKEN word (file may carry trailing silence),
            # and never past the audio file end
            self.assertLess(abs(cap['cues'][-1]['t1'] - gt[-1][2]), 0.45,
                            f"{name}: last cue ends {cap['cues'][-1]['t1']} vs last word {gt[-1][2]}")
            self.assertLessEqual(cap['cues'][-1]['t1'], v['length'] + 0.02)
            outs.append(cap['cues'][-1]['t1'])
        self.assertGreater(outs[1], outs[0] * 1.35)

    def test_6_qa_detects_shifted_caption(self):
        d = os.path.join(self.tmp, 'p6')
        gt, spans = build_project(d, [
            {'text': 'Phir do symbols match hue phir teesra bas zara sa chook gaya', 'base': 0.22, 'gap': 0.12}])
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cap = json.load(open(f'{d}/captions.json'))
        self.assertGreaterEqual(len(cap['cues']), 2)
        c = cap['cues'][0]
        c['t0'] = round(c['t0'] + 0.9, 2)
        c['t1'] = round(c['t1'] + 0.9, 2)
        for ln in c['lines']:
            for w in ln:
                w['t0'] = round(w['t0'] + 0.9, 2)
                w['t1'] = round(w['t1'] + 0.9, 2)
        json.dump(cap, open(f'{d}/captions.json', 'w'), ensure_ascii=False)
        r2 = run_captions(d, '--qa-only')
        self.assertNotEqual(r2.returncode, 0, 'QA must fail on a +0.9s shifted cue')
        sr = json.load(open(f'{d}/sync_report.json'))
        bad = [p for p in sr['problems'] if p['cue'] == 0 and p['sev'] in ('Major', 'Critical')]
        self.assertTrue(bad, f'expected a Major+ problem on cue 0, got {sr["problems"][:4]}')

    def test_7_doctor_repairs_planted_errors(self):
        d = os.path.join(self.tmp, 'p7')
        gt, spans = build_project(d, [
            {'text': 'Yeh hai Crypluv game design', 'base': 0.24, 'gap': 0.06}])
        v = json.load(open(f'{d}/voice.json'))
        shot_lines = ', '.join('{t:%.2f,vo:"%s"}' % (s[0], s[2]) for s in spans)
        open(f'{d}/story.js', 'w').write(
            "// test project\nexport default{ title:'t', aspect:'9:16', fps:25, length:999.0, shots:[" + shot_lines + "] };\n")
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # plant two safe-repair errors: wrong length + corrupted/estimated captions
        cap = json.load(open(f'{d}/captions.json'))
        cap['source'] = 'estimated from sentence timings (syllable-uniform)'
        cap['cues'][0]['t0'] = round(cap['cues'][0]['t0'] + 1.0, 2)
        cap['cues'][0]['t1'] = round(cap['cues'][0]['t1'] + 1.0, 2)
        json.dump(cap, open(f'{d}/captions.json', 'w'), ensure_ascii=False)
        doc = os.path.join(ROOT, 'scripts', 'doctor.py')
        rbad = subprocess.run([sys.executable, doc, d, '--preflight'], capture_output=True, text=True, timeout=300)
        self.assertIn(rbad.returncode, (2, 3), f'preflight must flag planted errors, got {rbad.returncode}: {rbad.stdout}')
        rfix = subprocess.run([sys.executable, doc, d, '--repair'], capture_output=True, text=True, timeout=300)
        self.assertEqual(rfix.returncode, 0, rfix.stdout + rfix.stderr)
        story2 = open(f'{d}/story.js').read()
        m = re.search(r'length:([\d.]+)', story2)
        self.assertAlmostEqual(float(m.group(1)), v['length'], places=1)
        cap2 = json.load(open(f'{d}/captions.json'))
        self.assertIn('audio-envelope', cap2['source'])
        rok = subprocess.run([sys.executable, doc, d, '--preflight'], capture_output=True, text=True, timeout=300)
        self.assertEqual(rok.returncode, 0, rok.stdout)



    def test_8_matches_waveform_annotated_ground_truth(self):
        # Real-audio check: audiocore vs hand-annotated boundaries (tests/ground_truth_remake.json,
        # waveform-inspection annotation - see that file's provenance note).
        here = os.path.dirname(os.path.abspath(__file__))
        gt = json.load(open(os.path.join(here, 'ground_truth_remake.json')))
        proj = os.path.join(ROOT, 'projects', 'alex-game-remake')
        v = json.load(open(os.path.join(proj, 'voice.json')))
        wav = os.path.join(proj, 'voice.wav')
        if not os.path.exists(wav):  # voice.wav is gitignored; decode from the tracked mp3
            mp3 = os.path.join(proj, 'voice.mp3')
            subprocess.run([shutil.which('ffmpeg'), '-y', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', '22050', wav], check=True)
        words, stats, am = audiocore.align_project(None, audiocore.repair_spans(v['sentences']), wav)
        errs = []
        for sidx, spec in gt['sentences'].items():
            got = [w for w in words if w[3] == int(sidx)]
            self.assertEqual([g[2] for g in got], spec['words'], f'sentence {sidx} word stream')
            for g, (a, b) in zip(got, spec['bounds']):
                if a is not None: errs.append(abs(g[0] - a))
                if b is not None: errs.append(abs(g[1] - b))
        mae = sum(errs) / len(errs); mx = max(errs)
        print(f'\nGT check: {len(errs)} boundaries, MAE {mae*1000:.0f}ms, max {mx*1000:.0f}ms')
        self.assertLessEqual(mae, 0.15, f'MAE {mae:.3f}s too high vs annotated GT')
        self.assertLessEqual(mx, 0.35, f'max err {mx:.3f}s too high vs annotated GT')
        pc = [w[5] for w in words if w[4] == 'audio-pause']
        lc = [w[5] for w in words if w[4] == 'audio-linear']
        if pc and lc:
            self.assertGreater(sum(pc) / len(pc), sum(lc) / len(lc), 'pause-anchored words must out-confidence interpolated ones')



    def test_9_doctor_backup_safety(self):
        # --repair must back up originals BEFORE overwriting (audit step 9):
        # story.js.bak-doctor-<timestamp> (verbatim) + captions.json.bak-doctor
        d = os.path.join(self.tmp, 'p9')
        gt, spans = build_project(d, [
            {'text': 'Yeh hai Crypluv game design', 'base': 0.24, 'gap': 0.06}])
        shot_lines = ', '.join('{t:%.2f,vo:"%s"}' % (s[0], s[2]) for s in spans)
        open(f'{d}/story.js', 'w').write(
            "// test project\nexport default{ title:'t', aspect:'9:16', fps:25, length:999.0, shots:[" + shot_lines + "] };\n")
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cap = json.load(open(f'{d}/captions.json'))
        cap['source'] = 'estimated from sentence timings (syllable-uniform)'
        cap['cues'][0]['t0'] = round(cap['cues'][0]['t0'] + 1.0, 2)
        cap['cues'][0]['t1'] = round(cap['cues'][0]['t1'] + 1.0, 2)
        json.dump(cap, open(f'{d}/captions.json', 'w'), ensure_ascii=False)
        planted = open(f'{d}/story.js').read()
        doc = os.path.join(ROOT, 'scripts', 'doctor.py')
        rfix = subprocess.run([sys.executable, doc, d, '--repair'], capture_output=True, text=True, timeout=300)
        self.assertEqual(rfix.returncode, 0, rfix.stdout + rfix.stderr)
        baks = glob.glob(f'{d}/story.js.bak-doctor-*')
        self.assertTrue(baks, 'timestamped story.js backup missing after --repair')
        self.assertEqual(open(baks[0]).read(), planted, 'backup must preserve the pre-repair original verbatim')
        capbak = f'{d}/captions.json.bak-doctor'
        self.assertTrue(os.path.exists(capbak), 'captions.json.bak-doctor missing after --repair')
        self.assertEqual(json.load(open(capbak))['source'], 'estimated from sentence timings (syllable-uniform)')



    def test_10_shot_split_verified_by_timeline(self):
        # Deliberate mid-sentence cuts (shots != sentences) must Major-flag only
        # when no current timeline report word-verifies the split (doctor gate).
        d = os.path.join(self.tmp, 'p10')
        gt, spans = build_project(d, [
            {'text': 'Yeh hai Crypluv game design system', 'base': 0.24, 'gap': 0.06}])
        v = json.load(open(f'{d}/voice.json'))
        open(f'{d}/story.js', 'w').write(
            "// test project\nexport default{ title:'t', aspect:'9:16', fps:25, length:" + str(v['length']) +
            ", shots:[{t:0,vo:\"Yeh hai Crypluv game\"}, {t:" + str(round(spans[0][0] + 0.5, 2)) + ",vo:\"design system\"}] };\n")
        r = run_captions(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        doc = os.path.join(ROOT, 'scripts', 'doctor.py')
        def preflight():
            return subprocess.run([sys.executable, doc, d, '--preflight'], capture_output=True, text=True, timeout=300)
        self.assertEqual(preflight().returncode, 3, 'no timeline report yet: split must Major-flag')
        json.dump({'shots': 2, 'sentences': 1, 'problems': []}, open(f'{d}/timeline_report.json', 'w'))
        self.assertEqual(preflight().returncode, 0, 'timeline-verified split must not Major-flag')
        os.remove(f'{d}/timeline_report.json')
        self.assertEqual(preflight().returncode, 3, 'stale/absent timeline must Major-flag again')


if __name__ == '__main__':
    unittest.main(verbosity=2)
