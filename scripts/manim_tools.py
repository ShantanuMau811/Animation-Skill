#!/usr/bin/env python3
"""manim_tools.py - Manim adapter for maths / finance / data animations.

Upstream: Manim Community Edition, https://github.com/ManimCommunity/manim
(MIT, PyPI `manim`). Native Manim needs the system Cairo/Pango libraries
(pycairo + manimpango); where those are missing (e.g. this sandbox) the
adapter falls back to a lightweight PIL chart render so scenes still
generate a working 1080x1920 visual. The fallback is reported honestly in
the return dict (`backend`) - never silently presented as native Manim.

Usage:
  python3 scripts/manim_tools.py --out chart.mp4 [--seconds 6]
  python3 scripts/manim_tools.py --status
"""
import argparse, importlib.util, math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SCENE_CODE = '''
from manim import *

class BalanceChart9x16(Scene):
    def construct(self):
        self.camera.background_color = "#0b0d18"
        title = Text("BALANCE", font_size=54, color=WHITE).to_edge(UP, buff=0.6)
        axes = Axes(x_range=[0, 10, 1], y_range=[0, 120, 20], width=7, height=9,
                    axis_config={"color": GREY}, tips=False).shift(DOWN * 0.4)
        curve = axes.plot(lambda x: 90 * math.exp(-0.25 * x) * math.sin(1.4 * x) + 95,
                          color=YELLOW)
        label = Text("WIN -> LOSS -> $0", font_size=40, color=RED).next_to(axes, DOWN)
        self.play(Write(title), Create(axes), run_time=1)
        self.play(Create(curve), run_time=3)
        self.play(Write(label), run_time=1)
        self.wait(0.5)
'''


def status():
    manim = importlib.util.find_spec('manim') is not None
    cairo = False
    pango = importlib.util.find_spec('manimpango') is not None
    if manim:
        try:
            import cairo as _c  # noqa: F401
            cairo = True
        except Exception:
            cairo = False
    ver = None
    if manim:
        try:
            import manim
            ver = manim.__version__
        except Exception:
            ver = 'present-but-broken'
    return {'manim': ver, 'cairo': cairo, 'manimpango': pango,
            'available': bool(manim and cairo and pango),
            'upstream': 'ManimCommunity/manim (MIT)'}


def _render_native(out, seconds):
    tmp = tempfile.mkdtemp(prefix='manim9x16_')
    scene = os.path.join(tmp, 'balance_chart.py')
    open(scene, 'w').write('import math\n' + SCENE_CODE)
    cmd = [sys.executable, '-m', 'manim', 'render', '-qm',
           '--pixel_width', '1080', '--pixel_height', '1920',
           '--format', 'mp4', '--media_dir', tmp, scene, 'BalanceChart9x16']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError('manim render failed: ' + (r.stderr or r.stdout)[-400:])
    import glob
    hits = sorted(glob.glob(tmp + '/**/*.mp4', recursive=True))
    if not hits:
        raise RuntimeError('manim produced no mp4')
    import shutil
    shutil.copy(hits[-1], out)
    return {'backend': 'manim-native', 'out': out}


def _render_fallback(out, seconds, fps=25, W=1080, H=1920):
    """PIL balance chart: line draws on, dips WIN->LOSS, lands on $0."""
    import media_ffmpeg
    from PIL import Image, ImageDraw, ImageFont
    ff = media_ffmpeg.find_ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg not found for fallback render')
    def _font(sz):
        for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                  '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
                  '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
        return None
    F_TITLE, F_AMT, F_PHASE = _font(68), _font(96), _font(64)
    data = [72, 80, 64, 88, 70, 52, 44, 30, 18, 8, 3, 0]
    n = max(1, round(seconds * fps))
    cmd = [ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for f in range(n):
            t = f / max(1, n - 1)
            im = Image.new('RGB', (W, H), (11, 13, 24))
            d = ImageDraw.Draw(im)
            d.text((W / 2, 150), 'BALANCE', fill=(255, 255, 255), anchor='mm', font=F_TITLE)
            x0, y0, x1, y1 = 130, 330, W - 130, H - 420
            d.line([x0, y1, x1, y1], fill=(120, 130, 160), width=4)
            d.line([x0, y0, x0, y1], fill=(120, 130, 160), width=4)
            for gv in range(5):
                yy = y0 + (y1 - y0) * gv / 4
                d.line([x0, yy, x1, yy], fill=(38, 44, 70), width=2)
            pts = []
            for i, v in enumerate(data):
                px = x0 + (x1 - x0) * i / (len(data) - 1)
                py = y1 - (y1 - y0) * v / 100
                pts.append((px, py))
            k = max(2, int(t * len(pts)))
            seg = pts[:k]
            if len(seg) > 1:
                d.line(seg, fill=(255, 217, 74), width=10, joint='curve')
            for (px, py) in seg:
                d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(255, 255, 255))
            cur = data[min(len(data) - 1, int(t * len(data)))]
            lo = 0.25 + 0.75 * t
            col = (255, int(217 * (1 - t * .6)), int(90 * t))
            d.text((W / 2, H - 300), f'${cur * 42:,}', fill=col, anchor='mm', font=F_AMT)
            phase = 'WIN' if t < .33 else ('LOSS' if t < .75 else '$0 ZERO')
            d.text((W / 2, H - 200), phase, fill=(124, 255, 178) if t < .33 else (255, 110, 92), anchor='mm', font=F_PHASE)
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError('fallback ffmpeg encode failed')
    return {'backend': 'pil-fallback (manim native unavailable)', 'out': out, 'frames': n}


def render_finance(out, seconds=6.0):
    st = status()
    if st['available']:
        try:
            return _render_native(out, seconds)
        except Exception as e:
            r = _render_fallback(out, seconds)
            r['native_error'] = str(e)[:300]
            return r
    r = _render_fallback(out, seconds)
    r['native_error'] = f"manim/cairo/pango unavailable: {st}"
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='manim_chart.mp4')
    ap.add_argument('--seconds', type=float, default=6)
    ap.add_argument('--status', action='store_true')
    a = ap.parse_args()
    if a.status:
        print(status())
        return 0
    print(render_finance(a.out, a.seconds))
    return 0


if __name__ == '__main__':
    sys.exit(main())
