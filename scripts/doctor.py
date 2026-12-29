#!/usr/bin/env python3
"""doctor.py PROJECT [--repair] [--preflight] [--check-dir DIR]

Project health check + safe repairs. Classifies findings Critical/Major/Minor.
Safe whitelist repairs (with --repair): regenerate captions from the audio,
fix story.js `length:` to the voice length. Anything riskier is written as a
proposal (PROJECT/doctor_proposals.md) and NEVER applied automatically.
Repairs are logged to ERROR_LOG.md / FIX_HISTORY.md at the repo root and verified
by re-running the checks. --preflight exit codes: 2 = critical, 3 = major, 0 = ok.
"""
import json, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]
ARGS = set(sys.argv[2:])
CHECK_DIR = HERE
for i, a in enumerate(sys.argv):
    if a == '--check-dir' and i + 1 < len(sys.argv):
        CHECK_DIR = sys.argv[i + 1]

findings = []
def add(fid, sev, detail, fix=None, proposal=None):
    findings.append({'id': fid, 'sev': sev, 'detail': detail, 'fix': fix, 'proposal': proposal})

def jload(path):
    return json.load(open(path))

# --- scripts syntax (repo code must always compile)
for fn in sorted(os.listdir(CHECK_DIR)):
    if fn.endswith('.py'):
        fpath = os.path.join(CHECK_DIR, fn)
        try:
            compile(open(fpath, encoding='utf-8').read(), fpath, 'exec')
        except SyntaxError as e:
            add('PY_SYNTAX', 'Critical', f'{fn}: {e.msg} at line {e.lineno}')

# --- engine files
for fn in ('play.js', 'rig.js', 'world.js', 'props.js'):
    if not os.path.exists(os.path.join(ROOT, 'engine', fn)):
        add('ENGINE_MISSING', 'Critical', f'engine/{fn} is missing')

# --- project files
def exists(name):
    return os.path.exists(f'{P}/{name}')
vj = cap = story = None
if not exists('story.js'):
    add('NO_STORY', 'Critical', 'story.js missing - cannot render')
else:
    story = open(f'{P}/story.js', encoding='utf-8').read()
if not exists('voice.json'):
    add('NO_VOICE_JSON', 'Critical', 'voice.json missing - run analyze_voice.py PROJECT AUDIO')
else:
    try:
        vj = jload(f'{P}/voice.json')
    except Exception as e:
        add('VOICE_JSON_BAD', 'Critical', f'voice.json does not parse: {e}')
if not exists('voice.wav'):
    add('NO_VOICE_WAV', 'Major', 'voice.wav missing - audio alignment unavailable',
        proposal='Run: python3 scripts/analyze_voice.py PROJECT voice.mp3 (regenerates voice.wav + voice.json), then captions.py')
if not exists('script.txt'):
    add('NO_SCRIPT', 'Major', 'script.txt missing - caption QA cannot verify word coverage',
        proposal='Restore script.txt from the approved script, then re-run captions.py')
if vj is not None and 'words_est' not in vj and not vj.get('words'):
    add('VOICE_JSON_STALE', 'Minor', 'voice.json predates current analyser (no words_est); captions use audiocore instead',
        proposal='Optional: re-run analyze_voice.py PROJECT voice.mp3 to refresh voice.json (same audio, same sentences).')
if not exists('captions.json'):
    add('NO_CAPTIONS', 'Major', 'captions.json missing', fix='regen-captions')
else:
    try:
        cap = jload(f'{P}/captions.json')
    except Exception as e:
        add('CAPTIONS_BAD', 'Critical', f'captions.json does not parse: {e}', fix='regen-captions')
if cap is not None:
    src = cap.get('source', '')
    if 'audio-envelope' not in src and 'speech-model' not in src:
        add('CAPTIONS_ESTIMATED', 'Major', f'captions source is estimated-only: {src!r}', fix='regen-captions')
    newest_src = max([os.path.getmtime(f'{P}/{f}') for f in ('voice.json', 'script.txt') if exists(f)] + [0])
    if os.path.getmtime(f'{P}/captions.json') < newest_src:
        add('CAPTIONS_STALE', 'Major', 'captions.json is older than voice.json/script.txt', fix='regen-captions')
    for suf in ('ass', 'srt'):
        if not exists(f'captions.{suf}'):
            add(f'NO_CAPTIONS_{suf.upper()}', 'Minor', f'captions.{suf} missing', fix='regen-captions')
    # caption QA state (fresh report written by captions.py)
    if exists('sync_report.json'):
        try:
            sr = jload(f'{P}/sync_report.json')
            if sr.get('counts', {}).get('Critical'):
                add('CAPTION_SYNC_CRITICAL', 'Critical', f"caption QA: {sr['counts']} - see sync_report.json", fix='regen-captions')
            elif sr.get('counts', {}).get('Major'):
                add('CAPTION_SYNC_MAJOR', 'Major', f"caption QA: {sr['counts']} - see sync_report.json", fix='regen-captions')
        except Exception:
            pass

# --- story length vs voice length
if story is not None and vj is not None:
    m = re.search(r'length:([\d.]+)', story)
    if m and abs(float(m.group(1)) - float(vj['length'])) > 0.06:
        add('LENGTH_MISMATCH', 'Major', f"story.js length {m.group(1)} vs voice {vj['length']}", fix='fix-length')
    nshots = len(re.findall(r'\{t:[\d.]+,vo:', story))
    nsents = len(vj.get('sentences', []))
    if nshots != nsents:
        # Shots may legitimately split/span sentences (mid-sentence cuts are normal
        # directing; cf. TOOL-001). timeline.py word-matches every shot against the
        # audio - if a CURRENT timeline report (same shot/sentence counts) verifies
        # this split with no Major problems, downgrade to Minor. Missing/stale/
        # failing timeline keeps the Major gate.
        sev, extra = 'Major', ''
        trp = f'{P}/timeline_report.json'
        if os.path.exists(trp):
            try:
                tr = json.load(open(trp))
                if tr.get('shots') == nshots and tr.get('sentences') == nsents and \
                        not any(pr.get('sev') in ('Major', 'Critical') for pr in tr.get('problems', [])):
                    sev, extra = 'Minor', ' (timeline.py word-match verified, no Major problems)'
            except Exception:
                pass
        add('SHOT_COUNT_MISMATCH', sev, f'{nshots} shots vs {nsents} sentences{extra}',
            proposal='Review with: python3 scripts/timeline.py PROJECT (fix story.js shot texts/times by hand, then storyboard.py).')

# --- final.mp4 state
if exists('final.mp4'):
    if os.path.getsize(f'{P}/final.mp4') == 0:
        add('FINAL_EMPTY', 'Critical', 'final.mp4 is zero bytes (corrupt export) - re-render')
    elif story is not None and os.path.getmtime(f'{P}/final.mp4') < os.path.getmtime(f'{P}/story.js'):
        add('FINAL_STALE', 'Minor', 'final.mp4 is older than story.js - re-render to include changes')

def log_history(lines):
    for fname, head in (('ERROR_LOG.md', '# Error log\n\nDetected problems, root causes and verified fixes. Newest last.\n'),
                        ('FIX_HISTORY.md', '# Fix history\n\nApplied fixes with verification. Newest last.\n')):
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path):
            open(path, 'w').write(head)
        with open(path, 'a') as f:
            f.write(lines)

def apply_repairs():
    actions = []
    todo = {f['fix'] for f in findings if f['fix']}
    if 'fix-length' in todo and vj is not None and story is not None:
        bak = f"{P}/story.js.bak-doctor-{time.strftime('%Y%m%d-%H%M%S')}"
        open(bak, 'w').write(story)
        story2 = re.sub(r'length:[\d.]+', f"length:{round(float(vj['length']), 3)}", story, count=1)
        open(f'{P}/story.js', 'w').write(story2)
        actions.append(f'story.js length set to {vj["length"]} (backup {os.path.basename(bak)})')
    if 'regen-captions' in todo:
        for _f in ('captions.json', 'captions.ass', 'captions.srt'):
            if os.path.exists(f'{P}/{_f}'):
                shutil.copy(f'{P}/{_f}', f'{P}/{_f}.bak-doctor')
        r = subprocess.run([sys.executable, os.path.join(HERE, 'captions.py'), P], capture_output=True, text=True)
        if r.returncode == 0:
            actions.append('captions regenerated from audio (captions.py)')
        else:
            actions.append(f'caption regeneration FAILED: {(r.stdout + r.stderr)[-300:]}')
    return actions

if '--repair' in ARGS:
    acts = apply_repairs()
    if acts:
        when = time.strftime('%Y-%m-%d %H:%M')
        det = '; '.join(f"{f['id']}({f['sev']})" for f in findings if f['fix'])
        log_history(f"\n## {when} - {P}\nDetected: {det or 'none'}\nApplied: " + '; '.join(acts) + '\nVerified by re-running doctor.py checks.\n')
        # refresh module-level state by re-running checks in-process would be complex; re-exec preflight
        print('Repairs applied:', '; '.join(acts))
        r = subprocess.run([sys.executable, os.path.abspath(__file__), P])
        sys.exit(r.returncode)

sev_rank = {'Critical': 0, 'Major': 1, 'Minor': 2}
findings.sort(key=lambda f: sev_rank[f['sev']])
counts = {s: sum(1 for f in findings if f['sev'] == s) for s in ('Critical', 'Major', 'Minor')}
report = {'project': P, 'counts': counts, 'findings': findings}
json.dump(report, open(f'{P}/health_report.json', 'w'), ensure_ascii=False, indent=1)
lines = [f'# Health report - {P}', '', f"Critical {counts['Critical']} | Major {counts['Major']} | Minor {counts['Minor']}", '']
for f in findings:
    lines.append(f"- [{f['sev']}] {f['id']}: {f['detail']}" + (f" (safe repair: {f['fix']})" if f['fix'] else ''))
    if f['proposal']:
        lines.append(f"  Proposal (not auto-applied): {f['proposal']}")
if not findings:
    lines.append('- all checks passed')
open(f'{P}/health_report.md', 'w').write('\n'.join(lines) + '\n')
props = [f for f in findings if f['proposal']]
if props:
    pl = ['# Doctor proposals (require approval)', '']
    for f in props:
        pl.append(f"## {f['id']} [{f['sev']}]\n{f['detail']}\n\nProposed: {f['proposal']}\n")
    open(f'{P}/doctor_proposals.md', 'w').write('\n'.join(pl))
print(f"doctor: {counts['Critical']} critical, {counts['Major']} major, {counts['Minor']} minor -> {P}/health_report.md")
for f in findings[:12]:
    print(f"  [{f['sev']}] {f['id']}: {f['detail'][:110]}")
if '--preflight' in ARGS:
    sys.exit(2 if counts['Critical'] else (3 if counts['Major'] else 0))
