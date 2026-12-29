#!/usr/bin/env python3
"""earshot_tools.py - Earshot adapter (procedural SFX, optional/heavy parts off).

Earshot (Leonxlnx/earshot, MIT) makes catalogue-based sounds on CPU with NO
audio model and no network (`earshot make`); its listening models (CLAP etc.,
the `listen` extra: torch/transformers/librosa) are deliberately NOT required
here and stay opt-in upstream. This adapter therefore:
  * finds the `earshot` CLI (PATH, or the project venv) without importing it,
  * renders sounds from a text request (`make`), seeds recorded for reproducibility,
  * measures results with the lightweight FFmpeg module (loudness), never a model.

Repo rule preserved: the default film pipeline does not synthesise sounds.
Earshot audio is used only when a project explicitly opts in (e.g. a test/demo
project's `sfx/earshot_*.wav`), and every generated file is listed in the
project README/report. The existing recorded library in `sfx/` stays primary.

Usage:
  python3 scripts/earshot_tools.py status
  python3 scripts/earshot_tools.py make "soft whoosh" -o out.wav [--seed 7]
Install (optional): pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
  (the PyPI name `earshot` belongs to another project - see upstream README.)
"""
import argparse, json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def find_earshot():
    p = shutil.which('earshot')
    if p:
        return p
    for cand in ('/tmp/alexvenv/bin/earshot', os.path.expanduser('~/.local/bin/earshot')):
        if os.path.exists(cand):
            return cand
    return None


def status():
    exe = find_earshot()
    out = {'available': bool(exe), 'executable': exe, 'mode': 'catalogue-make (CPU, no model)',
           'listen_extra': 'not required / not installed by this adapter'}
    if exe:
        r = subprocess.run([exe, '--version'], capture_output=True, text=True)
        out['version'] = (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr) else None
    return out


def make(want, out, seed=None, fmt=None):
    exe = find_earshot()
    if not exe:
        raise RuntimeError('earshot CLI not found (optional install: pip install "earshot @ git+https://github.com/Leonxlnx/earshot")')
    cmd = [exe, 'make', want, '-o', out]
    if seed is not None:
        cmd += ['--seed', str(seed)]
    if fmt:
        cmd += ['--format', fmt]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'earshot make failed: {(r.stderr or r.stdout)[-500:]}')
    info = {'want': want, 'out': out, 'earshot': r.stdout.strip()}
    try:
        import media_ffmpeg
        info['loudness'] = media_ffmpeg.loudness(out)
    except Exception:
        pass
    return info


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('status')
    s = sub.add_parser('make'); s.add_argument('want'); s.add_argument('-o', required=True)
    s.add_argument('--seed', type=int); s.add_argument('--format')
    a = ap.parse_args()
    if a.cmd == 'status':
        print(json.dumps(status(), indent=1, ensure_ascii=False))
        sys.exit(0 if status()['available'] else 3)
    print(json.dumps(make(a.want, a.o, a.seed, a.format), indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
