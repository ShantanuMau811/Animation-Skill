#!/usr/bin/env python3
"""media_ffmpeg.py - FFmpeg module for the Animation-Skill toolchain.

Single owner of every ffmpeg/ffprobe invocation in the toolchain: binary
discovery (system ffmpeg, else the imageio-ffmpeg wheel bundled in the venv),
low-concurrency encode presets for CPU-only machines, probing (ffprobe JSON
when available, parsed `ffmpeg -i` otherwise), loudness checks, contact
sheets, and final assembly (video concat + one continuous supplied-narration
track + optional timed SFX).

Presets (x264, threads capped for a 2-core/4-thread CPU machine):
  preview - veryfast, crf 23 (lightweight review renders)
  final   - medium,  crf 18 (optional high-quality delivery encode)

Usage:
  python3 scripts/media_ffmpeg.py doctor
  python3 scripts/media_ffmpeg.py smoke WORKDIR
  python3 scripts/media_ffmpeg.py probe FILE
  python3 scripts/media_ffmpeg.py loudness FILE
  python3 scripts/media_ffmpeg.py contact FILE OUT.jpg [--at 1,3,5]
  python3 scripts/media_ffmpeg.py assemble OUT.mp4 VIDEO... [--voice WAV] [--preset preview|final]
"""
import argparse, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESETS = {
    'preview': {'preset': 'veryfast', 'crf': '23', 'audio_k': '96k'},
    'final': {'preset': 'medium', 'crf': '18', 'audio_k': '160k'},
}


def find_ffmpeg():
    p = shutil.which('ffmpeg')
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    for cand in ('/tmp/alexvenv/bin/ffmpeg', os.path.expanduser('~/.local/bin/ffmpeg')):
        if os.path.exists(cand):
            return cand
    return None


def find_ffprobe():
    p = shutil.which('ffprobe')
    if p:
        return p
    d = os.path.dirname(find_ffmpeg() or '')
    cand = os.path.join(d, 'ffprobe') if d else ''
    return cand if cand and os.path.exists(cand) else None


FFMPEG = find_ffmpeg
FFPROBE = find_ffprobe


def _run(args, check=True):
    return subprocess.run(args, capture_output=True, text=True, check=check)


def version_line(binary):
    if not binary:
        return None
    r = _run([binary, '-version'], check=False)
    return (r.stdout or r.stderr).splitlines()[0] if (r.stdout or r.stderr) else None


def probe(path):
    """Return {'duration', 'streams':[{codec_type,codec_name,width,height}], 'source'}."""
    fp = find_ffprobe()
    if fp:
        r = _run([fp, '-v', 'error', '-show_entries',
                  'format=duration:stream=codec_type,codec_name,width,height', '-of', 'json', path])
        d = json.loads(r.stdout)
        return {'duration': float(d.get('format', {}).get('duration', 0) or 0),
                'streams': d.get('streams', []), 'source': 'ffprobe'}
    r = _run([find_ffmpeg(), '-i', path], check=False)
    txt = r.stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', txt)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    streams = []
    for line in txt.splitlines():
        if 'Stream #' not in line:
            continue
        sm = re.search(r'(Video|Audio):\s*([A-Za-z0-9_]+)', line)
        if not sm:
            continue
        st = {'codec_type': sm.group(1).lower(), 'codec_name': sm.group(2)}
        mm = re.search(r'(\d{2,5})x(\d{2,5})', line)
        if mm:
            st['width'], st['height'] = int(mm.group(1)), int(mm.group(2))
        streams.append(st)
    return {'duration': dur, 'streams': streams, 'source': 'ffmpeg-i-parse'}


def loudness(path, start=None, dur=None):
    args = [find_ffmpeg()]
    if start is not None:
        args += ['-ss', str(start)]
    if dur is not None:
        args += ['-t', str(dur)]
    args += ['-i', path, '-af', 'volumedetect', '-f', 'null', '-']
    r = _run(args, check=False)
    out = {}
    for k in ('mean_volume', 'max_volume'):
        m = re.search(rf'{k}: ([-\d.]+) dB', r.stderr)
        out[k] = float(m.group(1)) if m else None
    return out


def encode(src, out, preset='preview', threads=2, voice=None, voice_gain=1.0):
    p = PRESETS[preset]
    cmd = [find_ffmpeg(), '-y', '-loglevel', 'error', '-i', src]
    if voice:
        cmd += ['-i', voice]
    cmd += ['-map', '0:v']
    if voice:
        cmd += ['-map', '1:a', '-af', f'volume={voice_gain}']
    cmd += ['-c:v', 'libx264', '-preset', p['preset'], '-crf', p['crf'],
            '-threads', str(threads), '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', p['audio_k'], '-shortest', out]
    _run(cmd)
    return out


def assemble(out, videos, voice=None, preset='preview', threads=2):
    """Concat video segments (re-encoded, exact) under one continuous voice track.

    Uses the concat FILTER with settb=AVTB/fps normalisation per input: the
    concat demuxer silently corrupts timing when segments have different
    timebases (e.g. Remotion's compositor MP4s vs the studio's), collapsing
    a segment to its last frame. Verified against projects/toolchain_test_crypluv.
    """
    p = PRESETS[preset]
    inputs = []
    for v in videos:
        inputs += ['-i', v]
    if voice:
        inputs += ['-i', voice]
    labels = ''.join(f'[{i}:v]settb=AVTB,setsar=1,fps=25,format=yuv420p[v{i}];' for i in range(len(videos)))
    filt = labels + ''.join(f'[v{i}]' for i in range(len(videos))) + f'concat=n={len(videos)}:v=1:a=0[vout]'
    cmd = [find_ffmpeg(), '-y', '-loglevel', 'error'] + inputs + [
        '-filter_complex', filt, '-map', '[vout]']
    if voice:
        cmd += ['-map', f'{len(videos)}:a']
    cmd += ['-c:v', 'libx264', '-preset', p['preset'], '-crf', p['crf'],
            '-threads', str(threads), '-pix_fmt', 'yuv420p', '-r', '25']
    if voice:
        cmd += ['-c:a', 'aac', '-b:a', p['audio_k'], '-shortest']
    cmd += [out]
    _run(cmd)
    return out


def contact_sheet(video, out, at=(0.5, 2.0, 4.0), cols=3):
    if not find_ffmpeg():
        raise RuntimeError('ffmpeg not found')
    frames = []
    for i, t in enumerate(at):
        f = f'{out}.f{i}.png'
        _run([find_ffmpeg(), '-loglevel', 'error', '-y', '-ss', str(t), '-i', video,
              '-frames:v', '1', '-vf', 'scale=426:-1', f])
        frames.append(f)
    from PIL import Image
    ims = [Image.open(f) for f in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows), 'black')
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
    for f in frames:
        os.unlink(f)
    return out


def doctor():
    ff, fp = find_ffmpeg(), find_ffprobe()
    return {'ffmpeg': ff, 'ffmpeg_version': version_line(ff),
            'ffprobe': fp, 'ffprobe_version': version_line(fp) if fp else None,
            'presets': PRESETS, 'default_threads': 2}


def smoke(workdir):
    os.makedirs(workdir, exist_ok=True)
    raw = os.path.join(workdir, 'smoke_raw.mp4')
    enc = os.path.join(workdir, 'smoke.mp4')
    _run([find_ffmpeg(), '-y', '-loglevel', 'error', '-f', 'lavfi',
          '-i', 'color=c=0x123a5e:s=640x360:r=25:d=1', '-f', 'lavfi',
          '-i', 'anullsrc=r=44100:cl=stereo', '-t', '1', '-shortest', raw])
    encode(raw, enc, preset='preview')
    info = probe(enc)
    sheet = contact_sheet(enc, os.path.join(workdir, 'smoke_sheet.jpg'), at=(0.5,))
    return {'encoded': enc, 'probe': info, 'contact_sheet': sheet,
            'loudness': loudness(enc)}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('doctor')
    s = sub.add_parser('smoke'); s.add_argument('workdir')
    s = sub.add_parser('probe'); s.add_argument('file')
    s = sub.add_parser('loudness'); s.add_argument('file')
    s = sub.add_parser('contact'); s.add_argument('file'); s.add_argument('out')
    s.add_argument('--at', default='0.5,2,4')
    s = sub.add_parser('assemble'); s.add_argument('out'); s.add_argument('videos', nargs='+')
    s.add_argument('--voice'); s.add_argument('--preset', default='preview', choices=list(PRESETS))
    s.add_argument('--threads', type=int, default=2)
    a = ap.parse_args()
    if a.cmd == 'doctor':
        print(json.dumps(doctor(), indent=1, ensure_ascii=False))
    elif a.cmd == 'smoke':
        print(json.dumps(smoke(a.workdir), indent=1, ensure_ascii=False))
    elif a.cmd == 'probe':
        print(json.dumps(probe(a.file), indent=1, ensure_ascii=False))
    elif a.cmd == 'loudness':
        print(json.dumps(loudness(a.file), indent=1, ensure_ascii=False))
    elif a.cmd == 'contact':
        print(contact_sheet(a.file, a.out, at=tuple(float(x) for x in a.at.split(','))))
    elif a.cmd == 'assemble':
        print(assemble(a.out, a.videos, voice=a.voice, preset=a.preset, threads=a.threads))


if __name__ == '__main__':
    main()
