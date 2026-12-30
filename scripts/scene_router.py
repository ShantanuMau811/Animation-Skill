#!/usr/bin/env python3
"""scene_router.py - decide, per script line, which tool renders the shot.

Philosophy (from the upgrade brief): the agent does NOT force pixel art or
3D physics into every video. Each storyboard line is classified by what the
line is *about*:

  route 'manim' : data explanation (charts/curves/compounding) -> manim_tools
  route 'pixel' : gaming / retro beats -> pixel_fx_tools (original sprites)
  route 'mg'    : numbers-on-screen, hooks, keyword rolls -> Shotcraft
                  recipes rendered as motion graphics (engine/motion.js,
                  the same stack as render_motion.py)
  route '2d'    : character dialogue, phone/screen OTS, slow push-ins ->
                  the studio engine (engine/play.js + world.js sets)
  route '3d'    : landscapes, streets, travel, action physics ->
                  engine 3D sets by default; Blender MCP only when a line
                  explicitly asks for premium 3D; Rapier only when a line
                  asks for physics (balls falling, pile-up, rigid bodies)

Every shot carries an optional Lemo-style grade (lemo_tools) chosen from
mood keywords. When an audio bed/voice track is supplied and Librosa is
installed, shot boundaries snap to the detected beat grid so cuts land on
the music. Without Librosa the router still plans with a fixed grid.

Usage:
  python3 scripts/scene_router.py projects/module_tests/upgrade_pipeline/script.txt
  python3 scripts/scene_router.py --demo --audio bed.wav --out plan.json
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _has(t, words):
    return any(w in t for w in words)


def classify(line):
    """Return dict(route, recipe, adapter, kind?) for one script line."""
    t = ' ' + line.lower() + ' '
    if _has(t, ['chart', 'graph', 'curve', 'growth', 'compound', 'interest',
                'percentage', 'percent', 'exponential', 'formula', 'balance gir',
                'paisa kaise badha']):
        return {'route': 'manim', 'recipe': 'manim-finance-chart',
                'adapter': 'manim_tools.render_finance'}
    if _has(t, ['game', 'arcade', 'retro', 'pixel', '8-bit', '8 bit',
                'level up', 'enemy', 'boss fight', '8bit']):
        if _has(t, ['coin', 'rupee', 'paisa', 'sikka', 'gold']):
            kind = 'coin'
        elif _has(t, ['heart', 'dil', 'life', 'hp ']):
            kind = 'heart'
        elif _has(t, ['gem', 'diamond', 'heera']):
            kind = 'gem'
        else:
            kind = 'burst'
        return {'route': 'pixel', 'recipe': f'pixel-{kind}',
                'adapter': 'pixel_fx_tools.render', 'kind': kind}
    if _has(t, ['physics', 'rigid body', 'pile up', 'pile-up', 'gir pada',
                'balls falling']) or ('balls' in t and 'fall' in t):
        return {'route': '3d', 'recipe': 'rapier-rigid-bodies',
                'adapter': 'rapier_tools.render'}
    if _has(t, ['bonus', 'reward', 'offer', 'kitna milega', 'crore', 'lakh', '₹', '$']) \
            or re.search(r'\d+\s*%', t):
        recipe = 'chart-live-moves' if _has(t, ['badhega', 'grow', 'trend', 'badhti']) \
            else 'counter-burst'
        return {'route': 'mg', 'recipe': recipe,
                'adapter': 'shotcraft recipe via engine/motion.js'}
    if _has(t, ['reel', 'follow', 'algorithm', 'bheekh', 'secret',
                'strategy', 'sach', 'truth', 'same']):
        return {'route': 'mg', 'recipe': 'vertical-word-roll',
                'adapter': 'shotcraft recipe via engine/motion.js'}
    if _has(t, ['phone', 'screen', 'app', 'website', 'account',
                'login', 'click', 'otp']):
        return {'route': '2d', 'recipe': 'ots-screen',
                'adapter': 'engine/play.js'}
    if _has(t, ['premium', 'blender']):
        return {'route': '3d', 'recipe': 'blender-premium',
                'adapter': 'blender_mcp_tools (+ three.js fallback)'}
    if _has(t, ['village', 'city', 'drone', 'mountain', 'river', 'beach',
                'street', 'road', 'ghar', 'gaon', 'aasmaan', 'sky',
                'safar', 'travel', 'bridge', 'station']):
        return {'route': '3d', 'recipe': 'wide-establishing',
                'adapter': 'engine/world.js sets'}
    if _has(t, ['dheere', 'slowly', 'chupke']):
        return {'route': '2d', 'recipe': 'push-in',
                'adapter': 'engine/play.js'}
    return {'route': '2d', 'recipe': 'studio-wide',
            'adapter': 'engine/play.js'}


def grade_for(line, route):
    t = line.lower()
    if route == 'pixel':
        return 'crt_broadcast'
    if _has(t, ['raat', 'night', 'andhera']):
        return 'noir_night'
    if _has(t, ['poster', 'print', 'deewar']):
        return 'risograph_print'
    if _has(t, ['app', 'website', 'screen', 'tech']):
        return 'hud_keynote'
    if _has(t, ['purana', 'purani', 'silent', 'zamana']):
        return 'silent_film'
    return None


def _snap(durations, beat_len):
    """Snap cumulative shot boundaries to the beat grid (min 2 beats/shot)."""
    out, t = [], 0.0
    for d in durations:
        target = t + d
        snapped = max(t + 2 * beat_len, round(target / beat_len) * beat_len)
        out.append(round(snapped - t, 3))
        t = snapped
    return out


def plan(lines, seconds_per_line=4.2, audio=None, bpm=None, fps=25):
    """Route every line; optionally snap cuts to a Librosa-analysed beat grid."""
    audio_info = None
    beat_len = None
    if bpm:
        beat_len = 60.0 / float(bpm)
        audio_info = {'tempo_bpm': float(bpm), 'source': 'manual --bpm'}
    elif audio:
        try:
            import librosa_tools
            audio_info = librosa_tools.analyze(audio)
            beat_len = 60.0 / audio_info['tempo_bpm']
            audio_info = {'tempo_bpm': audio_info['tempo_bpm'],
                          'duration_s': audio_info['duration_s'],
                          'beats': len(audio_info.get('beat_times', [])),
                          'source': audio}
        except Exception as e:
            audio_info = {'error': f'librosa unavailable ({e}); fixed grid used',
                          'source': audio}
    durations = [float(seconds_per_line)] * len(lines)
    if beat_len:
        durations = _snap(durations, beat_len)
    shots, t = [], 0.0
    for i, (line, dur) in enumerate(zip(lines, durations)):
        c = classify(line)
        shot = {'i': i, 'text': line, 'start': round(t, 3), 'dur': dur,
                'grade': grade_for(line, c['route']), **c}
        # frame-exact durations at the render fps
        shot['frames'] = max(1, round(dur * fps))
        shot['dur'] = round(shot['frames'] / fps, 3)
        shots.append(shot)
        t += shot['dur']
    return {'fps': fps, 'beat_len_s': round(beat_len, 3) if beat_len else None,
            'audio': audio_info, 'total_s': round(t, 3), 'shots': shots}


DEMO_LINES = [
    'Account phir zero ho gaya, ek minute ruk ja.',
    'Bonus reward shuru hota hai $100 se, maximum $500 tak.',
    'Dekho balance ka chart kaise girta hai, win se loss tak.',
    'Phir wahi same reels, same stories, follow ki bheekh.',
    'Phone pe account khula, screen pe zero dikha.',
    'Gaon ki sadak pe shaam dhal rahi thi, aasmaan laal tha.',
    'Game me coin gira, level up ho gaya bhai.',
    'Dheere dheere camera uske chehre ke paas gaya.',
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script', nargs='?')
    ap.add_argument('--demo', action='store_true')
    ap.add_argument('--audio', default='')
    ap.add_argument('--bpm', type=float, default=0)
    ap.add_argument('--seconds-per-line', type=float, default=4.2)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    if a.demo or not a.script:
        lines = DEMO_LINES
    else:
        lines = [ln.strip() for ln in open(a.script, encoding='utf-8')
                 if ln.strip() and not ln.strip().startswith('#')]
    p = plan(lines, a.seconds_per_line, audio=a.audio or None, bpm=a.bpm or None)
    if a.out:
        json.dump(p, open(a.out, 'w'), indent=1, ensure_ascii=False)
        print(f'plan -> {a.out} ({p["total_s"]}s, {len(p["shots"])} shots)')
    else:
        print(json.dumps(p, indent=1, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
