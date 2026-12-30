#!/usr/bin/env python3
"""toolchain_doctor.py - lazy availability report for the whole toolchain.

Checks each module without importing heavy optional stacks (importlib
find_spec / filesystem / version probes only). --live additionally pings the
Openverse API. Exit 0 when the CORE pipeline (python deps for the existing
studio + ffmpeg) is present; optional modules report their own status and do
not fail the doctor. See docs/reports/TOOLCHAIN_REPORT.md for the integration map.
The upgrade modules (librosa / pixel FX / manim / shotcraft / lemo styles /
blender-mcp / rapier 3D physics) are probed lazily in the same spirit:
their adapters expose status() and report a lightweight fallback when the
native stack is missing, so the studio never hard-depends on any of them.

Usage: python3 scripts/toolchain_doctor.py [--live] [--json]
"""
import argparse, importlib.util, json, os, platform, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _pkg_version_from_json(path):
    try:
        return json.load(open(path)).get('version')
    except Exception:
        return None


def _upgrade_modules():
    """Lazy status() probes for the seven upgrade adapters (never raises)."""
    out = {}
    for name, mod in (('librosa', 'librosa_tools'), ('pixel_fx', 'pixel_fx_tools'),
                      ('manim', 'manim_tools'), ('shotcraft', 'shotcraft_tools'),
                      ('lemo_styles', 'lemo_tools'), ('blender_mcp', 'blender_mcp_tools'),
                      ('rapier_3d', 'rapier_tools')):
        try:
            m = __import__(mod)
            st = m.status()
            out[name] = {'available': bool(st.get('available')), 'detail': st}
        except Exception as e:
            out[name] = {'available': False, 'error': str(e)[:160]}
    out['scene_router'] = {'available': True,
                           'detail': {'note': 'pure-logic per-scene tool selection (scripts/scene_router.py)'}}
    return out


def report(live=False):
    import media_ffmpeg
    r = {'python': sys.version.split()[0], 'platform': platform.machine(),
         'ffmpeg': media_ffmpeg.doctor(),
         'node': shutil.which('node')}
    if r['node']:
        nv = subprocess.run(['node', '--version'], capture_output=True, text=True)
        r['node_version'] = nv.stdout.strip()
    rem = os.path.join(ROOT, 'remotion')
    r['remotion'] = {
        'declared': _pkg_version_from_json(os.path.join(rem, 'node_modules', 'remotion', 'package.json')),
        'renderer': _pkg_version_from_json(os.path.join(rem, 'node_modules', '@remotion', 'renderer', 'package.json')),
        'installed': os.path.isdir(os.path.join(rem, 'node_modules')),
        'note': 'render via remotion/render.mjs (concurrency=1 default; REMOTION_CHROMIUM reuses an existing Chromium)'}
    import whisper_tools
    r['whisper'] = {**whisper_tools.backend_status(),
                    'models_downloaded_by_default': False,
                    'note': 'faster-whisper preferred on CPU; openai-whisper optional (torch/triton heavy)'}
    import earshot_tools
    r['earshot'] = earshot_tools.status()
    r['openverse'] = {'api': 'https://api.openverse.org/v1',
                      'live_checked': False,
                      'note': 'offline --fixture mode supported; registry records license + source URL per asset'}
    if live:
        try:
            import openverse as ov
            d = ov.search_api('test', 'image', page_size=1)
            r['openverse'].update({'live_checked': True, 'reachable': True, 'result_count': d.get('result_count')})
        except Exception as e:
            r['openverse'].update({'live_checked': True, 'reachable': False, 'error': str(e)[:200]})
    r['shotcraft'] = {'reference': 'references/shotcraft.md',
                     'present': os.path.exists(os.path.join(ROOT, 'references', 'shotcraft.md')),
                     'upstream': 'https://github.com/Vincentwei1021/video-shotcraft (Apache-2.0)'}
    r['existing_pipeline'] = {'audiocore': importlib.util.find_spec('audiocore') is not None,
                              'captions': os.path.exists(os.path.join(ROOT, 'scripts', 'captions.py')),
                              'motion_js': os.path.exists(os.path.join(ROOT, 'engine', 'motion.js'))}
    r['upgrade_modules'] = _upgrade_modules()
    r['core_ok'] = bool(r['ffmpeg']['ffmpeg']) and r['existing_pipeline']['audiocore']
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--live', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    r = report(a.live)
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        def show(k, v):
            print(f'{k:18} {v}')
        show('python', r['python'] + f" ({r['platform']})")
        show('ffmpeg', r['ffmpeg']['ffmpeg_version'] or 'NOT FOUND')
        show('ffprobe', (r['ffmpeg']['ffprobe_version'] or 'not found (ffmpeg -i parsing used)'))
        show('node', f"{r.get('node_version')} remotion={r['remotion']['declared']} renderer={r['remotion']['renderer']}")
        show('whisper', f"faster-whisper={r['whisper']['faster-whisper']} openai-whisper={r['whisper']['openai-whisper']} (no auto-download)")
        show('earshot', f"available={r['earshot']['available']} {r['earshot'].get('version') or ''}")
        show('openverse', f"live={r['openverse'].get('reachable', 'unchecked')}")
        show('shotcraft', f"reference present={r['shotcraft']['present']}")
        up = r.get('upgrade_modules', {})
        show('upgrades', ', '.join(f"{k}={'native' if v.get('available') else 'fallback'}"
                                   for k, v in up.items()))
        show('core pipeline', 'OK' if r['core_ok'] else 'PROBLEM')
    sys.exit(0 if r['core_ok'] else 1)


if __name__ == '__main__':
    main()
