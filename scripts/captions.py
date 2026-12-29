#!/usr/bin/env python3
"""captions.py PROJECT [--preview] [--check] -> PROJECT/captions.json (+ captions.ass)

Builds burned-in caption cues for the engine renderer from PROJECT/voice.json:
word timings come from the speech model when available ('words'), else from the
estimated timings ('words_est', written by analyze_voice.py), else they are
computed here from the sentence timings by syllable weight (with repair of any
collapsed sentence). Cues are max 2 lines, respect 9:16 safe margins, and carry
keyword flags for dynamic highlighting. Style/config: PROJECT/captions.config.json
(optional) merged over defaults, and story.js `captions` overrides at render time.
Toggle captions for a whole render with render.py/storyboard.py --captions/--no-captions.

--preview also writes PROJECT/captions_preview.jpg: real engine frames at cue
midpoints so the caption style can be approved BEFORE any final render.
"""
import base64, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

P = sys.argv[1]
v = json.load(open(f'{P}/voice.json'))
cfg_path = f'{P}/captions.config.json'
cfg = json.load(open(cfg_path)) if os.path.exists(cfg_path) else {}
STYLE = {'on': True, 'size': .046, 'marginBottom': .05, 'color': '#ffffff',
         'kwColor': '#ffd94a', 'hiColor': '#ffd94a', 'pill': True, 'pillColor': 'rgba(12,8,28,.55)',
         'outline': '#160b2e', 'maxWords': 7, 'maxChars': 20, 'keywords': [
             'game', 'design', 'system', 'screen', 'experience', 'mathematics', 'psychology',
             'technology', 'business', 'ecosystem', 'industry', 'opportunities', 'platform',
             'rules', 'crypluv', 'welcome', 'investigate', 'symbols', 'studio', 'factory']}
STYLE.update({k: val for k, val in cfg.items() if k != 'keywords'})
KEYS = {k.lower() for k in cfg.get('keywords', STYLE['keywords'])}

def syl(w):
    return max(1, len(re.findall(r'[aeiouy]+', w.lower())))

def wrds(t):
    return re.findall(r"[^\W_]+(?:'[^\W_]+)?", t, flags=re.UNICODE)

def norm(w):
    return re.sub(r'[^\w]', '', w.lower(), flags=re.UNICODE)

def repair(sents):
    out = [list(s) for s in sents]
    for i in range(len(out)):
        a, b, s = out[i]
        if b - a >= 0.1 or i + 2 > len(out) - 1:
            continue
        lo, hi = a, out[i + 2][1]
        grp = [out[i][2], out[i + 1][2], out[i + 2][2]]
        allw = [w for t in grp for w in wrds(t)]
        tot = sum(syl(w) for w in allw) or 1
        done = 0
        for j, t in enumerate(grp):
            acc = sum(syl(w) for w in wrds(t))
            out[i + j] = [round(lo + (hi - lo) * done / tot, 2), round(lo + (hi - lo) * (done + acc) / tot, 2), t]
            done += acc
    return out

# --- word stream: [start, end, word, sentence_index|None]
words = None
source = None
if v.get('words'):
    words = [[round(a, 2), round(b, 2), w, None] for a, b, w in v['words'] if w.strip()]
    source = 'speech model (voice.json words)'
elif v.get('words_est'):
    words = [[round(a, 2), round(b, 2), w, None] for a, b, w in v['words_est']]
    source = 'estimated (voice.json words_est)'
else:
    words = []
    for si, (a, b, s) in enumerate(repair(v['sentences'])):
        ws = wrds(s)
        if not ws:
            continue
        wt = [syl(w) for w in ws]
        tot = sum(wt) or 1
        acc = 0
        for w, x in zip(ws, wt):
            words.append([round(a + (b - a) * acc / tot, 2), round(a + (b - a) * (acc + x) / tot, 2), w, si])
            acc += x
    source = 'estimated from sentence timings (syllable-weighted)'

# --- cue building: break on long gaps, word/char limits, sentence ends
cues = []
cur = []
def flush():
    global cur
    if cur:
        cues.append(cur)
        cur = []
for w in words:
    if cur:
        gap = w[0] - cur[-1][1]
        chars = sum(len(x[2]) + 1 for x in cur)
        sent_end = w[3] is not None and cur[-1][3] is not None and w[3] != cur[-1][3] and len(cur) >= 3
        if gap > 0.28 or len(cur) >= STYLE['maxWords'] or chars > STYLE['maxChars'] * 2 or sent_end:
            flush()
    cur.append(w)
flush()

def pack_lines(cue):
    lines, cur_line, chars = [], [], 0
    for w in cue:
        add = len(w[2]) + (1 if cur_line else 0)
        if cur_line and (chars + add > STYLE['maxChars'] or len(cur_line) >= 4):
            lines.append(cur_line)
            cur_line, chars = [], 0
            add = len(w[2])
        cur_line.append(w)
        chars += add
    if cur_line:
        lines.append(cur_line)
    return lines

# split any cue that still needs >2 lines
final = []
for cue in cues:
    while len(pack_lines(cue)) > 2 and len(cue) > 2:
        final.append(cue[:len(cue) // 2])
        cue = cue[len(cue) // 2:]
    final.append(cue)

cue_objs = []
for cue in final:
    lines = [[{'w': w[2], 't0': w[0], 't1': w[1], 'kw': norm(w[2]) in KEYS} for w in ln] for ln in pack_lines(cue)]
    cue_objs.append({'t0': round(max(0.0, cue[0][0] - 0.02), 2), 't1': round(cue[-1][1] + 0.12, 2), 'lines': lines})
for i in range(len(cue_objs) - 1):
    cue_objs[i]['t1'] = min(cue_objs[i]['t1'], round(cue_objs[i + 1]['t0'] - 0.02, 2))
if cue_objs:
    cue_objs[-1]['t1'] = min(cue_objs[-1]['t1'], round(v['length'], 2))

doc = {'style': {k: val for k, val in STYLE.items() if k != 'keywords'}, 'keywords': sorted(KEYS),
       'source': source, 'words': len(words), 'cues': cue_objs}
json.dump(doc, open(f'{P}/captions.json', 'w'), ensure_ascii=False, indent=1)
print(f"{P}/captions.json  {len(words)} words ({source}), {len(cue_objs)} cues")

# --- ASS export for external editors (karaoke sweep on the current word)
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
def ass_time(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"
def rgb2ass(hexcol):
    h = hexcol.lstrip('#')
    return f"&H00{h[4:6].upper()}{h[2:4].upper()}{h[0:2].upper()}"
hi = rgb2ass(STYLE['hiColor'])
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Lilita One,54,{rgb2ass(STYLE['color'])},{hi},{rgb2ass(STYLE['outline'])},&H800C081C,-1,0,0,0,100,100,0,0,1,6,2,2,72,72,110,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for qc in cue_objs:
    parts = []
    flat = [w for ln in qc['lines'] for w in ln]
    prev_end = qc['t0']
    for w in flat:
        dur = max(2, int(round((w['t1'] - prev_end) * 100)))
        txt = w['w']
        if w['kw']:
            txt = '{\\1c' + hi + '&}' + txt + '{\\1c' + rgb2ass(STYLE['color']) + '&}'
        parts.append('{\\kf%d}%s' % (dur, txt))
        prev_end = w['t1']
    line_texts = []
    idx = 0
    for ln in qc['lines']:
        seg = []
        for w in ln:
            seg.append(parts[idx]); idx += 1
        line_texts.append(' '.join(seg))
    nl='\\N'
    ev.append(f"Dialogue: 0,{ass_time(qc['t0'])},{ass_time(qc['t1'])},Caption,,0,0,0,,{nl.join(line_texts)}")
open(f'{P}/captions.ass', 'w').write(head + '\n'.join(ev) + '\n')
print(f"{P}/captions.ass  written")

if '--check' in sys.argv:
    bad = [q for q in cue_objs if len(q['lines']) > 2]
    print('cues over 2 lines:', len(bad))
    sys.exit(1 if bad else 0)

if '--preview' in sys.argv:
    from common import studio
    if not cue_objs:
        raise SystemExit('no cues to preview')
    pick = [cue_objs[round(i * (len(cue_objs) - 1) / 7)] for i in range(8)] if len(cue_objs) > 1 else cue_objs
    times = [(q['t0'] + q['t1']) / 2 for q in pick]
    ims = []
    with studio(P, query='captions=1') as g:
        for t in times:
            im = Image.open(io.BytesIO(base64.b64decode(g.evaluate(f'frame({t:.2f})').split(',')[1])))
            ims.append((t, im.resize((270, 480), Image.LANCZOS)))
    cols, rows, tw, th, cap = 4, 2, 270, 480, 26
    S = Image.new('RGB', (cols * (tw + 10) + 10, rows * (th + cap + 10) + 10), '#111318')
    D = ImageDraw.Draw(S)
    try:
        f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
    except Exception:
        f1 = ImageFont.load_default()
    for i, (t, im) in enumerate(ims):
        x = 10 + (i % cols) * (tw + 10); y = 10 + (i // cols) * (th + cap + 10)
        S.paste(im, (x, y))
        D.text((x, y + th + 4), f't={t:.1f}s', font=f1, fill='#ffd94a')
    S.save(f'{P}/captions_preview.jpg', quality=88)
    print(f"{P}/captions_preview.jpg  (8 real engine frames with captions burned in)")
