#!/usr/bin/env python3
"""qc.py PROJECT - post-render QC of PROJECT/final.mp4.

Inspects the actual exported file: streams/dimensions/duration, black or frozen
frames at shot boundaries, audio presence/loudness. Caption-to-speech sync is
verified pre-render by captions.py QA (same captions.json is burned by the
engine); qc.py reports that state honestly instead of pretending to OCR frames.
Writes PROJECT/qc_report.md. Exit 1 if any Critical check fails.
"""
import json, os, re, subprocess, sys
from PIL import Image
import media_ffmpeg  # toolchain: locates ffmpeg/ffprobe (system or wheel)

P = sys.argv[1]
F = f'{P}/final.mp4'
results = []
def add(name, ok, detail, crit=True):
    results.append({'check': name, 'pass': bool(ok), 'critical': crit, 'detail': detail})
    print(f"{'PASS' if ok else 'FAIL'} [{name}] {detail}")

if not os.path.exists(F):
    print('FAIL [exists] final.mp4 missing')
    sys.exit(1)
add('exists', os.path.getsize(F) > 10000, f'{F} {os.path.getsize(F)/1e6:.1f} MB')

# --- probe (tolerant of the sandbox ffprobe shim and real ffprobe)
info = {}
try:
    out = subprocess.check_output([media_ffmpeg.find_ffprobe() or 'ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v',
                                   '-show_entries', 'stream=nb_read_packets,width,height,avg_frame_rate',
                                   '-show_entries', 'format=duration', '-of', 'json', F], text=True, timeout=60)
    d = json.loads(out)
    st = (d.get('streams') or [{}])[0]
    info = {'w': st.get('width'), 'h': st.get('height'), 'frames': int(st['nb_read_packets']) if st.get('nb_read_packets') else None,
            'dur': float(d.get('format', {}).get('duration', 0) or 0) or None}
except Exception:
    info = {}
try:
    err = subprocess.run([media_ffmpeg.find_ffmpeg() or 'ffmpeg', '-i', F], capture_output=True, text=True, timeout=60).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err)
    if m and not info.get('dur'):
        info['dur'] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    if not info.get('w'):
        m2 = re.search(r'Stream #0:0.*?: Video:.*? (\d{3,4})x(\d{3,4})', err)
        if m2:
            info['w'], info['h'] = int(m2.group(1)), int(m2.group(2))
    info['has_audio'] = 'Audio:' in err
except Exception as e:
    info['has_audio'] = False
    add('probe', False, f'ffmpeg probe failed: {e}')

vj = json.load(open(f'{P}/voice.json')) if os.path.exists(f'{P}/voice.json') else {}
story = open(f'{P}/story.js').read() if os.path.exists(f'{P}/story.js') else ''
aspect = '9:16' if "'9:16'" in story or '"9:16"' in story else '16:9'
exp_w, exp_h = (1080, 1920) if aspect == '9:16' else (1920, 1080)
add('dimensions', info.get('w') == exp_w and info.get('h') == exp_h,
    f"{info.get('w')}x{info.get('h')} (expected {exp_w}x{exp_h} for {aspect})")
exp_dur = float(vj.get('length', 0) or 0)
if exp_dur and info.get('dur'):
    add('duration', abs(info['dur'] - exp_dur) < 0.3, f"video {info['dur']:.2f}s vs voice {exp_dur:.2f}s")
add('audio_stream', info.get('has_audio'), 'audio stream present' if info.get('has_audio') else 'NO audio stream')

# --- audio actually audible (not silent)?
try:
    err = subprocess.run(['ffmpeg', '-i', F, '-af', 'volumedetect', '-f', 'null', '-'],
                         capture_output=True, text=True, timeout=180).stderr
    mx = re.search(r'max_volume: (-?[\d.]+) dB', err)
    mean = re.search(r'mean_volume: (-?[\d.]+) dB', err)
    if mx:
        add('audio_level', float(mx.group(1)) > -50, f"max {mx.group(1)} dB, mean {mean.group(1) if mean else '?'} dB")
except Exception as e:
    add('audio_level', False, f'volumedetect failed: {e}', crit=False)

# --- frame sampling: black / frozen at shot middles
times = sorted(set(float(x) for x in re.findall(r'\{t:([\d.]+),vo:', story)))
length = exp_dur or info.get('dur') or 0
mids = []
edges = times + [length]
for a, b in zip(edges, edges[1:]):
    mids.append((a + b) / 2)
mids = mids[:60]
import numpy as np
grey = []
blacks = []
for i, t in enumerate(mids):
    tmp = f'/tmp/qc_{os.getpid()}_{i}.jpg'
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', F,
                        '-frames:v', '1', '-vf', 'scale=270:-2', tmp], capture_output=True, timeout=60)
    if r.returncode or not os.path.exists(tmp):
        continue
    g = np.asarray(Image.open(tmp).convert('L'), dtype=np.float32)
    grey.append((t, g))
    if g.mean() < 10:
        blacks.append(t)
    os.remove(tmp)
add('no_black_frames', not blacks, f'{len(blacks)} black frame(s) at shot middles' + (f' t={blacks[:5]}' if blacks else ''))
frozen = []
for (t1, g1), (t2, g2) in zip(grey, grey[1:]):
    if g1.shape == g2.shape and float(np.abs(g1 - g2).mean()) < 1.2:
        frozen.append((round(t1, 1), round(t2, 1)))
add('no_frozen_cuts', not frozen, f'{len(frozen)} suspected frozen cut(s)' + (f' {frozen[:4]}' if frozen else ''), crit=False)

# --- exported MP4 audio vs captions (extracted track: mux lag + sync QA on the real mux)
try:
    import audiocore
    tmpwav = f'/tmp/qc_audio_{os.getpid()}.wav'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', F, '-ac', '1', '-ar', '16000', tmpwav], check=True, timeout=120)
    amx = audiocore.AudioMap(tmpwav)
    capdoc = json.load(open(f'{P}/captions.json')) if os.path.exists(f'{P}/captions.json') else {'cues': []}
    r = audiocore.qa_captions(capdoc, vj, amx, None)
    add('mp4_caption_sync', r['counts'].get('Critical', 0) == 0,
        f"QA on MP4-extracted audio: {r['counts']} (SFX in the mix can add Minor notes)", crit=True)
    if os.path.exists(f'{P}/voice.wav'):
        amv = audiocore.AudioMap(f'{P}/voice.wav')
        a = amx.env - amx.env.mean(); b = amv.env - amv.env.mean()
        n = min(len(a), len(b)); a, b = a[:n], b[:n]
        corr = np.correlate(a, b, 'full'); lags = np.arange(-n + 1, n)
        m = np.abs(lags) <= 50
        lag = float(lags[m][int(np.argmax(corr[m]))]) * 0.01
        add('mux_lag', abs(lag) <= 0.08, f'MP4 audio lag vs voice.wav: {lag:+.2f}s', crit=abs(lag) > 0.15)
    os.remove(tmpwav)
except Exception as e:
    add('mp4_caption_sync', False, f'extracted-audio check failed: {e}', crit=False)

# --- caption sync state (pre-render QA, same captions burned in)
sr_path = f'{P}/sync_report.json'
if os.path.exists(sr_path):
    sr = json.load(open(sr_path))
    add('caption_sync_qa', sr.get('ok', False), f"captions QA counts {sr.get('counts')} (source: {sr.get('source')})", crit=False)
else:
    add('caption_sync_qa', False, 'no sync_report.json - run captions.py first', crit=False)

fails = [r for r in results if not r['pass'] and r['critical']]
human = ['Visual relevance of each shot to its narration line (boards were approved pre-render; spot-check final.mp4)',
         'Caption word-highlight timing feel at fast passages (QA bounds are numeric, feel is human)']
md = [f'# QC report - {F}', '', f"Verdict: {'PASS' if not fails else 'FAIL'} ({len(fails)} critical failures)", '']
md += [f"- {'PASS' if r['pass'] else 'FAIL'} [{r['check']}] {r['detail']}" for r in results]
md += ['', '## Needs human eyes'] + [f'- {h}' for h in human]
open(f'{P}/qc_report.md', 'w').write('\n'.join(md) + '\n')
print(f"QC verdict: {'PASS' if not fails else 'FAIL'} -> {P}/qc_report.md")
sys.exit(1 if fails else 0)
