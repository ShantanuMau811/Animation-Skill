#!/usr/bin/env python3
"""animation.py - single entry point for the Animation-Skill pipeline.

Thin pass-through to the stage scripts in scripts/ (and remotion/render.mjs):
    python3 animation.py <command> [args...]
Run `python3 animation.py --help` for the command table. Exit codes come from
the underlying stage script. Nothing here imports heavy stacks.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
COMMANDS = {
    'analyze': 'scripts/analyze_voice.py',
    'captions': 'scripts/captions.py',
    'manifest': 'scripts/asset_manifest.py',
    'storyboard': 'scripts/storyboard.py',
    'timeline': 'scripts/timeline.py',
    'doctor': 'scripts/doctor.py',
    'render': 'scripts/render.py',
    'qc': 'scripts/qc.py',
    'thumbs': 'scripts/thumbs.py',
    'motion-render': 'scripts/render_motion.py',
    'toolchain': 'scripts/toolchain_doctor.py',
    'media': 'scripts/media_ffmpeg.py',
    'whisper': 'scripts/whisper_tools.py',
    'earshot': 'scripts/earshot_tools.py',
    'openverse': 'scripts/openverse.py',
}
HELP = """Animation-Skill pipeline commands (all arguments pass through):

  analyze PROJECT AUDIO     voice.wav + voice.json (timings from supplied narration)
  captions PROJECT          captions.json/.ass/.srt + sync QA (try --preview, --check)
  manifest PROJECT          scene-by-scene asset manifest (--apply emits recipes)
  storyboard PROJECT        board images from story.js
  timeline PROJECT          shot/cue/SFX drift vs audio (--retime)
  doctor PROJECT            repairs + preflight gate (--preflight)
  render PROJECT            frames -> final.mp4 + auto-QC
  qc PROJECT                inspect exported final.mp4
  thumbs PROJECT            thumbnails from story.js `thumbs` entries
  motion-render PAGE OUT    engine/motion.js demo MP4 (scripts/render_motion.py)
  remotion ...              node remotion/render.mjs (motion-graphics cards)
  toolchain [--live]        availability report for every module
  media <subcommand>        FFmpeg module (doctor|smoke|probe|loudness|contact|assemble)
  whisper AUDIO ...         optional supplied-audio analysis (no auto downloads)
  earshot <status|make>     optional catalogue SFX (opt-in per project)
  openverse search ...      openly-licensed media discovery + registry

Typical flow: analyze -> captions -> manifest -> (write story.js) -> storyboard
              -> timeline -> doctor --preflight -> render -> qc
"""


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ('-h', '--help', 'help'):
        print(HELP)
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd == 'remotion':
        r = subprocess.run(['node', os.path.join(ROOT, 'remotion', 'render.mjs'), *rest], cwd=ROOT)
        return r.returncode
    script = COMMANDS.get(cmd)
    if not script:
        print(f'unknown command {cmd!r}\n\n{HELP}', file=sys.stderr)
        return 2
    r = subprocess.run([sys.executable, os.path.join(ROOT, script), *rest], cwd=os.getcwd())
    return r.returncode


if __name__ == '__main__':
    sys.exit(main())
