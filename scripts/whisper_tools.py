#!/usr/bin/env python3
"""whisper_tools.py - Whisper adapter for analysing SUPPLIED narration.

Narration is always supplied by the user (e.g. an ElevenLabs recording); this
module never generates replacement speech. Whisper is used only when useful
for analysing that supplied audio. The project's tested caption pipeline
(scripts/captions.py + scripts/audiocore.py, incl. repair_spans safeguards)
remains authoritative downstream - this tool writes an OPTIONAL
voice_whisper.json in analyze_voice.py's exact format ({length, sentences:
[[start,end,text]], words: [[start,end,word]]}) for comparison or when no
script transcript exists.

Backends (lazy, nothing heavy is imported unless selected):
  faster-whisper  CTranslate2 CPU backend (pip: faster-whisper). Default choice
                  for CPU-only machines; matches analyze_voice.py's existing use.
  openai-whisper  Official OpenAI package - supported if already installed, but
                  NOT recommended here: it pulls torch (+triton on Linux x86_64),
                  many GB, against the low-resource constraint. See docs/reports/TOOLCHAIN_REPORT.md.
  stub            JSON fixture of segments (tests/offline development).

Models are NEVER downloaded unless --allow-download is given. Default model
'tiny' (CPU int8); analyze_voice.py keeps its own 'small' default, gated by
ANIMATION_WHISPER_MODEL (set to 'off' to skip, 'tiny'/'base' for low-spec runs).

Exit codes: 0 ok, 3 backend/model unavailable (reason printed), 2 bad usage.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class Unavailable(Exception):
    pass


def _norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def segments_to_voice(length, segments, script_text=None):
    """segments: [{start,end,text,words:[[s,e,w]...]}] -> voice.json-shaped dict.
    If script_text is given, segment text is replaced by the script's sentences
    matched to ASR word times (same difflib approach as analyze_voice.py)."""
    words = []
    for seg in segments:
        for w in seg.get('words', []):
            words.append([float(w[0]), float(w[1]), str(w[2]).strip()])
    words = [w for w in words if w[2]]
    sentences = [[float(s['start']), float(s['end']), s.get('text', '').strip()] for s in segments]
    if script_text:
        import difflib
        sents = [s.strip() for s in re.split(r'(?<=[.!?…])["”’)]*\s+|\n+', script_text) if s.strip()]
        A = [_norm(t) for s in sents for t in s.split()]
        B = [_norm(q[2]) for q in words]
        m = {}
        for a, b, c in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
            for d in range(c):
                m[a + d] = b + d
        out, i = [], 0
        for s in sents:
            c = len(s.split())
            h = [m[j] for j in range(i, i + c) if j in m]
            i += c
            out.append([words[h[0]][0], words[h[-1]][1], s] if h else [None, None, s])
        for j, o in enumerate(out):
            if o[0] is None:
                o[0] = out[j - 1][1] if j else 0.0
                o[1] = next((q[0] for q in out[j + 1:] if q[0] is not None), length)
        sentences = out
    # monotonic clamp (same safeguard spirit as audiocore.repair_spans)
    words.sort(key=lambda w: w[0])
    return {'length': round(float(length), 3), 'method': 'whisper_tools (optional analysis; audiocore remains authoritative)',
            'sentences': [[round(a, 2), round(b, 2), t] for a, b, t in sentences],
            'words': [[round(a, 2), round(b, 2), w] for a, b, w in words]}


def backend_status():
    import importlib.util
    return {'faster-whisper': bool(importlib.util.find_spec('faster_whisper')),
            'openai-whisper': bool(importlib.util.find_spec('whisper'))}


def transcribe(audio, backend='auto', model='tiny', allow_download=False, fixture=None):
    if backend == 'stub':
        if not fixture:
            raise Unavailable('stub backend needs --fixture FILE')
        data = json.load(open(fixture))
        return data['length'], data['segments']
    have = backend_status()
    if backend == 'auto':
        backend = 'faster-whisper' if have['faster-whisper'] else ('openai-whisper' if have['openai-whisper'] else None)
        if not backend:
            raise Unavailable('no Whisper backend installed (pip install faster-whisper; see requirements-toolchain.txt)')
    if backend == 'faster-whisper':
        if not have['faster-whisper']:
            raise Unavailable('faster-whisper not installed (pip install faster-whisper)')
        from faster_whisper import WhisperModel
        try:
            m = WhisperModel(model, compute_type='int8', local_files_only=not allow_download)
        except Exception as e:
            raise Unavailable(f'model {model!r} not available locally ({type(e).__name__}); '
                              're-run with --allow-download on a machine with internet to fetch it once')
        segs, info = m.transcribe(audio, word_timestamps=True)
        segments = [{'start': s.start, 'end': s.end, 'text': s.text,
                     'words': [[w.start, w.end, w.word] for w in (s.words or [])]} for s in segs]
        return info.duration, segments
    if backend == 'openai-whisper':
        if not have['openai-whisper']:
            raise Unavailable('openai-whisper not installed (deliberately not recommended: pulls torch/triton; see docs/reports/TOOLCHAIN_REPORT.md)')
        cache = os.path.expanduser(f'~/.cache/whisper/{model}.pt')
        if not allow_download and not os.path.exists(cache):
            raise Unavailable(f'openai-whisper model {model!r} not cached at {cache}; re-run with --allow-download')
        import whisper
        res = whisper.load_model(model).transcribe(audio, word_timestamps=True)
        segments = [{'start': s['start'], 'end': s['end'], 'text': s['text'],
                     'words': [[w['start'], w['end'], w['word']] for w in s.get('words', [])]} for s in res['segments']]
        return res['segments'][-1]['end'] if segments else 0.0, segments
    raise Unavailable(f'unknown backend {backend!r}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio')
    ap.add_argument('--backend', default='auto', choices=['auto', 'faster-whisper', 'openai-whisper', 'stub'])
    ap.add_argument('--model', default='tiny')
    ap.add_argument('--allow-download', action='store_true')
    ap.add_argument('--fixture')
    ap.add_argument('--script')
    ap.add_argument('--out', default='voice_whisper.json')
    ap.add_argument('--status', action='store_true', help='print backend availability and exit')
    a = ap.parse_args()
    if a.status:
        print(json.dumps(backend_status(), indent=1)); return
    try:
        length, segments = transcribe(a.audio, a.backend, a.model, a.allow_download, a.fixture)
    except Unavailable as e:
        print(f'WHISPER UNAVAILABLE: {e}', file=sys.stderr)
        sys.exit(3)
    script = open(a.script).read() if a.script else None
    voice = segments_to_voice(length, segments, script)
    json.dump(voice, open(a.out, 'w'), ensure_ascii=False, indent=1)
    print(f'wrote {a.out}: {len(voice["sentences"])} sentences, {len(voice["words"])} words from {a.audio}')


if __name__ == '__main__':
    main()
