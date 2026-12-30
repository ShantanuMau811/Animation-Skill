#!/usr/bin/env python3
"""blender_mcp_tools.py - Blender MCP adapter (optional advanced 3D).

Upstream: Blender MCP by ahujasid (https://github.com/ahujasid/mcp-for-blender,
GPL-3.0) - an MCP server + Blender addon that lets an LLM drive Blender.
Integration stance for this studio:
- NO upstream code is vendored (GPL-3.0 copyleft; the MCP server runs as an
  external subprocess against a locally installed Blender, which is the
  upstream's intended use).
- Blender itself is a ~300 MB native install with GPU-friendly rendering;
  it is OPTIONAL. When `blender` is not on PATH (CI, low-spec machines),
  3D scenes fall back to this studio's own three.js sets (engine/world.js),
  which render the same storyboards at a fraction of the cost.
- The agent selects Blender only for scenes explicitly flagged premium-3D
  (see scene_router.py); default 3D is the lightweight three.js path.

Usage:
  python3 scripts/blender_mcp_tools.py --status
  python3 scripts/blender_mcp_tools.py --write-fallback DIR   (three.js story.js)
"""
import argparse, json, os, shutil, sys

UPSTREAM = {'repo': 'ahujasid/mcp-for-blender', 'license': 'GPL-3.0',
            'url': 'https://github.com/ahujasid/mcp-for-blender'}


def status():
    exe = shutil.which('blender')
    return {'blender_binary': exe, 'available': bool(exe),
            'upstream': UPSTREAM, 'vendored': False,
            'fallback': 'three.js engine sets (engine/world.js)'}


FALLBACK_STORY = '''// Blender-MCP fallback scene: rendered with the studio three.js engine
// (SETS) when Blender is unavailable. Same storyboard contract (9:16).
export const cast = {
  hero: { base: 'hero', top: 'hoodie', topC: 'red', pant: 'black', shoe: 'sneaker', hair: 'short', hairC: ['#6b3f22', '#4c2b16'] },
};
export default {
  title: 'THREEJS FALLBACK 3D', aspect: '9:16', fps: 25, length: 6, season: 'summer', filmBars: 0.04,
  shots: [
    { t: 0, vo: 'Fallback three dimensional scene.', set: 'villageSquare',
      cam: { on: [0, 1, 0], h: 3.1, span: 3.6, push: .06 },
      props: [
        { name: 'hotAirBalloon', at: [1.6, -6], y: 2.1, scale: 1.0, shadow: false },
        { name: 'taxi', at: [-2.2, -1.2], scale: 1.0 },
      ],
      actors: [ { id: 'hero', at: [0, .4], face: 'happy', pose: 'wave' } ],
      fx: ['sparkle'] },
  ],
};
'''


def write_fallback(directory):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, 'story.js')
    open(path, 'w').write(FALLBACK_STORY)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--status', action='store_true')
    ap.add_argument('--write-fallback', default='')
    a = ap.parse_args()
    if a.write_fallback:
        print(write_fallback(a.write_fallback))
        return 0
    print(json.dumps(status(), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
