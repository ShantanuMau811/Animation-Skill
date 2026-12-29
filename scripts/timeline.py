#!/usr/bin/env python3
"""timeline.py PROJECT [--retime] - audio-master timeline inspection.

Compares story.js shot boundaries and SFX against voice.json sentence timings,
voice pauses and captions.json cues. The voice recording is the master timeline:
shots should start where their words start, cues should not sit stale in pauses,
and SFX should land on related speech/visual moments.
Writes PROJECT/timeline_report.md + timeline_report.json.
--retime rewrites shot `t:` values from matched sentence starts (only when every
shot matches sentences 1:1 in order; backs up story.js to story.js.bak first).
"""
import json, os, re, sys

P = sys.argv[1]
story = open(f'{P}/story.js').read()
v = json.load(open(f'{P}/voice.json'))
cap = json.load(open(f'{P}/captions.json')) if os.path.exists(f'{P}/captions.json') else {'cues': []}
sents = v['sentences']
pauses = v.get('pauses') or []

def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())

# --- parse shots: start times, vo text, sfx events (offsets relative to shot)
shot_iter = list(re.finditer(r'\{t:([\d.]+),vo:"((?:[^"\\]|\\.)*)"', story))
shots = []
for i, m in enumerate(shot_iter):
    end = shot_iter[i + 1].start() if i + 1 < len(shot_iter) else len(story)
    chunk = story[m.start():end]
    sfx = []
    sm = re.search(r'sfx:\[(.*?)\](?=[,}])', chunk, re.S)
    if sm:
        seg = sm.group(1)
        toks = list(re.finditer(r"'([a-z0-9-]+)'|\bt:([\d.]+)", seg))
        cur = None
        for tk in toks:
            if tk.group(1):
                cur = {'name': tk.group(1), 'off': 0.0}
                sfx.append(cur)
            elif cur is not None and tk.group(2):
                cur['off'] = float(tk.group(2))
    shots.append({'t': float(m.group(1)), 'vo': m.group(2), 'sfx': sfx})

# --- match shots to audio words (captions.json word times) by normalised word stream.
# Shots may split or span analyser sentences, so matching is word-level, not sentence-level:
# a shot's ideal start is the audio time of its first word.
import difflib
def nwords(t):
    return [norm(w) for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", t, flags=re.UNICODE)]

shot_norm = []
shot_first_idx = []
for hi, sh in enumerate(shots):
    shot_first_idx.append(len(shot_norm))
    shot_norm += nwords(sh['vo'])
cap_flat = [w for c in cap.get('cues', []) for ln in c.get('lines', []) for w in ln]
cap_norm = [norm(w['w']) for w in cap_flat]
first_word_t0 = {}
unmatched = []
ratio = 0.0
if cap_flat and len(cap_norm) == len(shot_norm) and shot_norm:
    sm = difflib.SequenceMatcher(None, shot_norm, cap_norm, autojunk=False)
    ratio = sm.ratio()
    if ratio >= 0.98:
        pos = {}
        for a, b, size in sm.get_matching_blocks():
            for d in range(size):
                pos[a + d] = b + d
        for hi, sh in enumerate(shots):
            k = shot_first_idx[hi]
            cnt = len(nwords(sh['vo']))
            hits = [pos[k + d] for d in range(cnt) if (k + d) in pos]
            if hits:
                first_word_t0[hi] = cap_flat[hits[0]]['t0']
            else:
                unmatched.append(hi)
    else:
        unmatched = list(range(len(shots)))
else:
    unmatched = list(range(len(shots))) if shots else []

# sentence index containing each shot's first word (for reporting)
sent_counts = [len(nwords(s[2])) for s in sents]
cum = []
_acc = 0
for c in sent_counts:
    cum.append(_acc); _acc += c

def sent_of_word(k):
    for i in range(len(cum)):
        if cum[i] <= k < cum[i] + sent_counts[i]:
            return i
    return len(cum) - 1 if cum else 0

problems = []
rows = []
for hi, sh in enumerate(shots):
    si = sent_of_word(shot_first_idx[hi]) if cum else 0
    s0 = first_word_t0.get(hi, sents[si][0] if sents else None)
    drift = round(sh['t'] - s0, 3) if s0 is not None else None
    if drift is not None and abs(drift) > 0.35:
        problems.append({'shot': hi + 1, 'sev': 'Major' if abs(drift) > 0.8 else 'Minor',
                         'type': 'SHOT_DRIFT', 'detail': f'shot starts {drift:+.2f}s vs its first spoken word'})
    for ev in sh['sfx']:
        at = sh['t'] + ev['off']
        if not ev['name'].startswith('bed-'):
            for ps, pe in pauses:
                if ps <= at < pe:
                    problems.append({'shot': hi + 1, 'sev': 'Info', 'type': 'SFX_IN_PAUSE',
                                     'detail': f"{ev['name']} at {at:.2f}s lands in a voice pause ({ps}-{pe})"})
                    break
    rows.append({'shot': hi + 1, 't': sh['t'], 'vo': sh['vo'][:60], 'sentence_start': s0, 'drift': drift,
                 'sfx': [f"{e['name']}@{e['off']:.2f}" for e in sh['sfx']]})
if unmatched:
    problems.append({'shot': None, 'sev': 'Major', 'type': 'SHOT_TEXT_UNMATCHED',
                     'detail': f'shot word stream does not match caption words (ratio {ratio:.2f}); shots {[u+1 for u in unmatched[:8]]}'})

bounds = [sh['t'] for sh in shots[1:]]
crossing = 0
for ci, c in enumerate(cap.get('cues', [])):
    if any(c['t0'] < b < c['t1'] for b in bounds):
        crossing += 1
if crossing:
    problems.append({'shot': None, 'sev': 'Info', 'type': 'CUE_CROSSES_CUT',
                     'detail': f'{crossing} caption cue(s) span a shot boundary (usually fine; check readability)'})

report = {'project': P, 'audio_length': v.get('length'), 'shots': len(shots), 'sentences': len(sents),
          'cues': len(cap.get('cues', [])), 'problems': problems, 'rows': rows}
json.dump(report, open(f'{P}/timeline_report.json', 'w'), ensure_ascii=False, indent=1)

md = [f'# Timeline report - {P}', '',
      f"Audio {v.get('length')}s | {len(shots)} shots | {len(sents)} sentences | {len(cap.get('cues', []))} caption cues", '',
      '| shot | t | sentence start | drift | sfx | vo |', '|---|---|---|---|---|---|']
for r in rows:
    md.append(f"| {r['shot']} | {r['t']:.2f} | {r['sentence_start']} | {r['drift']} | {', '.join(r['sfx'])} | {r['vo']} |")
md += ['', '## Problems']
md += [f"- [{p['sev']}] {p['type']} (shot {p['shot']}): {p['detail']}" for p in problems] or ['- none']
open(f'{P}/timeline_report.md', 'w').write('\n'.join(md) + '\n')
print(f"timeline: {len(shots)} shots, {len(sents)} sentences, {len(problems)} problem(s) "
      f"({sum(p['sev']=='Major' for p in problems)} major) -> {P}/timeline_report.md")
for p in problems[:10]:
    print(f"  [{p['sev']}] {p['type']}: {p['detail'][:110]}")

if '--retime' in sys.argv:
    if unmatched or len(first_word_t0) < len(shots):
        raise SystemExit('RETIME ABORTED: shot words do not match caption words (>=98% needed); nothing written.')
    new_ts = [float(first_word_t0[hi]) for hi in range(len(shots))]
    bak = f'{P}/story.js.bak'
    open(bak, 'w').write(story)
    it = iter(new_ts)
    story2 = re.sub(r'\{t:([\d.]+),vo:', lambda m: '{t:%.2f,vo:' % next(it), story)
    story2 = re.sub(r'length:[\d.]+', f"length:{round(float(v['length']), 3)}", story2, count=1)
    open(f'{P}/story.js', 'w').write(story2)
    print(f'RETIMED {len(new_ts)} shots to sentence starts (backup: {bak}). Re-run captions.py, then storyboard/render.')
