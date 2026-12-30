#!/usr/bin/env python3
"""pixel_fx_tools.py - procedural pixel-art sprites + sprite animations.

No upstream dependency: sprites are original 16x16 pixel grids rendered with
PIL (nearest-neighbour upscale keeps pixels crisp) and encoded with the
project ffmpeg. This is the studio's Pixel FX module: use it ONLY when the
script calls for a retro/game/pixel motif (see scene_router.py) - never as a
default look.

Usage:
  python3 scripts/pixel_fx_tools.py coin|heart|burst|arrow|gem --out out.mp4 [--seconds 4 --fps 12]
  python3 scripts/pixel_fx_tools.py --list
"""
import argparse, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Palette chars: K outline, W highlight, G gold, g dark gold, R red, r dark red,
# P pink, C cyan, c dark cyan, Y yellow, B blue, S skin-ish white
SPRITES = {
 'coin': ({'K': (58, 38, 8), 'G': (246, 193, 47), 'g': (201, 150, 20), 'W': (255, 240, 180), 'Y': (255, 217, 74)}, [
  "....KKKKKKKK....",
  "..KKGGGGGGGGKK..",
  ".KGWWGGGGGGGGK.",
  ".KGWWYYYYYYggK.",
  "KGYYYYYYYYYYggK",
  "KGYYYKYYKYYyggK",
  "KGYYYKYYKYYyggK",
  "KGYYYYYYYYYYggK",
  "KGYYYYKKYYYYggK",
  "KGYYYKKKKYYyggK",
  "KGYYYYYYYYYYggK",
  "KGggggggggggKKK",
  ".KggggggggggK.",
  ".KKggggggggKK.",
  "...KKKKKKKK...",
  ".............."]),
 'heart': ({'K': (90, 10, 25), 'R': (228, 48, 47), 'r': (179, 36, 44), 'P': (255, 150, 170), 'W': (255, 230, 235)}, [
  "..............",
  "..KKK....KKK..",
  ".KRRRK..KRRRK.",
  "KRPPRRKKRRRRRK",
  "KRRRRRRRRRRRRK",
  "KRRRRRRRRRRrrK",
  ".KRRRRRRRRRrK.",
  "..KRRRRRRRrK..",
  "...KRRRRRrK...",
  "....KRRRrK....",
  ".....KRrK.....",
  "......KK......",
  "..............",
  "..............",
  "..............",
  ".............."]),
 'burst': ({'K': (122, 84, 16), 'Y': (255, 217, 74), 'W': (255, 246, 200), 'G': (246, 193, 47)}, [
  ".......KK.......",
  ".......KY.......",
  ".......KY.......",
  "......KYYK......",
  ".K....KYYK....K.",
  "..K..KYYYYK..K..",
  "...KYYKWWKYYK...",
  "KKKYKWWWWWWKYK KK".replace(' ', ''),
  "...KYYKWWKYYK...",
  "..K..KYYYYK..K..",
  ".K....KYYK....K.",
  "......KYYK......",
  ".......KY.......",
  ".......KY.......",
  ".......KK.......",
  "................"]),
 'arrow': ({'K': (140, 20, 16), 'R': (228, 48, 47), 'r': (179, 36, 44), 'W': (255, 200, 190)}, [
  ".....KKKKKK.....",
  "....KRRRRRRK....",
  "...KRWRRRRRRK...",
  "..KRRRRRRRRRRK..",
  ".KRRRRRRRRRRRRK.",
  "KRRRRRRRRRRRRRRK",
  "KKKKKKKKKKKKKKKK",
  "......KRRK......",
  "......KRRK......",
  "......KRrK......",
  "......KRrK......",
  "......KRrK......",
  "......KrrK......",
  ".....KKKKKK.....",
  "................",
  "................"]),
 'gem': ({'K': (18, 78, 86), 'C': (124, 227, 245), 'c': (43, 143, 140), 'W': (234, 251, 255), 'B': (90, 170, 220)}, [
  "...KKKKKKKKKK...",
  "..KCCCCCCCCCCK..",
  ".KCWCCCCBCcCCK.",
  "..KCCCCCCCCcK..",
  "...KCCCCCCcK...",
  "....KCCCCcK....",
  ".....KCCcK.....",
  "......KcK......",
  ".......K.......",
  "................",
  "................",
  "................",
  "................",
  "................",
  "................",
  "................"]),
}
KINDS = sorted(SPRITES)


def sprite_image(kind, px):
    """Render one sprite grid at px pixels per cell (nearest neighbour)."""
    from PIL import Image
    pal, rows = SPRITES[kind]
    n = len(rows)
    im = Image.new('RGBA', (n * px, n * px), (0, 0, 0, 0))
    pix = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.' or ch not in pal:
                continue
            r, g, b = pal[ch]
            for dy in range(px):
                for dx in range(px):
                    pix[x * px + dx, y * px + dy] = (r, g, b, 255)
    return im


def _bg(W, H):
    from PIL import Image
    im = Image.new('RGB', (W, H), (10, 10, 26))
    px = im.load()
    for y in range(H):
        t = y / H
        top = (18, 24, 58)
        bot = (6, 6, 16)
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    return im


def _draw_frame(t, kind, W, H):
    from PIL import Image, ImageDraw
    im = _bg(W, H)
    d = ImageDraw.Draw(im)
    # floor glow disc
    d.ellipse([W * .18, H * .78, W * .82, H * .86], fill=(24, 32, 70))
    cell = 34
    spr = sprite_image(kind, cell)
    w0, h0 = spr.size
    if kind == 'coin':
        sx = max(.16, abs(math.cos(t * 3.2)))
        spr = spr.resize((max(8, int(w0 * sx)), h0), Image.NEAREST)
        bob = math.sin(t * 2.4) * 26
        sparks = int(6 + 4 * math.sin(t * 5))
        for i in range(sparks):
            a = i * 2.4 + t * 2
            x = W / 2 + math.cos(a) * 330
            y = H * .44 + bob + math.sin(a) * 300
            d.rectangle([x - 9, y - 9, x + 9, y + 9], fill=(255, 217, 74))
    elif kind == 'heart':
        s = 1 + .13 * math.sin(t * 5.2)
        spr = spr.resize((int(w0 * s), int(h0 * s)), Image.NEAREST)
        bob = math.sin(t * 2) * 16
    elif kind == 'burst':
        spr = spr.rotate(math.sin(t * 1.5) * 14, resample=Image.NEAREST, expand=True)
        bob = 0
        for i in range(10):
            ph = (t * .9 + i / 10) % 1
            a = i * .628 + .4
            r = 180 + ph * 420
            x = W / 2 + math.cos(a) * r
            y = H * .44 + math.sin(a) * r * .8
            sz = max(4, int(26 * (1 - ph)))
            d.rectangle([x - sz, y - sz, x + sz, y + sz], fill=(255, 217, 74) if i % 2 else (228, 48, 47))
    elif kind == 'arrow':
        bob = abs(math.sin(t * 3.4)) * 90 - 40
    else:  # gem
        bob = math.sin(t * 2.2) * 22
        for i in range(8):
            a = i * .8 + t * 1.8
            x = W / 2 + math.cos(a) * 300
            y = H * .44 + bob + math.sin(a) * 260
            sz = 8 + int(7 * abs(math.sin(t * 6 + i)))
            d.rectangle([x - sz, y - sz, x + sz, y + sz], fill=(234, 251, 255))
    spr = spr.rotate(0, expand=False)
    x = int(W / 2 - spr.size[0] / 2)
    y = int(H * .44 - spr.size[1] / 2 + (bob if kind != 'coin' else bob))
    im.paste(spr, (x, y), spr)
    d.text((W / 2, H * .70), kind.upper() + ' FX', fill=(180, 200, 255), anchor='mm')
    return im


def render(kind, out, seconds=4.0, fps=12, W=1080, H=1920):
    import media_ffmpeg
    ff = media_ffmpeg.find_ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg not found')
    n = max(1, round(seconds * fps))
    cmd = [ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-an',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for f in range(n):
            im = _draw_frame(f / fps, kind, W, H)
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f'ffmpeg failed rendering pixel FX {kind}')
    return {'kind': kind, 'out': out, 'frames': n, 'fps': fps, 'size': [W, H]}


def status():
    import importlib.util
    pil = importlib.util.find_spec('PIL') is not None
    ff = None
    try:
        import media_ffmpeg
        ff = media_ffmpeg.find_ffmpeg()
    except Exception:
        ff = None
    return {'PIL': pil, 'ffmpeg': ff, 'available': bool(pil and ff),
            'kinds': list(KINDS), 'upstream': 'original procedural sprites (no upstream code)',
            'backend': 'PIL sprite grids -> ffmpeg rawvideo (1080x1920)'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', nargs='?', choices=KINDS)
    ap.add_argument('--out', default='pixel_fx.mp4')
    ap.add_argument('--seconds', type=float, default=4)
    ap.add_argument('--fps', type=int, default=12)
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list or not a.kind:
        print('pixel fx kinds:', ', '.join(KINDS))
        return 0
    print(render(a.kind, a.out, a.seconds, a.fps))
    return 0


if __name__ == '__main__':
    sys.exit(main())
