#!/usr/bin/env python3
"""pipeline_test.py - end-to-end upgrade test: Hinglish script -> final film.

Flow (the studio's intended production flow, exercised on the new modules):
  1. A synthetic 100 BPM music bed is generated (stdlib only).
  2. scene_router routes every script line to a tool (2D / MG / pixel /
     Manim / 3D) and, via Librosa, snaps shot boundaries to the beat grid.
  3. Each shot is rendered by its own adapter - MG pages via
     render_motion.py, engine shots via common.studio (window.frame),
     pixel/manim/rapier adapters directly - and Lemo grades are applied
     where the router picked one.
  4. Segments are normalized to 1080x1920@25fps, ASS captions (one cue per
     line, at the routed boundaries) are burned in, the bed is mixed, and
     projects/module_tests/upgrade_pipeline/final_test_film.mp4 + contact_sheet.jpg are written.

Segments are cached: re-running skips mp4s that already exist (>10 KB).
Use --force to re-render everything, --plan-only to stop after planning
(bed + plan.json + mg_page.html + engine story + captions.ass).

Usage: python3 scripts/pipeline_test.py [--force] [--plan-only]
"""
import argparse, array, base64, json, math, os, random, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import media_ffmpeg
import scene_router

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'projects', 'module_tests', 'upgrade_pipeline')
SHOTS = os.path.join(OUT, 'shots')
ENGINE_DIR = os.path.join(OUT, 'engine_project')
FF = media_ffmpeg.find_ffmpeg()
FPS = 25


def log(t0, msg):
    print(f'[{time.time() - t0:7.1f}s] {msg}', flush=True)


def seg_ready(p):
    return os.path.exists(p) and os.path.getsize(p) > 10000


# ---------------------------------------------------------------- music bed
def synth_bed(path, seconds, bpm=100.0, sr=22050):
    beat = 60.0 / bpm
    n = int(seconds * sr)
    bass_notes = [110.0, 110.0, 87.31, 98.0]          # A2 A2 F2 G2, one per beat
    arp = [440.0, 523.25, 659.25, 880.0, 659.25, 523.25]
    rnd = random.Random(42)
    a = array.array('h')
    for i in range(n):
        t = i / sr
        bi = int(t // beat)
        bt = t - bi * beat                            # time inside the beat
        v = 0.0
        if bt < 0.22:                                 # kick: pitch drop + decay
            f = 45 + 75 * math.exp(-bt * 18)
            v += 0.55 * math.sin(2 * math.pi * f * bt) * math.exp(-bt * 9)
        ht = bt - 0.5 * beat                          # offbeat hat
        if 0 <= ht < 0.05:
            v += 0.10 * (rnd.random() * 2 - 1) * math.exp(-ht * 60)
        fn = bass_notes[bi % 4]                       # bass, one note per beat
        v += 0.30 * math.sin(2 * math.pi * fn * bt) * min(1.0, bt * 30) * math.exp(-bt * 0.8)
        v += 0.10 * math.sin(4 * math.pi * fn * bt) * math.exp(-bt * 1.5)
        ei = int(t // (beat / 2))                     # eighth-note arp
        et = t - ei * (beat / 2)
        v += 0.07 * math.sin(2 * math.pi * arp[ei % len(arp)] * et) * math.exp(-et * 6)
        a.append(int(max(-1.0, min(1.0, v * 0.8)) * 32767))
    import wave
    w = wave.open(path, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(a.tobytes())
    w.close()
    return {'path': path, 'seconds': round(seconds, 2), 'bpm': bpm, 'sr': sr}


# ---------------------------------------------------------------- MG page
def _roll_lines(text):
    t = text.lower()
    if 'same reels' in t:
        return ([{'text': 'SAME REELS', 'hi': ['REELS']},
                 {'text': 'SAME STORIES', 'hi': ['STORIES']},
                 {'text': 'SAME BHEEKH', 'hi': ['BHEEKH']}],
                ['REELS', 'STORIES', 'BHEEKH'])
    words = re.sub(r'[^A-Za-z0-9 ]', '', text).upper().split()
    n = max(1, len(words))
    per = max(1, -(-n // 3))
    lines = [{'text': ' '.join(words[i:i + per])} for i in range(0, n, per)]
    return lines, [lines[-1]['text'].split()[-1]] if lines else []


def mg_page_html(mg_shots):
    """mg_shots: [(dur, text, recipe)] -> one MG page, segments back to back."""
    total = sum(d for d, _, _ in mg_shots)
    markers, layers = [], []
    layers.append("scene.add({ comp: 'bg', at: 0, dur: TOTAL, cols: ['#2c125c', '#0d0f18'], "
                  "blobCols: ['43,90,200', '124,58,237', '57,217,138'], rays: true, seed: 5 });")
    layers.append("scene.add({ comp: 'particles', at: 0, dur: TOTAL, mode: 'drift', count: 60, "
                  "size: .005, seed: 11, alpha: .6 });")
    t = 0.0
    for si, (dur, text, recipe) in enumerate(mg_shots):
        tag = 'ABCDE'[si % 5]
        if recipe == 'counter-burst':
            amts = [int(x) for x in re.findall(r'\$(\d+)', text)]
            lo = amts[0] if amts else 0
            hi = amts[-1] if len(amts) > 1 else 500
            tdur = min(2.4, max(1.2, dur - 1.4))
            markers += [{'t': round(t + 0.3, 2), 'label': f'COUNT{si}', 'sfx': 'typing', 'gain': .4, 'dur': 1.4},
                        {'t': round(t + 0.5 + tdur, 2), 'label': f'PEAK{si}', 'sfx': 'alarm-bell', 'gain': .5, 'dur': .9}]
            layers.append(
                f"// {tag} counter-burst ({recipe})\n"
                f"scene.add({{ comp: 'hud', at: {t}, dur: {round(min(dur, 3.2), 2)}, rings: true, bars: false,\n"
                f"  readouts: [{{ label: 'REWARD', fn: R => 'LOCK ' + Math.round(R() * 4 + 96) + '%' }}] }});\n"
                f"scene.add({{ comp: 'counter', at: {round(t + 0.5, 2)}, dur: {round(tdur + 0.7, 2)}, x: .5, y: .42, "
                f"from: {lo}, to: {hi}, tdur: {tdur}, prefix: '$', size: .15, label: 'MAX REWARD', ease: 'outBack' }});\n"
                f"scene.add({{ comp: 'particles', mode: 'burst', at: {round(t + 0.5 + tdur - 0.05, 2)}, dur: 1.3, "
                f"burstAt: 0, count: 80, x: .5, y: .42, size: .007, seed: 23, life: 1.2 }});")
        elif recipe == 'chart-live-moves':
            amts = [int(x) for x in re.findall(r'\$(\d+)', text)]
            hi = amts[-1] if amts else 500
            markers.append({'t': round(t + 0.3, 2), 'label': f'CHART{si}', 'sfx': 'typing', 'gain': .4, 'dur': 1.6})
            data = json.dumps([0.12, 0.2, 0.34, 0.3, 0.5, 0.46, 0.68, 0.9, 1.0])
            layers.append(
                f"// {tag} chart-live-moves\n"
                f"scene.add({{ comp: 'chart', at: {round(t + 0.3, 2)}, dur: {round(dur - 0.6, 2)}, x: .12, y: .26, w: .76, h: .4,\n"
                f"  data: {data}, title: 'REWARDS', yLabels: ['100%', '50%', '0%'], endLabel: '${hi}', color: '#ffd94a' }});")
        else:  # vertical-word-roll and any other MG recipe -> kinetic roll
            lines, hi_words = _roll_lines(text)
            markers.append({'t': round(t + 0.4, 2), 'label': f'ROLL{si}', 'sfx': 'typing', 'gain': .4, 'dur': 1.2})
            layers.append(
                f"// {tag} vertical-word-roll\n"
                f"scene.add({{ comp: 'kinetic', at: {round(t + 0.3, 2)}, dur: {round(dur - 0.6, 2)}, x: .5, y: .44, "
                f"size: .08, wordDur: .45, hi: {json.dumps(hi_words)}, hiColor: '#ffd94a',\n"
                f"  lines: {json.dumps(lines)} }});")
        if si < len(mg_shots) - 1:
            layers.append(f"scene.add({{ comp: 'transition', type: 'wipe', at: {round(t + dur - 0.35, 2)}, dur: .4, barColor: '#39d98a' }});")
        t += dur
    # NOTE: no playbar here - this page renders production shots, not a demo.
    # Marker SFX timing is still carried by `markers` for render_motion.py.
    body = '\n'.join(layers).replace('TOTAL', repr(round(total, 3)))
    return f'''<!doctype html>
<html><head><meta charset="utf-8"><title>Pipeline MG shots (9:16)</title>
<style>
  @font-face{{font-family:'Lilita One';src:url(/vendor/LilitaOne.woff2) format('woff2')}}
  html,body{{margin:0;background:#05060e;height:100%;overflow:hidden}}
  canvas{{display:block;margin:0 auto}}
</style></head>
<body>
<canvas id="cv" width="1080" height="1920"></canvas>
<script src="/engine/motion.js"></script>
<script>
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const MG = window.MG;
const DUR = {round(total, 3)};
const markers = {json.dumps(markers)};
const scene = MG.createScene({{ duration: DUR, markers }});
{body}
window.__duration = DUR;
window.__markers = markers;
window.__frame = function (t) {{
  t = Math.max(0, Math.min(DUR, t));
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  scene.render(ctx, t, 1080, 1920);
  return true;
}};
window.__frame(0);
</script>
</body></html>
'''


# ---------------------------------------------------------------- engine story
HERO = {'base': 'hero', 'top': 'hoodie', 'topC': 'red', 'pant': 'black',
        'shoe': 'sneaker', 'hair': 'short', 'hairC': ['#6b3f22', '#4c2b16']}


def engine_story_js(engine_shots):
    shots, t = [], 0.0
    for s in engine_shots:
        recipe, dur, vo = s['recipe'], s['dur'], s['text']
        if recipe == 'ots-screen':
            shot = {'t': round(t, 3), 'vo': vo,
                    'set': {'name': 'void', 'bg': ['#123142', '#0a0d18']},
                    'cam': {'on': [0, .85, 0], 'h': 2.7, 'push': .08},
                    'props': [{'name': 'testphone', 'at': [-.35, -1.25], 'y': .55, 'scale': 1.35, 'shadow': False}],
                    'actors': [{'id': 'hero', 'at': [.45, .1], 'scale': .78, 'view': 'back',
                                'yaw': 180, 'face': 'flat', 'pose': 'phone', 'hold': 'phone'}]}
        elif recipe == 'push-in':
            shot = {'t': round(t, 3), 'vo': vo, 'set': 'villageSquare',
                    'cam': {'on': [0, 1, 0], 'h': 2.3, 'push': .16},
                    'props': [{'name': 'box', 'at': [-1.7, -1.2], 'scale': 1.0}],
                    'actors': [{'id': 'hero', 'at': [0, .4], 'face': 'curious', 'pose': 'point'}]}
        elif s['route'] == '3d' or recipe in ('wide-establishing', 'blender-premium'):
            shot = {'t': round(t, 3), 'vo': vo, 'set': 'villageSquare',
                    'cam': {'on': [0, 1, 0], 'h': 3.1, 'span': 3.6, 'push': .06},
                    'props': [{'name': 'hotAirBalloon', 'at': [1.6, -6], 'y': 2.1, 'scale': 1.0, 'shadow': False},
                              {'name': 'taxi', 'at': [-2.2, -1.2], 'scale': 1.0}],
                    'actors': [{'id': 'hero', 'at': [0, .4], 'face': 'happy', 'pose': 'wave'}],
                    'fx': ['sparkle']}
        else:  # studio-wide default
            shot = {'t': round(t, 3), 'vo': vo,
                    'set': {'name': 'void', 'bg': ['#171b2b', '#2c125c']},
                    'cam': {'on': [0, .95, 0], 'h': 2.6},
                    'actors': [{'id': 'hero', 'at': [0, .45], 'face': 'smirk', 'pose': 'show'}]}
        shots.append(shot)
        t += dur
    story = {'title': 'UPGRADE PIPELINE TEST', 'aspect': '9:16', 'fps': FPS,
             'length': round(t, 3), 'season': 'summer', 'filmBars': .04, 'shots': shots}
    phone_prop = (
        "import{box}from'/engine/rig.js';\n"
        "import{txt}from'/engine/props.js';\n"
        "export const props={testphone:o=>{"
        "box(-150,-360,300,360,34,'#23232d','#111118');"
        "box(-128,-338,256,292,24,'#0f2a3d','#0b1e2c',0,0,0);"
        "txt('ACCOUNT',0,-235,40,'#ff6a5c');"
        "txt('$0',0,-118,118,'#e34a3c');}};\n")
    return (phone_prop
            + 'export const cast = ' + json.dumps({'hero': HERO}) + ';\n'
            + 'export default ' + json.dumps(story, ensure_ascii=False) + ';\n')


def render_engine_segments(engine_shots, force):
    """Render engine-routed shots to shots/shot_NN_raw.mp4 in one browser session."""
    from common import studio
    os.makedirs(ENGINE_DIR, exist_ok=True)
    open(os.path.join(ENGINE_DIR, 'story.js'), 'w').write(engine_story_js(engine_shots))
    info = {}
    with studio(ENGINE_DIR, query='captions=0') as g:
        m = g.evaluate('meta()')
        bad = [b for b in g.evaluate('check()') if 'ERROR' in b or 'gap' in b or 'start at 0' in b]
        if bad:
            raise SystemExit('engine story check failed:\n' + '\n'.join(bad))
        info = {'meta': m, 'check_warnings': [b for b in g.evaluate('check()') if b not in bad]}
        for ei, (s, e, *_rest) in enumerate(m['shots']):
            plan_i = engine_shots[ei]['i']
            out = os.path.join(SHOTS, f'shot_{plan_i:02d}_raw.mp4')
            if seg_ready(out) and not force:
                continue
            f0, f1 = round(s * FPS), round(e * FPS)
            tmp = out[:-4] + '.part.mp4'
            en = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS),
                                   '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                                   '-crf', '17', '-pix_fmt', 'yuv420p', '-video_track_timescale', '12800', tmp],
                                  stdin=subprocess.PIPE)
            for f in range(f0, f1):
                en.stdin.write(base64.b64decode(g.evaluate(f'frame({f / FPS})').split(',')[1]))
            en.stdin.close()
            if en.wait() != 0:
                raise SystemExit(f'engine encode failed on shot {plan_i}')
            os.replace(tmp, out)
    return info


# ---------------------------------------------------------------- captions
def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t // 60) % 60; s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def write_captions(path, shots):
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n'
            '[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, '
            'Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, '
            'Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: Default,DejaVu Sans,60,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,'
            '100,100,0,0,1,4,1,2,70,70,200,1\n\n[Events]\n'
            'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    ev = []
    for s in shots:
        txt = s['text'].replace('\\', '').replace('{', '').replace('}', '').replace('\n', ' ')
        # Manim fallback chart carries its own $/phase labels low in frame;
        # lift that shot's caption above them to avoid overlap.
        mv = 430 if s.get('route') == 'manim' else 200
        ev.append(f"Dialogue: 0,{ass_time(s['start'])},{ass_time(s['start'] + s['dur'])},Default,,0,0,{mv},,{txt}")
    open(path, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n')


# ---------------------------------------------------------------- helpers
def run(cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f'command failed: {cmd[0]} ...\n{(r.stderr or r.stdout)[-1200:]}')
    return r


def trim_segment(src, out, start, dur):
    run([FF, '-v', 'error', '-y', '-ss', str(start), '-t', str(dur), '-i', src,
         '-vf', 'scale=1080:1920:flags=lanczos,fps=25,setsar=1,format=yuv420p',
         '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out])


def contact_sheet(final_mp4, shots, path):
    from PIL import Image
    stills = []
    tmpd = os.path.join(OUT, 'stills_tmp')
    os.makedirs(tmpd, exist_ok=True)
    try:
        for s in shots:
            p = os.path.join(tmpd, f"s{s['i']:02d}.png")
            run([FF, '-v', 'error', '-y', '-ss', str(s['start'] + s['dur'] / 2), '-i', final_mp4,
                 '-frames:v', '1', p])
            stills.append(Image.open(p).resize((360, 640), Image.LANCZOS))
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    cols, rows = 4, -(-len(stills) // 4)
    sheet = Image.new('RGB', (cols * 360, rows * 640), (10, 10, 16))
    for k, im in enumerate(stills):
        sheet.paste(im, ((k % cols) * 360, (k // cols) * 640))
    sheet.save(path, quality=88)
    return path


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--plan-only', action='store_true')
    ap.add_argument('--seconds-per-line', type=float, default=4.2)
    a = ap.parse_args()
    t0 = time.time()
    timings = {}
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(ENGINE_DIR, exist_ok=True)

    script_path = os.path.join(OUT, 'script.txt')
    if not os.path.exists(script_path):
        open(script_path, 'w', encoding='utf-8').write('\n'.join(scene_router.DEMO_LINES) + '\n')
    lines = [ln.strip() for ln in open(script_path, encoding='utf-8')
             if ln.strip() and not ln.strip().startswith('#')]

    # 1) synth bed at 100 BPM, then route + beat-snap with Librosa when available
    ts = time.time()
    prov_total = a.seconds_per_line * len(lines)
    bed_path = os.path.join(OUT, 'bed.wav')
    bed = synth_bed(bed_path, prov_total + 2.0, bpm=100.0)
    timings['bed_synth'] = round(time.time() - ts, 1)
    ts = time.time()
    plan = scene_router.plan(lines, a.seconds_per_line, audio=bed_path, fps=FPS)
    if plan.get('audio') and 'error' in plan['audio']:
        plan = scene_router.plan(lines, a.seconds_per_line, bpm=100.0, fps=FPS)
        plan['audio'] = {**plan['audio'], 'note': 'librosa unavailable; snapped to the synth 100 BPM grid'}
    timings['route_librosa'] = round(time.time() - ts, 1)
    json.dump(plan, open(os.path.join(OUT, 'plan.json'), 'w'), indent=1, ensure_ascii=False)
    total = plan['total_s']
    log(t0, f"plan: {len(lines)} lines -> {total}s, beat={plan['beat_len_s']}s, "
            f"audio={plan['audio']}")
    for s in plan['shots']:
        log(t0, f"  shot {s['i']}: route={s['route']} recipe={s['recipe']} grade={s['grade']} dur={s['dur']}")

    # 2) MG page for mg-routed shots
    mg_shots = [(s['dur'], s['text'], s['recipe']) for s in plan['shots'] if s['route'] == 'mg']
    mg_full = os.path.join(SHOTS, 'mg_full.mp4')
    mg_starts, acc = {}, 0.0
    for s in plan['shots']:
        if s['route'] == 'mg':
            mg_starts[s['i']] = acc
            acc += s['dur']
    open(os.path.join(OUT, 'mg_page.html'), 'w').write(mg_page_html(mg_shots))
    if a.plan_only:
        engine_shots = [s for s in plan['shots'] if s['route'] in ('2d', '3d') and s['recipe'] != 'rapier-rigid-bodies']
        open(os.path.join(ENGINE_DIR, 'story.js'), 'w').write(engine_story_js(engine_shots))
        write_captions(os.path.join(OUT, 'captions.ass'), plan['shots'])
        json.dump({'plan_only': True, 'total_s': total, 'timings': timings},
                  open(os.path.join(OUT, 'pipeline_report.json'), 'w'), indent=1)
        log(t0, 'plan-only done (plan.json, mg_page.html, engine story, captions.ass written)')
        return 0

    engine_shots = [s for s in plan['shots'] if s['route'] in ('2d', '3d') and s['recipe'] != 'rapier-rigid-bodies']
    ts = time.time()
    engine_info = {}
    if engine_shots and (a.force or any(not seg_ready(os.path.join(SHOTS, f"shot_{s['i']:02d}_raw.mp4")) for s in engine_shots)):
        engine_info = render_engine_segments(engine_shots, a.force)
    timings['engine_render'] = round(time.time() - ts, 1)
    log(t0, f'engine shots rendered ({len(engine_shots)} shots)')

    ts = time.time()
    if mg_shots and (a.force or not seg_ready(mg_full)):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'render_motion.py'),
                            'projects/module_tests/upgrade_pipeline/mg_page.html', mg_full,
                            '--fps', '25', '--w', '1080', '--h', '1920'],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            raise SystemExit('render_motion failed:\n' + (r.stderr or r.stdout)[-1500:])
        log(t0, 'MG page rendered: ' + (r.stdout.strip().splitlines() or [''])[-1])
    timings['mg_render'] = round(time.time() - ts, 1)

    # 3) per-shot segments (+ grades)
    import lemo_tools, manim_tools, pixel_fx_tools, rapier_tools
    seg_paths, seg_report = [], []
    for s in plan['shots']:
        i, dur = s['i'], s['dur']
        raw = os.path.join(SHOTS, f'shot_{i:02d}_raw.mp4')
        seg = os.path.join(SHOTS, f'shot_{i:02d}.mp4')
        info = {'i': i, 'route': s['route'], 'recipe': s['recipe'], 'grade': s['grade']}
        if seg_ready(seg) and not a.force:
            info['result'] = 'cached segment'
        else:
            ts = time.time()
            if s['route'] == 'mg':
                trim_segment(mg_full, raw, mg_starts[i], dur)
                info['result'] = 'render_motion trim'
            elif s['route'] == 'manim':
                info['result'] = manim_tools.render_finance(raw, seconds=dur)
            elif s['route'] == 'pixel':
                info['result'] = pixel_fx_tools.render(s.get('kind', 'burst'), raw, seconds=dur, fps=FPS)
            elif s['recipe'] == 'rapier-rigid-bodies':
                info['result'] = rapier_tools.render(raw, seconds=dur, backend='auto')
            else:  # engine-routed (2d / 3d incl. blender-premium fallback)
                info['result'] = 'engine via common.studio (rendered above)'
            if s['grade']:
                lemo_tools.apply_style(raw, seg, s['grade'])
                info['graded'] = s['grade']
            else:
                shutil.copyfile(raw, seg)
            info['render_s'] = round(time.time() - ts, 1)
        seg_paths.append(seg)
        seg_report.append(info)
        log(t0, f"shot {i} ({s['route']}/{s['recipe']}) -> {os.path.basename(seg)}")

    # 4) concat + captions + bed mix
    ts = time.time()
    write_captions(os.path.join(OUT, 'captions.ass'), plan['shots'])
    inputs, filt = [], []
    for k, p in enumerate(seg_paths):
        inputs += ['-i', p]
        filt.append(f'[{k}:v]scale=1080:1920:flags=lanczos,fps=25,setsar=1,format=yuv420p[v{k}]')
    filt.append(''.join(f'[v{k}]' for k in range(len(seg_paths))) + f'concat=n={len(seg_paths)}:v=1:a=0[vv]')
    filt.append('[vv]subtitles=captions.ass[vout]')
    mix_in = len(seg_paths)
    inputs += ['-i', bed_path]
    filt.append(f'[{mix_in}:a]atrim=0:{total},apad=whole_dur={total},alimiter=limit=0.95[aout]')
    final = os.path.join(OUT, 'final_test_film.mp4')
    run([FF, '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt),
         '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', str(total),
         '-movflags', '+faststart', final], cwd=OUT)
    timings['concat_mix'] = round(time.time() - ts, 1)
    sheet = contact_sheet(final, plan['shots'], os.path.join(OUT, 'contact_sheet.jpg'))
    timings['total'] = round(time.time() - t0, 1)

    report = {'plan': plan, 'bed': bed, 'segments': seg_report, 'engine': engine_info,
              'timings_s': timings,
              'final': {'path': 'projects/module_tests/upgrade_pipeline/final_test_film.mp4',
                        'duration_s': total, 'size_bytes': os.path.getsize(final)},
              'contact_sheet': 'projects/module_tests/upgrade_pipeline/contact_sheet.jpg'}
    json.dump(report, open(os.path.join(OUT, 'pipeline_report.json'), 'w'), indent=1, ensure_ascii=False)
    log(t0, f'DONE {final} ({total}s, {os.path.getsize(final)/1e6:.1f} MB) sheet={sheet}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
