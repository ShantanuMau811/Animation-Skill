#!/usr/bin/env python3
"""librosa_tools.py - lazy Librosa adapter (audio analysis / beat sync).

Upstream: https://github.com/librosa/librosa (ISC license, PyPI `librosa`).
Lazy: librosa is only imported when a function is called; the doctor probes
availability with find_spec so the core pipeline never pays the import cost.

Usage:
  python3 scripts/librosa_tools.py AUDIO.wav|mp3 [--out beats.json]
  python3 scripts/librosa_tools.py --status
"""
import argparse, importlib.util, json, sys


class Unavailable(RuntimeError):
    pass


def status():
    spec = importlib.util.find_spec('librosa')
    ver = None
    if spec:
        try:
            import librosa
            ver = librosa.__version__
        except Exception:
            ver = 'present-but-broken'
    return {'librosa': ver, 'available': bool(spec)}


def analyze(path, sr=22050, max_onsets=240):
    """Tempo, beat times, onset times and energy summary for an audio file."""
    if not importlib.util.find_spec('librosa'):
        raise Unavailable('librosa not installed (pip install librosa)')
    import librosa
    import numpy as np
    y, sr = librosa.load(path, sr=sr, mono=True)
    if y.size == 0:
        raise Unavailable(f'no audio decoded from {path}')
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = [round(float(x), 3) for x in librosa.frames_to_time(beats, sr=sr)]
    onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
    rms = librosa.feature.rms(y=y)[0]
    hop = 512
    energy = [round(float(v), 4) for v in rms[:: max(1, len(rms) // 120)]]
    return {
        'source': path,
        'duration_s': round(len(y) / sr, 3),
        'sample_rate': sr,
        'tempo_bpm': round(float(np.atleast_1d(tempo)[0]), 2),
        'beat_times': beat_times,
        'beat_count': len(beat_times),
        'onset_times': [round(float(x), 3) for x in onsets[:max_onsets]],
        'onset_count': int(len(onsets)),
        'rms_mean': round(float(rms.mean()), 5),
        'rms_max': round(float(rms.max()), 5),
        'energy_curve_120': energy,
        'energy_hop_frames': hop,
    }


def beat_markers(path, sr=22050):
    """Beat times only - for MG playbar markers / cut sync."""
    return analyze(path, sr=sr)['beat_times']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio', nargs='?')
    ap.add_argument('--out')
    ap.add_argument('--status', action='store_true')
    a = ap.parse_args()
    if a.status or not a.audio:
        print(json.dumps(status(), indent=1))
        return 0
    r = analyze(a.audio)
    if a.out:
        json.dump(r, open(a.out, 'w'), indent=1)
        print(f"{a.out}: {r['duration_s']}s tempo={r['tempo_bpm']}bpm beats={r['beat_count']} onsets={r['onset_count']}")
    else:
        print(json.dumps({k: r[k] for k in ('duration_s', 'tempo_bpm', 'beat_count', 'onset_count', 'rms_mean')}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
