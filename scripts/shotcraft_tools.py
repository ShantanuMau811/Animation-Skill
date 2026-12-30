#!/usr/bin/env python3
"""shotcraft_tools.py - Video Shotcraft recipe library for this studio.

Upstream: Video Shotcraft, https://github.com/Vincentwei1021/video-shotcraft
(Apache-2.0; 124 shot recipe cards / 150 tuned shots for Remotion). This
module adopts the *recipe method* (when to use a shot, timing, easing,
pitfalls, sound anchored to the landing beat) and maps each recipe to this
studio's own components (`engine/motion.js`, studio cams, Remotion). No
upstream code, demos or media are vendored - recipes are original summaries
in our own words, see references/shotcraft.md for the mapping notes.

Usage:
  python3 scripts/shotcraft_tools.py --list
  python3 scripts/shotcraft_tools.py --route "contextual word roll ..." 
  python3 scripts/shotcraft_tools.py --page out.html   (9:16 MG test page)
"""
import argparse, json

RECIPES = [
 dict(id='spotlight-hero-card', category='opening', name='Spotlight hero card',
      when='opening on one hero object/word; build anticipation',
      duration=2.2, easing='outQuint rise + lock pulse', maps_to='MG hud + counter (card B in test page)',
      sound='ping/bell exactly on lock'),
 dict(id='vertical-word-roll', category='typography', name='Vertical word roll blur cycle',
      when='cycling 3-5 keywords/phrases; neighbouring rows blur and grey out',
      duration=2.4, easing='0.7*outQuint + 0.3*outBack per step', maps_to='MG kinetic (word-staggered)',
      sound='tick on each settle'),
 dict(id='chart-live-moves', category='data', name='Chart draws on live',
      when='numbers/progress/finance data must feel earned, not pasted',
      duration=2.3, easing='draw-on, axis may rescale mid-shot', maps_to='MG chart / manim_tools fallback chart',
      sound='typing while drawing, bell on end label'),
 dict(id='counter-burst', category='data', name='Counter with milestone burst',
      when='money/count milestones; burst only at the milestone',
      duration=2.6, easing='outCubic count-up', maps_to='MG counter + particles burst',
      sound='bell at milestone'),
 dict(id='wipe-transition', category='transition', name='Wipe transition',
      when='chapter change in kinetic/card sequences',
      duration=0.4, easing='easeInOut bar sweep', maps_to='MG transition wipe',
      sound='whoosh on bar pass (library sfx)'),
 dict(id='bars-transition', category='transition', name='Bars transition',
      when='harder cut after a data/HUD beat',
      duration=0.45, easing='staggered bars', maps_to='MG transition bars',
      sound='slam/door on cut'),
 dict(id='flash-transition', category='transition', name='Flash transition',
      when='reveal of the end card / big statement',
      duration=0.5, easing='white flash decay', maps_to='MG transition flash',
      sound='impact on reveal'),
 dict(id='glitch-lock', category='emphasis', name='Glitch screen + callout lock',
      when='anomaly/system-error emphasis; callout locks the number',
      duration=1.7, easing='RGB-split flicker then lock', maps_to='MG glitchScreen + callout + ringGauge',
      sound='alarm on lock'),
 dict(id='push-in', category='camera', name='Slow push-in',
      when='studio shots: creep toward the subject for tension',
      duration=3.0, easing='linear/slow-out push', maps_to='studio cam push (engine/play.js)',
      sound='none (keep voice clean)'),
 dict(id='ots-screen', category='camera', name='Over-the-shoulder screen',
      when='narration about phones/games/apps; look past character at screen',
      duration=3.0, easing='static with micro push', maps_to='studio cam size=ots',
      sound='typing taps'),
 dict(id='deck-deal', category='ui-entrance', name='Cards deal in',
      when='introducing options/offers as a fan of cards',
      duration=1.8, easing='stagger + overshoot settle', maps_to='MG infographic nodes / studio props fan',
      sound='tick per card'),
 dict(id='end-card-lock', category='outro', name='End card lock',
      when='final statement; words land one by one and hold',
      duration=1.2, easing='staggered land, exact settle', maps_to='MG kinetic end card',
      sound='bell on last word'),
]

KEYWORDS = {
 'spotlight-hero-card': ['hero', 'open', 'intro', 'reveal one'],
 'vertical-word-roll': ['cycle', 'keywords', 'phrases', 'roll', 'words rush'],
 'chart-live-moves': ['chart', 'growth', 'graph', 'data', 'progress'],
 'counter-burst': ['money', 'counter', 'milestone', 'count', 'bonus'],
 'wipe-transition': ['chapter', 'next section'],
 'glitch-lock': ['glitch', 'anomaly', 'error', 'system'],
 'push-in': ['tension', 'creep', 'slowly'],
 'ots-screen': ['phone', 'screen', 'app', 'game'],
 'deck-deal': ['options', 'offers', 'cards', 'choices'],
 'end-card-lock': ['final', 'ending', 'outro', 'statement'],
}


def status():
    return {'recipes': len(RECIPES), 'upstream': 'Vincentwei1021/video-shotcraft (Apache-2.0)',
            'vendored': False, 'available': True}


def route_keywords(text):
    t = (text or '').lower()
    hits = []
    for rid, kws in KEYWORDS.items():
        if any(k in t for k in kws):
            hits.append(rid)
    return hits


PAGE_TEMPLATE = '''<!doctype html>
<html><head><meta charset="utf-8"><title>Shotcraft recipes - MG test (9:16)</title>
<style>
  @font-face{font-family:'Lilita One';src:url(/vendor/LilitaOne.woff2) format('woff2')}
  html,body{margin:0;background:#05060e;height:100%;overflow:hidden}
  canvas{display:block;margin:0 auto}
</style></head>
<body>
<canvas id="cv" width="1080" height="1920"></canvas>
<script src="/engine/motion.js"></script>
<script>
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const MG = window.MG;
const DUR = 12;
const markers = [
  { t: 1.9,  label: 'LOCK',    sfx: 'alarm-bell', gain: .5, dur: .8 },
  { t: 3.1,  label: 'ROLL',    sfx: 'typing',     gain: .4, dur: 1.2 },
  { t: 5.3,  label: 'COUNT$',  sfx: 'alarm-bell', gain: .5, dur: .8 },
  { t: 7.4,  label: 'CHART',   sfx: 'typing',     gain: .4, dur: 1.4 },
  { t: 9.6,  label: 'GLITCH',  sfx: 'alarm-beep', gain: .5, dur: .8 },
  { t: 11.4, label: 'END',     sfx: 'alarm-bell', gain: .5, dur: .8 },
];
const scene = MG.createScene({ duration: DUR, markers });
scene.add({ comp: 'bg', at: 0, dur: DUR, cols: ['#2c125c', '#0d0f18'], blobCols: ['43,90,200', '124,58,237', '57,217,138'], rays: true, seed: 5 });
// A spotlight-hero-card: HUD rings lock, counter hero rises
scene.add({ comp: 'hud', at: 0, dur: 2.4, rings: true, bars: false,
  readouts: [{ label: 'HERO', fn: R => 'LOCK ' + Math.round(R() * 4 + 96) + '%' }] });
scene.add({ comp: 'counter', at: 0.5, dur: 1.9, x: .5, y: .40, from: 0, to: 500, tdur: 1.4,
  prefix: '$', suffix: '', size: .15, label: 'MAX REWARD', ease: 'outBack' });
scene.add({ comp: 'transition', type: 'wipe', at: 2.4, dur: .4, barColor: '#39d98a' });
// B vertical-word-roll (kinetic stagger) + accent settle
scene.add({ comp: 'kinetic', at: 2.7, dur: 2.3, x: .5, y: .44, size: .105, wordDur: .45,
  lines: [ { text: 'SAME REELS' }, { text: 'SAME STORIES', hi: ['STORIES'] }, { text: 'SAME BHEEKH', hi: ['BHEEKH'] } ] });
scene.add({ comp: 'transition', type: 'bars', at: 5.0, dur: .45 });
// C counter-burst then chart-live-moves
scene.add({ comp: 'counter', at: 5.3, dur: 2.0, x: .5, y: .34, from: 0, to: 100, tdur: 1.5,
  prefix: '$', size: .13, label: 'STARTS AT', ease: 'outCubic' });
scene.add({ comp: 'particles', mode: 'burst', at: 6.9, dur: 1.2, burstAt: 0, count: 80, x: .5, y: .34, size: .007, seed: 23, life: 1.1 });
scene.add({ comp: 'chart', at: 7.4, dur: 2.1, x: .12, y: .52, w: .76, h: .34,
  data: [0.12, 0.2, 0.34, 0.3, 0.5, 0.46, 0.68, 0.9, 1.0],
  title: 'REWARDS', yLabels: ['100%', '50%', '0%'], endLabel: '$500', color: '#ffd94a' });
scene.add({ comp: 'transition', type: 'flash', at: 9.5, dur: .5 });
// D glitch-lock
scene.add({ comp: 'glitchScreen', at: 9.6, dur: 1.6, x: .14, y: .22, w: .72, h: .4, content: MG.screenContent, seed: 9 });
scene.add({ comp: 'callout', at: 10.2, dur: 1.0, x: .72, y: .62, tx: .72, ty: .68, text: 'NEXT REEL HI AAYEGA', color: '#e34a3c', size: .034 });
// E end-card-lock
scene.add({ comp: 'kinetic', at: 11.2, dur: .8, x: .5, y: .82, size: .09, wordDur: .3,
  lines: [ { text: 'KUCH ALAG', at: 0 }, { text: 'KARNE KA TIME HAI', at: .3, hi: ['ALAG'] } ] });
scene.add({ comp: (c, lt, W, H) => MG.playbar(c, lt, W, H, { duration: DUR, labels: true, y: .955 }, markers), at: 0, dur: DUR });
window.__duration = DUR;
window.__markers = markers;
window.__frame = function (t) {
  t = Math.max(0, Math.min(DUR, t));
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  scene.render(ctx, t, 1080, 1920);
  return true;
};
window.__frame(0);
</script>
</body></html>
'''


def write_page(path):
    open(path, 'w').write(PAGE_TEMPLATE)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--route', default='')
    ap.add_argument('--page', default='')
    a = ap.parse_args()
    if a.page:
        print(write_page(a.page))
        return 0
    if a.route:
        print(json.dumps(route_keywords(a.route), indent=1))
        return 0
    for r in RECIPES:
        print(f"{r['id']:22} [{r['category']}] {r['name']} -> {r['maps_to']}")
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
