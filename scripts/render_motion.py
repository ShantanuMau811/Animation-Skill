#!/usr/bin/env python3
"""render_motion.py - deterministic frame-step renderer for motion.js demos.

Serves the repo root over HTTP, opens the demo page in Chromium, steps the
page's virtual clock frame by frame (window.__frame(t)), captures PNGs and
encodes an MP4. Marker sounds (window.__markers: {t,label,sfx,gain,dur}) are
mixed from the EXISTING sfx library at their exact times with ffmpeg adelay
(no synthesised sounds), plus a silent base track.

Usage: python3 scripts/render_motion.py projects/motion_demo/demo.html projects/motion_demo/motion_demo.mp4 [--fps 25 --w 1280 --h 720]
Env: same sandbox conventions as the studio (venv python, /tmp/chromium fallback).
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_chromium():
    for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'):
        p = shutil.which(n)
        if p:
            return p
    import glob as g
    for pat in ('/tmp/chromium', '/opt/pw-browsers/chromium*/chrome-linux*/chrome',
                os.path.expanduser('~/.cache/ms-playwright/chromium*/chrome-linux*/chrome')):
        hits = sorted(g.glob(pat))
        if hits:
            return hits[0]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('page')          # e.g. projects/motion_demo/demo.html (repo-relative)
    ap.add_argument('out')           # output mp4 path
    ap.add_argument('--fps', type=int, default=25)
    ap.add_argument('--w', type=int, default=1280)
    ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--keep-frames', action='store_true')
    a = ap.parse_args()

    exe = find_chromium()
    if not exe:
        sys.exit('chromium not found (install playwright chromium or set /tmp/chromium)')

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *x, **kw):
            super().__init__(*x, directory=ROOT, **kw)
        def log_message(self, *x):
            pass

    srv = ThreadingHTTPServer(('127.0.0.1', 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{port}/{a.page.lstrip("/")}'

    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix='motion_frames_')
    with sync_playwright() as pw:
        env = dict(os.environ)
        if os.path.isdir('/tmp/al2023/lib'):  # sandbox Chromium deps (sparticuz); no-op elsewhere
            env['LD_LIBRARY_PATH'] = '/tmp/al2023/lib' + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        b = pw.chromium.launch(executable_path=exe, env=env, args=[
            '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
            '--ignore-gpu-blocklist', '--no-sandbox'])
        pg = b.new_page(viewport={'width': a.w, 'height': a.h})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        pg.goto(url)
        pg.wait_for_function('window.__frame !== undefined', timeout=30000)
        dur = pg.evaluate('window.__duration || 10')
        markers = pg.evaluate('window.__markers || []')
        n = round(dur * a.fps)
        for f in range(n):
            t = f / a.fps
            pg.evaluate(f'window.__frame({t})')
            pg.screenshot(path=f'{tmp}/f{f:05d}.png')
            if f % 50 == 0:
                print(f'frame {f}/{n}', flush=True)
        b.close()
    srv.shutdown()
    if errors:
        print('PAGE ERRORS:', errors[:5], file=sys.stderr)

    # audio: finite silent base + library SFX at marker times (exact adelay in ms)
    inputs = ['-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=44100:cl=stereo']
    filt, idx = [], 0
    for m in markers:
        src = os.path.join(ROOT, 'sfx', m.get('sfx', '') + '.ogg')
        if not os.path.exists(src):
            print(f'WARNING marker sfx missing in library: {m}', file=sys.stderr)
            continue
        idx += 1
        inputs += ['-i', src]
        ms = int(m['t'] * 1000)
        filt.append(f'[{idx + 1}:a]atrim=0:{m.get("dur", 1)},asetpts=PTS-STARTPTS,aresample=44100,'
                    f'pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms},volume={m.get("gain", 0.7)}[a{idx}]')
    labels = '[1:a]' + ''.join(f'[a{i}]' for i in range(1, idx + 1))  # input0=video, input1=silent base
    filt.append(f'{labels}amix=inputs={idx + 1}:duration=first:normalize=0[aout]')

    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        import imageio_ffmpeg; ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, '-y', '-loglevel', 'error', '-framerate', str(a.fps),
           '-i', f'{tmp}/f%05d.png'] + inputs + [
           '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[aout]',
           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
           '-c:a', 'aac', '-b:a', '128k', '-shortest', a.out]
    subprocess.run(cmd, check=True)
    print(f'DONE {a.out} ({dur}s @ {a.fps}fps, {n} frames, {idx} marker sounds mixed)')
    if not a.keep_frames:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
