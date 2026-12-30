#!/usr/bin/env python3
"""lemo_tools.py - Lemo Opuscar cinematic-style grade adapter.

Upstream: Lemo Opuscar, https://github.com/lemomo-ai/lemo-opuscar - a toolbox
of 99 film styles made entirely in code (Claude Code skill). Licenses are
mixed upstream: code MIT, style prompts/docs CC BY-NC 4.0, demo films
CC BY 4.0. Because the style *prompts* are non-commercial and the repo is
~217 MB, this adapter does NOT vendor upstream prompts or demos. Instead it
implements a small set of ORIGINAL grade presets inspired by the same style
families (film texture, CRT/VHS, print, HUD/keynote), applied with ffmpeg
(eq/hue/noise/vignette/unsharp) to this studio's own renders. The storyboard
first workflow (show key shots in the real style before committing) matches
this studio's storyboard.py gate.

Usage:
  python3 scripts/lemo_tools.py --list
  python3 scripts/lemo_tools.py IN.mp4 OUT.mp4 --style crt_broadcast
"""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STYLES = {
 'silent_film': dict(name='Silent film', desc='desaturated warm monochrome-leaning grade + grain + vignette',
   eq='saturation=0.32:contrast=1.18:brightness=0.04', hue=8, noise=14, vignette=1.0, unsharp='3:3:0.4'),
 'crt_broadcast': dict(name='CRT broadcast', desc='soft broadcast tube look: lifted blacks, chroma bleed, grain, deep vignette',
   eq='saturation=0.82:contrast=1.05:brightness=0.03', hue=-10, noise=18, vignette=1.5, unsharp='5:5:0.5'),
 'vhs_found': dict(name='VHS found footage', desc='worn tape: faded colour, heavy noise, soft edges',
   eq='saturation=0.68:contrast=0.96:brightness=0.01', hue=-18, noise=22, vignette=1.3, unsharp='7:7:0.35'),
 'risograph_print': dict(name='Risograph print', desc='ink-print punch: saturated, contrasty, slight misregistration hue, light grain',
   eq='saturation=1.38:contrast=1.12:brightness=0.0', hue=14, noise=8, vignette=0.35, unsharp='3:3:0.7'),
 'hud_keynote': dict(name='HUD keynote', desc='clean tech keynote: crisp, contrasty, bright, sharpened',
   eq='saturation=1.12:contrast=1.28:brightness=0.05', hue=0, noise=0, vignette=0.0, unsharp='5:5:0.9'),
 'noir_night': dict(name='Noir night', desc='crushed shadows, cold tint, strong vignette for night scenes',
   eq='saturation=0.45:contrast=1.35:brightness=-0.03', hue=-22, noise=10, vignette=1.8, unsharp='3:3:0.5'),
}


def status():
    return {'styles': sorted(STYLES), 'upstream': 'lemomo-ai/lemo-opuscar',
            'license_note': 'upstream code MIT; style prompts CC BY-NC 4.0 (not vendored); presets here are original',
            'vendored': False, 'available': True}


def filter_for(style, W=1080, H=1920):
    if style not in STYLES:
        raise KeyError(f'unknown style {style}; choose from {sorted(STYLES)}')
    s = STYLES[style]
    parts = [f'scale={W}:{H}:flags=lanczos', f"eq={s['eq']}"]
    if s['hue']:
        parts.append(f"hue=h={s['hue']}")
    if s['noise']:
        parts.append(f"noise=alls={s['noise']}:allf=t")
    if s['vignette']:
        parts.append(f"vignette=angle={s['vignette']}")
    if s.get('unsharp'):
        parts.append(f"unsharp={s['unsharp']}")
    return ','.join(parts)


def apply_style(src, out, style):
    import media_ffmpeg
    ff = media_ffmpeg.find_ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg not found')
    vf = filter_for(style)
    cmd = [ff, '-v', 'error', '-y', '-i', src, '-vf', vf,
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:  # source may have no audio stream
        cmd2 = [ff, '-v', 'error', '-y', '-i', src, '-vf', vf, '-an',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
        r = subprocess.run(cmd2, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError('lemo grade failed: ' + (r.stderr or '')[-300:])
    return {'style': style, 'filter': vf, 'out': out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='?')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--style', default='crt_broadcast')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list or not a.src:
        for k, v in STYLES.items():
            print(f"{k:18} {v['name']}: {v['desc']}")
        return 0
    print(apply_style(a.src, a.out, a.style))
    return 0


if __name__ == '__main__':
    sys.exit(main())
