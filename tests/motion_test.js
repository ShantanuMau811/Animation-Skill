#!/usr/bin/env node
/* motion_test.js - unit tests for engine/motion.js (Node, no browser needed).
 * Run: node tests/motion_test.js   (exit 0 = all pass)
 * Covers: easings, seeded rng, number formatting, keyframe tracks/tween,
 * scene markers, and a headless render smoke-test of every component
 * against a stub 2D context. The rendered-video proof is
 * projects/motion_demo/motion_demo.mp4 (scripts/render_motion.py). */
'use strict';
const assert = require('assert');
const MG = require('../engine/motion.js');

let passed = 0;
function ok(name, fn) { fn(); passed++; console.log('ok -', name); }

/* ---------- easings ---------- */
ok('all easings pin endpoints 0->0, 1->1', () => {
  const names = Object.keys(MG.easings);
  assert.ok(names.length >= 12, 'expected >=12 easings, got ' + names.length);
  for (const n of names) { // tolerance: float residue e.g. outBack(0)=2e-16
    assert.ok(Math.abs(MG.easings[n](0)) < 1e-9, n + '(0)=' + MG.easings[n](0));
    assert.ok(Math.abs(MG.easings[n](1) - 1) < 1e-9, n + '(1)=' + MG.easings[n](1));
  }
});
ok('outBack overshoots, outElastic settles, ease() clamps + falls back', () => {
  assert.ok(MG.easings.outBack(0.7) > 1);
  assert.ok(MG.easings.outElastic(0.5) > 1);
  assert.strictEqual(MG.ease('linear', 2), 1);
  assert.strictEqual(MG.ease('linear', -1), 0);
  assert.strictEqual(MG.ease('noSuchEase', 0.3), 0.3);
  assert.strictEqual(MG.ease('outCubic', 0.5), 0.875);
});

/* ---------- seeded rng ---------- */
ok('rng is deterministic per seed and stays in [0,1)', () => {
  const a = MG.rng(42), b = MG.rng(42);
  for (let i = 0; i < 50; i++) { const v = a(); assert.strictEqual(v, b()); assert.ok(v >= 0 && v < 1); }
  assert.notStrictEqual(MG.rng(1)(), MG.rng(2)());
  assert.strictEqual(MG.bucketRng(7, 3)(), MG.bucketRng(7, 3)());
  assert.notStrictEqual(MG.bucketRng(7, 3)(), MG.bucketRng(7, 4)());
});

/* ---------- formatting ---------- */
ok('fmt/fmtInt format counters', () => {
  assert.strictEqual(MG.fmtInt(48250), '48,250');
  assert.strictEqual(MG.fmt(48250, { prefix: '$' }), '$48,250');
  assert.strictEqual(MG.fmt(0.87, { suffix: '%', decimals: 0 }), '1%');
  assert.strictEqual(MG.fmt(3.14159, { decimals: 2 }), '3.14');
});

/* ---------- keyframe tracks + tween ---------- */
ok('makeTrack clamps and eases segments', () => {
  const tr = MG.makeTrack([[0, 0, 'linear'], [1, 100, 'linear'], [2, 100]]);
  assert.strictEqual(tr(-5), 0);
  assert.strictEqual(tr(99), 100);
  assert.strictEqual(tr(0.5), 50);
  assert.strictEqual(tr(1.5), 100);
  const tr2 = MG.makeTrack([[0, 0, 'outCubic'], [1, 100]]);
  assert.ok(tr2(0.5) > 50, 'outCubic midpoint should be ahead of linear');
});
ok('tween interpolates with easing', () => {
  assert.strictEqual(MG.tween(0.5, 0, 1, 0, 100, 'linear'), 50);
  assert.strictEqual(MG.tween(0, 0, 1, 10, 20, 'linear'), 10);
  assert.strictEqual(MG.tween(2, 0, 1, 10, 20, 'linear'), 20);
});

/* ---------- component registry ---------- */
ok('component registry exposes the full toolkit', () => {
  for (const name of ['bg', 'kinetic', 'counter', 'chart', 'hud', 'particles',
                      'glitchScreen', 'screen', 'infographic', 'ringGauge',
                      'callout', 'transition']) {
    assert.strictEqual(typeof MG.components[name], 'function', 'missing component ' + name);
  }
  assert.strictEqual(typeof MG.playbar, 'function');
  assert.strictEqual(typeof MG.storyProp, 'function');
  assert.strictEqual(typeof MG.createScene, 'function');
});

/* ---------- scene markers ---------- */
ok('createScene marker queries', () => {
  const sc = MG.createScene({ duration: 10, markers: [{ t: 2.6, label: 'COUNTER' }, { t: 5.2, label: 'CHART' }] });
  sc.add({ comp: 'bg', at: 0, dur: 10 });
  sc.add({ comp: 'counter', at: 2.6, dur: 2.6 });
  assert.strictEqual(sc.markersBetween(2, 5).length, 1);
  assert.strictEqual(sc.markersBetween(2, 5)[0].label, 'COUNTER');
  assert.strictEqual(sc.markersAt(5.2).length, 1);
  assert.strictEqual(sc.markersAt(9).length, 0);
});

/* ---------- headless render smoke test (stub ctx) ---------- */
function stubCtx() {
  const grad = { addColorStop() {} };
  const base = {
    canvas: { width: 1280, height: 720 },
    measureText: s => ({ width: String(s).length * 10 }),
    createLinearGradient: () => grad,
    createRadialGradient: () => grad,
    createPattern: () => grad,
    getImageData: (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }),
  };
  return new Proxy(base, {
    get(t, k) { if (k in t) return t[k]; return () => {}; },
    set() { return true; },
  });
}
ok('every component paints headlessly across a 10s timeline', () => {
  const c = stubCtx();
  const sc = MG.createScene({ duration: 10, markers: [{ t: 1, label: 'X' }] });
  sc.add({ comp: 'bg', at: 0, dur: 10, seed: 7 });
  sc.add({ comp: 'kinetic', at: 0.15, dur: 2.3, lines: [{ text: 'HELLO WORLD' }] });
  sc.add({ comp: 'counter', at: 2.6, dur: 2.6, from: 0, to: 48250, tdur: 2.1, prefix: '$' });
  sc.add({ comp: 'chart', at: 5.2, dur: 2.3, data: [0.2, 0.5, 0.9, 1.0], title: 'GROWTH' });
  sc.add({ comp: 'hud', at: 5.5, dur: 2 });
  sc.add({ comp: 'particles', at: 0, dur: 10, mode: 'drift', count: 20, seed: 3 });
  sc.add({ comp: 'particles', mode: 'burst', at: 4.5, dur: 1.5, burstAt: 0, count: 20, seed: 5 });
  sc.add({ comp: 'glitchScreen', at: 7.6, dur: 1.7, seed: 9 });
  sc.add({ comp: 'ringGauge', at: 7.9, dur: 1.3, value: 0.87, label: 'ANOMALY' });
  sc.add({ comp: 'callout', at: 8.3, dur: 1, text: '87% ANOMALY' });
  sc.add({ comp: 'infographic', at: 0, dur: 3, items: [{ label: 'A' }, { label: 'B' }] });
  sc.add({ comp: 'transition', type: 'wipe', at: 2.45, dur: 0.4 });
  sc.add({ comp: 'transition', type: 'bars', at: 7.45, dur: 0.45 });
  sc.add({ comp: 'transition', type: 'flash', at: 9.2, dur: 0.5 });
  for (let t = 0; t <= 10; t += 0.25) sc.render(c, t, 1280, 720);
  // playbar + storyProp adapter smoke tests
  MG.playbar(c, 5, 1280, 720, { duration: 10, labels: true }, [{ t: 2.6, label: 'COUNTER' }]);
  const prop = MG.storyProp(() => c, 'particles', { mode: 'rise', count: 5, seed: 4 }, 0);
  assert.strictEqual(typeof prop, 'function');
  prop({}, 1.5);
});

console.log(`\nAll ${passed} motion engine tests passed.`);
