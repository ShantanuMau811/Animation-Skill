#!/usr/bin/env python3
"""Independent accuracy verification of audiocore vs synthetic ground truth.

Uses texts/tempos different from test_1 in test_sync.py. For each speed it reports
word-start MAE, p95 and max error against known ground truth, and the share of
boundaries within 120ms. Exit 1 if MAE exceeds 120ms at either speed (the claim
checked here). Run: python3 tests/verify_accuracy.py
"""
import json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import audiocore
from test_sync import build_project

CASES = [
    ('fast (base 0.07s/syllable)', [{'text': 'Har colour har sound har notification system design', 'base': 0.07, 'gap': 0.025}]),
    ('slow (base 0.38s/syllable)', [{'text': 'Lekin jitna woh system ko samajhta gaya utne naye sawaal saamne aaye', 'base': 0.38, 'gap': 0.10}]),
]

ok = True
for name, sents in CASES:
    d = tempfile.mkdtemp(prefix='accverify_')
    try:
        gt, spans = build_project(d, sents)
        v = json.load(open(f'{d}/voice.json'))
        words, stats, am = audiocore.align_project(d, audiocore.repair_spans(v['sentences']), f'{d}/voice.wav')
        assert len(words) == len(gt), (len(words), len(gt))
        errs = sorted(abs(w[0] - g[1]) for w, g in zip(words, gt))
        mae = sum(errs) / len(errs)
        p95 = errs[int(0.95 * (len(errs) - 1))]
        within = sum(e <= 0.12 for e in errs) / len(errs)
        print(f"{name}: words={len(gt)} MAE={mae*1000:.0f}ms p95={p95*1000:.0f}ms max={errs[-1]*1000:.0f}ms within120ms={within:.0%} mean_conf={stats['mean_conf']}")
        if mae > 0.12:
            ok = False
            print('  FAIL: MAE exceeds the 120ms claim')
    finally:
        shutil.rmtree(d, ignore_errors=True)
print('ACCURACY VERDICT:', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
