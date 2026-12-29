/* motion.js - Motion Graphics Engine for the story-animation studio.
 *
 * A deterministic, frame-steppable 2D motion-graphics system: easing curves,
 * keyframe tracks, a layered scene composer with SFX markers, and reusable
 * components (kinetic typography, counters, charts, HUD, particles, glitch,
 * infographics, gauges, callouts, transitions, animated backgrounds).
 *
 * Coordinates: EVERYTHING is normalised. Component painters receive
 * (ctx, t, W, H, p) where t is LOCAL seconds since the layer/scene start and
 * positions/sizes in p are fractions of W/H (use U = min(W,H) for units).
 * All randomness is seeded (mulberry32) so frame-by-frame stepping in the
 * browser, Node tests and the renderer produce identical frames.
 *
 * UMD: window.MG in the browser, module.exports in Node (unit tests).
 */
(function (root, factory) {
  if (typeof module !== 'undefined' && module.exports) module.exports = factory();
  else root.MG = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* ---------------- easing ---------------- */
  const clamp01 = v => v < 0 ? 0 : v > 1 ? 1 : v;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const lerp = (a, b, t) => a + (b - a) * t;
  const E = {
    linear: t => t,
    inQuad: t => t * t,
    outQuad: t => 1 - (1 - t) * (1 - t),
    inOutQuad: t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2,
    inCubic: t => t * t * t,
    outCubic: t => 1 - Math.pow(1 - t, 3),
    inOutCubic: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
    inOutQuart: t => t < .5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2,
    outBack: t => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    inOutBack: t => { const c = 1.70158 * 1.525; return t < .5 ? (Math.pow(2 * t, 2) * ((c + 1) * 2 * t - c)) / 2 : (Math.pow(2 * t - 2, 2) * ((c + 1) * (2 * t - 2) + c) + 2) / 2; },
    outElastic: t => t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * (2 * Math.PI / 3)) + 1,
    outBounce: t => { const n1 = 7.5625, d1 = 2.75; if (t < 1/d1) return n1*t*t; if (t < 2/d1) return n1*(t-=1.5/d1)*t+.75; if (t < 2.5/d1) return n1*(t-=2.25/d1)*t+.9375; return n1*(t-=2.625/d1)*t+.984375; }
  };
  const ease = (name, t) => (E[name] || E.linear)(clamp01(t));

  /* ---------------- seeded rng ---------------- */
  function rng(seed) { // mulberry32
    let a = (seed >>> 0) || 1;
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let x = Math.imul(a ^ a >>> 15, 1 | a);
      x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x;
      return ((x ^ x >>> 14) >>> 0) / 4294967296;
    };
  }
  const bucketRng = (seed, bucket) => rng(seed * 1000003 + bucket * 7919 + 11);

  /* ---------------- number formatting ---------------- */
  const fmtInt = v => Math.round(v).toLocaleString('en-US');
  function fmt(v, p) {
    p = p || {};
    const s = p.decimals ? Number(v).toFixed(p.decimals) : fmtInt(v);
    return (p.prefix || '') + s + (p.suffix || '');
  }

  /* ---------------- keyframe tracks ----------------
   * keys: [[time, value, easeNameToNext?], ...] sorted by time.
   * sample(t) clamps outside, interpolates with the segment easing. */
  function makeTrack(keys) {
    const ks = keys.slice().sort((a, b) => a[0] - b[0]);
    return function (t) {
      if (t <= ks[0][0]) return ks[0][1];
      if (t >= ks[ks.length - 1][0]) return ks[ks.length - 1][1];
      for (let i = 0; i < ks.length - 1; i++) {
        const [t0, v0, en] = ks[i], [t1, v1] = ks[i + 1];
        if (t >= t0 && t <= t1) {
          const u = t1 === t0 ? 1 : (t - t0) / (t1 - t0);
          return lerp(v0, v1, ease(en, u));
        }
      }
      return ks[ks.length - 1][1];
    };
  }
  const tween = (t, at, dur, from, to, en) => lerp(from, to, ease(en || 'outCubic', (t - at) / dur));

  /* ---------------- canvas helpers ---------------- */
  const U = (W, H) => Math.min(W, H);
  function rr(c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.arcTo(x + w, y, x + w, y + r, r);
    c.lineTo(x + w, y + h - r); c.arcTo(x + w, y + h, x + w - r, y + h, r);
    c.lineTo(x + r, y + h); c.arcTo(x, y + h, x, y + h - r, r);
    c.lineTo(x, y + r); c.arcTo(x, y, x + r, y, r); c.closePath();
  }
  function text(c, str, x, y, size, color, p) {
    p = p || {};
    c.font = (p.weight || '') + ' ' + size + 'px ' + (p.font || '"Lilita One","Arial Black",sans-serif');
    c.textAlign = p.align || 'center'; c.textBaseline = p.baseline || 'middle';
    if (p.ls !== undefined) c.letterSpacing = p.ls + 'px';
    if (p.shadow) { c.shadowColor = p.shadow; c.shadowBlur = size * .35; c.shadowOffsetY = size * .06; }
    c.fillStyle = color; c.fillText(str, x, y);
    c.shadowBlur = 0; c.shadowOffsetY = 0;
    if (p.ls !== undefined) c.letterSpacing = '0px';
    return c.measureText(str).width;
  }
  const FONT = '"Lilita One","Arial Black",sans-serif';

  /* ================= components =================
   * Each painter: fn(ctx, t, W, H, p). t = local seconds.
   * Common params: x,y = anchor fractions (centre), at/dur handled by scene. */

  function bg(c, t, W, H, p) {
    p = p || {};
    const cols = p.cols || ['#171b3d', '#0b0d28'];
    const g = c.createLinearGradient(0, 0, W * .7, H);
    g.addColorStop(0, cols[0]); g.addColorStop(1, cols[1]);
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    const R = rng(p.seed || 7);
    // drifting colour blobs
    const n = p.blobs || 5;
    for (let i = 0; i < n; i++) {
      const bx = R(), by = R(), r = (.18 + R() * .3) * U(W, H), sp = .3 + R() * .7, ph = R() * 6.28;
      const x = (bx + Math.sin(t * .12 * sp + ph) * .05) * W;
      const y = (by + Math.cos(t * .09 * sp + ph) * .05) * H;
      const rg = c.createRadialGradient(x, y, 0, x, y, r);
      const col = (p.blobCols || ['43,90,200', '124,58,237'])[i % (p.blobCols || []).length || 0] || '43,90,200';
      rg.addColorStop(0, 'rgba(' + col + ',.55)'); rg.addColorStop(1, 'rgba(' + col + ',0)');
      c.fillStyle = rg; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
    }
    // moving grid
    if (p.grid !== false) {
      c.strokeStyle = 'rgba(140,180,255,.10)'; c.lineWidth = 1;
      const step = U(W, H) * .07, off = (t * 14) % step;
      c.beginPath();
      for (let x = off; x < W; x += step) { c.moveTo(x, 0); c.lineTo(x, H); }
      for (let y = off; y < H; y += step) { c.moveTo(0, y); c.lineTo(W, y); }
      c.stroke();
    }
    // rotating light rays from top-centre
    if (p.rays) {
      c.save(); c.translate(W / 2, -H * .05); c.rotate(Math.sin(t * .15) * .22);
      c.fillStyle = 'rgba(255,230,160,.035)';
      for (let i = -2; i <= 2; i++) {
        c.save(); c.rotate(i * .3);
        c.beginPath(); c.moveTo(0, 0); c.lineTo(-W * .05, H * 1.2); c.lineTo(W * .05, H * 1.2); c.closePath(); c.fill(); c.restore();
      }
      c.restore();
    }
    // grain (deterministic per 1/12s bucket)
    if (p.grain !== false) {
      const Rg = bucketRng(p.seed || 7, Math.floor(t * 12));
      c.fillStyle = 'rgba(255,255,255,.05)';
      for (let i = 0; i < 90; i++) c.fillRect(Rg() * W, Rg() * H, 1.6, 1.6);
    }
    // vignette
    const vg = c.createRadialGradient(W/2, H/2, U(W,H)*.45, W/2, H/2, U(W,H)*1.05);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.5)');
    c.fillStyle = vg; c.fillRect(0, 0, W, H);
  }

  function kinetic(c, t, W, H, p) {
    const u = U(W, H);
    const cx = (p.x !== undefined ? p.x : .5) * W, cy = (p.y !== undefined ? p.y : .5) * H;
    const lines = p.lines || [];
    const lineH = (p.lineGap || .19) * H;
    const y0 = cy - (lines.length - 1) * lineH / 2;
    lines.forEach((ln, li) => {
      const size = (ln.size || p.size || .085) * H;
      const words = ln.text.split(/\s+/).filter(Boolean);
      const stagger = ln.stagger !== undefined ? ln.stagger : (p.stagger !== undefined ? p.stagger : .34);
      const startAt = (ln.at !== undefined ? ln.at : 0) + li * (p.lineDelay !== undefined ? p.lineDelay : .5);
      // measure total width for centring
      c.font = size + 'px ' + FONT;
      const widths = words.map(w => c.measureText(w + ' ').width);
      const total = widths.reduce((a, b) => a + b, 0);
      let x = cx - total / 2;
      words.forEach((w, wi) => {
        const st = startAt + wi * stagger;
        const pr = ease(p.ease || 'outBack', (t - st) / (p.wordDur || .42));
        const alpha = clamp01((t - st) / .12);
        if (alpha > 0) {
          const dy = (1 - pr) * .05 * H;
          const isHi = p.hi && (ln.hi ? ln.hi.includes(w) : p.hi.includes(w));
          c.save(); c.globalAlpha = alpha;
          c.font = 'bold ' + size * (.72 + .28 * pr) + 'px ' + FONT;
          c.textAlign = 'left'; c.textBaseline = 'middle';
          c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = size * .18; c.shadowOffsetY = size * .05;
          c.fillStyle = isHi ? (p.hiColor || '#ffd94a') : (ln.color || p.color || '#ffffff');
          c.fillText(w, x, y0 + li * lineH + dy);
          c.shadowBlur = 0;
          if (isHi) { // underline sweep
            const up = ease('outCubic', (t - st - .18) / .3);
            if (up > 0) { c.fillStyle = (p.hiColor || '#ffd94a'); c.fillRect(x, y0 + li * lineH + size * .62, widths[wi] * .92 * up, Math.max(3, size * .09)); }
          }
          c.restore();
        }
        x += widths[wi];
      });
    });
  }

  function counter(c, t, W, H, p) {
    const u = U(W, H);
    const cx = (p.x !== undefined ? p.x : .5) * W, cy = (p.y !== undefined ? p.y : .5) * H;
    const dur = p.tdur || p.dur || 2;
    const prRaw = clamp01(t / dur), pr = ease(p.ease || 'outCubic', prRaw);
    const val = (p.from || 0) + ((p.to || 0) - (p.from || 0)) * pr;
    if (p.label) text(c, p.label, cx, cy - (p.size || .13) * H * .78, (p.labelSize || .032) * H, p.labelColor || '#7cffb2', { ls: 3 });
    const pulse = 1 + .06 * Math.sin(clamp01(t / dur) * Math.PI);
    const size = (p.size || .13) * H * pulse;
    text(c, fmt(val, p), cx, cy, size, p.color || '#ffd94a', { shadow: 'rgba(0,0,0,.5)' });
    if (p.sub) text(c, p.sub, cx, cy + size * .72, (p.subSize || .03) * H, p.subColor || '#9fd8ff', { ls: 2 });
    // milestone rings at 25/50/75/100%
    [0.25, 0.5, 0.75, 1].forEach(m => {
      const dt = prRaw - m;
      if (dt > 0 && dt < .18) {
        c.globalAlpha = 1 - dt / .18;
        c.strokeStyle = p.color || '#ffd94a'; c.lineWidth = Math.max(2, u * .006);
        c.beginPath(); c.arc(cx, cy, size * (.9 + dt * 6), 0, 7); c.stroke();
        c.globalAlpha = 1;
      }
    });
  }

  function chart(c, t, W, H, p) {
    const u = U(W, H);
    const x0 = (p.x !== undefined ? p.x : .12) * W, y0 = (p.y !== undefined ? p.y : .18) * H;
    const w = (p.w || .76) * W, h = (p.h || .55) * H;
    const data = p.data || [0.2, 0.35, 0.3, 0.5, 0.45, 0.65, 0.8, 0.95];
    const pr = ease(p.ease || 'inOutCubic', clamp01(t / (p.dur || 2)));
    const n = data.length;
    const px = i => x0 + w * i / (n - 1), py = v => y0 + h - v * h;
    // grid + y labels
    c.strokeStyle = 'rgba(160,190,255,.16)'; c.lineWidth = 1;
    c.fillStyle = 'rgba(190,215,255,.75)';
    for (let gI = 0; gI <= 4; gI++) {
      const y = y0 + h * gI / 4;
      c.beginPath(); c.moveTo(x0, y); c.lineTo(x0 + w, y); c.stroke();
      if (p.yLabels) text(c, p.yLabels[gI] || '', x0 - u * .015, y, (p.labSize || .022) * H, 'rgba(190,215,255,.8)', { align: 'right' });
    }
    c.strokeStyle = 'rgba(190,215,255,.5)';
    c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0, y0 + h); c.lineTo(x0 + w, y0 + h); c.stroke();
    const col = p.color || '#39d98a';
    const upto = Math.max(2, Math.ceil(pr * (n - 1)) + 1);
    if (p.type === 'bars') {
      const bw = w / n * .62;
      for (let i = 0; i < Math.min(upto, n); i++) {
        const seg = ease('outCubic', clamp01(pr * (n - 1) - i + .4));
        const bh = data[i] * h * seg;
        const grd = c.createLinearGradient(0, y0 + h - bh, 0, y0 + h);
        grd.addColorStop(0, col); grd.addColorStop(1, 'rgba(57,217,138,.25)');
        c.fillStyle = grd;
        rr(c, px(i) - bw / 2 + (w / n) * .19, y0 + h - bh, bw, bh, u * .01); c.fill();
      }
    } else {
      // area fill
      c.beginPath(); c.moveTo(px(0), py(data[0]));
      for (let i = 1; i < Math.min(upto, n); i++) {
        const xm = (px(i - 1) + px(i)) / 2, ym = (py(data[i - 1]) + py(data[i])) / 2;
        c.quadraticCurveTo(px(i - 1), py(data[i - 1]), xm, ym);
      }
      c.lineTo(px(Math.min(upto, n) - 1), py(data[Math.min(upto, n) - 1]));
      const grd = c.createLinearGradient(0, y0, 0, y0 + h);
      grd.addColorStop(0, 'rgba(57,217,138,.45)'); grd.addColorStop(1, 'rgba(57,217,138,0)');
      c.save(); c.lineTo(px(Math.min(upto, n) - 1), y0 + h); c.lineTo(px(0), y0 + h); c.closePath();
      c.fillStyle = grd; c.fill(); c.restore();
      // line
      c.beginPath(); c.moveTo(px(0), py(data[0]));
      for (let i = 1; i < Math.min(upto, n); i++) {
        const xm = (px(i - 1) + px(i)) / 2, ym = (py(data[i - 1]) + py(data[i])) / 2;
        c.quadraticCurveTo(px(i - 1), py(data[i - 1]), xm, ym);
      }
      c.strokeStyle = col; c.lineWidth = Math.max(3, u * .008); c.lineJoin = 'round'; c.lineCap = 'round';
      c.shadowColor = col; c.shadowBlur = u * .02; c.stroke(); c.shadowBlur = 0;
      // head dot + value callout
      const li = Math.min(upto, n) - 1;
      if (pr > .02 && pr < 1.05) {
        c.fillStyle = '#fff'; c.beginPath(); c.arc(px(li), py(data[li]), u * .012, 0, 7); c.fill();
        c.strokeStyle = col; c.lineWidth = Math.max(2, u * .005);
        c.beginPath(); c.arc(px(li), py(data[li]), u * .012 + Math.sin(t * 6) * u * .004, 0, 7); c.stroke();
      }
    }
    if (p.endLabel && pr > .85) {
      const a = clamp01((pr - .85) / .15);
      c.globalAlpha = a;
      bubble(c, px(n - 1), py(data[n - 1]) - u * .045, p.endLabel, (p.labSize || .022) * H * 1.5, col);
      c.globalAlpha = 1;
    }
    if (p.title) text(c, p.title, x0 + w / 2, y0 - (p.labSize || .022) * H * 1.6, (p.labSize || .022) * H * 1.5, '#dff2ff', { ls: 2 });
  }

  function bubble(c, x, y, str, size, col) {
    c.font = size + 'px ' + FONT;
    const w = c.measureText(str).width + size * 1.1, h = size * 1.55;
    rr(c, x - w / 2, y - h / 2, w, h, h * .3);
    c.fillStyle = 'rgba(10,14,34,.92)'; c.fill();
    c.strokeStyle = col; c.lineWidth = Math.max(2, size * .09); c.stroke();
    c.beginPath(); c.moveTo(x - size * .25, y + h / 2); c.lineTo(x, y + h / 2 + size * .5); c.lineTo(x + size * .25, y + h / 2); c.closePath();
    c.fillStyle = 'rgba(10,14,34,.92)'; c.fill();
    text(c, str, x, y + size * .05, size, col);
  }

  function hud(c, t, W, H, p) {
    const u = U(W, H);
    const inset = (p.inset || .05) * u;
    const L = (p.corner || .09) * u;
    c.strokeStyle = p.color || '#39d98a'; c.lineWidth = Math.max(2, u * .005);
    const corners = [[inset, inset, 1, 1], [W - inset, inset, -1, 1], [inset, H - inset, 1, -1], [W - inset, H - inset, -1, -1]];
    corners.forEach(([x, y, sx, sy]) => {
      c.beginPath();
      c.moveTo(x + sx * L, y); c.lineTo(x, y); c.lineTo(x, y + sy * L);
      c.stroke();
    });
    // rotating dashed rings, centre-right
    if (p.rings !== false) {
      const cx = (p.ringX || .78) * W, cy = (p.ringY || .4) * H, R = (p.ringR || .16) * u;
      c.save();
      [[1, -t * .6, .012], [.72, t * .9, .009], [.45, -t * 1.4, .007]].forEach(([rr2, off, lw]) => {
        c.save(); c.translate(cx, cy); c.rotate(off);
        c.strokeStyle = (p.color || '#39d98a'); c.globalAlpha = .8; c.lineWidth = Math.max(2, u * lw);
        c.setLineDash([R * rr2 * .35, R * rr2 * .22]);
        c.beginPath(); c.arc(0, 0, R * rr2, 0, 7); c.stroke(); c.restore();
      });
      c.restore(); c.setLineDash([]); c.globalAlpha = 1;
      c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = Math.max(2, u * .004);
      c.beginPath(); c.moveTo(cx - R * .18, cy); c.lineTo(cx + R * .18, cy); c.moveTo(cx, cy - R * .18); c.lineTo(cx, cy + R * .18); c.stroke();
    }
    // scanline sweep
    if (p.scan !== false) {
      const sy = ((t * .16) % 1.2 - .1) * H;
      const grd = c.createLinearGradient(0, sy - u * .05, 0, sy + u * .05);
      grd.addColorStop(0, 'rgba(57,217,138,0)'); grd.addColorStop(.5, 'rgba(57,217,138,.16)'); grd.addColorStop(1, 'rgba(57,217,138,0)');
      c.fillStyle = grd; c.fillRect(inset, sy - u * .05, W - inset * 2, u * .1);
    }
    // data readouts (seeded, update per 0.12s bucket)
    if (p.readouts) {
      const R = bucketRng(p.seed || 3, Math.floor(t * 8));
      p.readouts.forEach((ro, i) => {
        const x = (ro.x !== undefined ? ro.x : .08) * W, y = (ro.y !== undefined ? .12 + i * .07 : .12) * H;
        const v = ro.fn ? ro.fn(R) : Math.floor(R() * 999);
        c.globalAlpha = .92;
        text(c, ro.label + '  ' + v, x, y, (ro.size || .024) * H, p.color || '#39d98a', { align: 'left', ls: 1 });
        c.globalAlpha = 1;
      });
    }
    // side level bars
    if (p.bars) {
      const bx = (p.barsX || .93) * W, by = (p.barsY || .3) * H;
      for (let i = 0; i < 5; i++) {
        const bh = U(W, H) * .16 * (0.35 + 0.65 * Math.abs(Math.sin(t * (1.1 + i * .23) + i * 1.7)));
        c.fillStyle = 'rgba(57,217,138,.75)';
        rr(c, bx + i * U(W,H) * .018, by + U(W,H) * .16 - bh, U(W,H) * .012, bh, 3); c.fill();
      }
    }
  }

  function particles(c, t, W, H, p) {
    const u = U(W, H);
    const R = rng(p.seed || 5);
    const n = p.count || 60;
    const cols = p.cols || ['#9fd8ff', '#ffffff', '#ffd94a'];
    const cx = (p.x !== undefined ? p.x : .5) * W, cy = (p.y !== undefined ? p.y : .5) * H;
    const items = [];
    for (let i = 0; i < n; i++) items.push([R(), R(), R(), R(), R()]);
    items.forEach(([a, b, cc, d, e], i) => {
      let x, y, alpha = 1, r = (p.size || .006) * u * (0.5 + cc);
      if (p.mode === 'burst') {
        const lt = t - (p.burstAt || 0);
        if (lt < 0) return;
        const ang = a * Math.PI * 2, sp = (0.08 + b * .3) * u * Math.min(1, lt * 1.4);
        x = cx + Math.cos(ang) * sp * (1 - lt * .12); y = cy + Math.sin(ang) * sp * (1 - lt * .12) + lt * lt * u * .12;
        alpha = clamp01(1 - lt / (p.life || 1.4));
        r *= (1 - lt * .3);
      } else if (p.mode === 'rise') {
        const speed = ((p.speed || .05) * (0.5 + d)) ;
        y = (1 - ((b + t * speed) % 1)) * H;
        x = (a + Math.sin(t * (1 + e) + a * 20) * .008) * W;
        alpha = .35 + .65 * Math.abs(Math.sin(t * (2 + cc * 3) + a * 30));
      } else { // drift
        x = (a + Math.sin(t * (.1 + d * .2) + a * 40) * .02) * W;
        y = (b + Math.cos(t * (.08 + e * .18) + b * 40) * .02) * H;
        alpha = .3 + .7 * Math.abs(Math.sin(t * (1.5 + cc * 2.5) + a * 40));
      }
      c.globalAlpha = alpha * (p.alpha || 1);
      c.fillStyle = cols[i % cols.length];
      c.shadowColor = c.fillStyle; c.shadowBlur = r * 2.2;
      c.beginPath(); c.arc(x, y, Math.max(.8, r), 0, 7); c.fill();
      c.shadowBlur = 0; c.globalAlpha = 1;
    });
  }

  const _off = (typeof document !== 'undefined') ? document.createElement('canvas') : null;
  function glitchScreen(c, t, W, H, p) {
    const pulse = Math.pow(Math.max(0, Math.sin(t * 2.3)), 3) * .9 + Math.pow(Math.max(0, Math.sin(t * 7.7 + 1)), 6);
    const inten = (p.base !== undefined ? p.base : .15) + pulse * (p.amount || 1);
    const x = (p.x !== undefined ? p.x : .2) * W, y = (p.y !== undefined ? p.y : .2) * H;
    const w = (p.w || .6) * W, h = (p.h || .55) * H;
    if (_off && p.content) {
      _off.width = Math.max(2, Math.round(w)); _off.height = Math.max(2, Math.round(h));
      const o = _off.getContext('2d');
      o.clearRect(0, 0, w, h);
      p.content(o, t, w, h);
      const R = bucketRng(p.seed || 9, Math.floor(t * 18));
      c.save();
      rr(c, x, y, w, h, (p.r || .02) * U(W, H)); c.clip();
      const slices = 16;
      for (let i = 0; i < slices; i++) {
        const sy = (i / slices) * h, sh = h / slices + 1;
        const dx = (R() - .5) * 46 * inten * (R() < .25 ? 2.2 : 1);
        c.drawImage(_off, 0, sy, w, sh, x + dx, y + sy, w, sh);
      }
      // rgb-ish fringes
      if (inten > .25) {
        c.globalCompositeOperation = 'screen'; c.globalAlpha = .18 * inten;
        c.drawImage(_off, x + 3 * inten, y); c.drawImage(_off, x - 3 * inten, y);
        c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
      }
      // black bars + noise blocks
      c.fillStyle = 'rgba(0,0,0,.85)';
      for (let i = 0; i < 3 * inten; i++) if (R() < inten) c.fillRect(x, y + R() * h, w, 1 + R() * 5);
      c.fillStyle = 'rgba(255,255,255,.5)';
      for (let i = 0; i < 5 * inten; i++) if (R() < inten * .7) c.fillRect(x + R() * w, y + R() * h, 2 + R() * 22, 2 + R() * 5);
      c.restore();
    }
    // scanlines + frame
    c.save();
    rr(c, x, y, w, h, (p.r || .02) * U(W, H)); c.clip();
    c.fillStyle = 'rgba(0,0,0,.14)';
    for (let yy = y; yy < y + h; yy += 4) c.fillRect(x, yy, w, 1.5);
    c.restore();
    rr(c, x, y, w, h, (p.r || .02) * U(W, H));
    c.strokeStyle = p.color || '#39d98a'; c.lineWidth = Math.max(2, U(W, H) * .004); c.stroke();
  }

  function screenContent(c, t, W, H) {
    // fake telemetry screen drawn into glitchScreen's offscreen buffer
    const R = bucketRng(42, Math.floor(t * 6));
    c.fillStyle = '#0e1a2e'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#12263f'; c.fillRect(0, 0, W, H * .13);
    text(c, 'SYSTEM MONITOR', W * .05, H * .065, H * .055, '#7cffb2', { align: 'left' });
    for (let i = 0; i < 5; i++) {
      const y = H * (.24 + i * .13);
      const v = 0.25 + R() * 0.7;
      c.fillStyle = 'rgba(124,255,178,.25)'; c.fillRect(W * .05, y, W * .55, H * .055);
      c.fillStyle = '#39d98a'; c.fillRect(W * .05, y, W * .55 * v, H * .055);
      text(c, (40 + Math.floor(R() * 59)) + '%', W * .64, y + H * .028, H * .045, '#9fd8ff', { align: 'left' });
    }
    const blinkOn = Math.sin(t * 9) > 0;
    if (blinkOn) text(c, 'ANOMALY DETECTED', W * .5, H * .93, H * .05, '#e34a3c');
  }

  function infographic(c, t, W, H, p) {
    const u = U(W, H);
    const x0 = (p.x !== undefined ? p.x : .1) * W, x1 = (p.x1 !== undefined ? p.x1 : .9) * W;
    const y = (p.y !== undefined ? p.y : .55) * H;
    const nodes = p.nodes || [{ label: '200', sub: 'start' }, { label: '1K', sub: 'first win' }, { label: 'VIP', sub: 'noticed' }, { label: 'BAN', sub: 'review' }];
    const pr = ease('inOutCubic', clamp01(t / (p.dur || 2.4)));
    c.strokeStyle = 'rgba(190,215,255,.85)'; c.lineWidth = Math.max(3, u * .007); c.lineCap = 'round';
    c.beginPath(); c.moveTo(x0, y); c.lineTo(x0 + (x1 - x0) * pr, y); c.stroke();
    nodes.forEach((nd, i) => {
      const fx = nodes.length === 1 ? .5 : i / (nodes.length - 1);
      const nx = x0 + (x1 - x0) * fx;
      const st = fx * (p.dur || 2.4) * .92;
      const pop = ease('outBack', (t - st) / .4);
      if (pop <= 0) return;
      const r = u * .02 * Math.max(.01, pop);
      const col = nd.color || '#ffd94a';
      c.fillStyle = col; c.shadowColor = col; c.shadowBlur = u * .02;
      c.beginPath(); c.arc(nx, y, r, 0, 7); c.fill(); c.shadowBlur = 0;
      const up = i % 2 === 0;
      text(c, nd.label, nx, y + (up ? -1 : 1) * u * .075, (p.size || .04) * H * Math.min(1.2, pop), col, {});
      if (nd.sub) text(c, nd.sub, nx, y + (up ? -1 : 1) * u * .125, (p.size || .04) * H * .55, '#cfe6ff', {});
    });
  }

  function ringGauge(c, t, W, H, p) {
    const u = U(W, H);
    const cx = (p.x !== undefined ? p.x : .5) * W, cy = (p.y !== undefined ? p.y : .5) * H;
    const R = (p.r || .15) * u;
    const target = p.value !== undefined ? p.value : .87;
    const pr = ease(p.ease || 'outCubic', clamp01(t / (p.dur || 1.6)));
    c.strokeStyle = 'rgba(160,190,255,.18)'; c.lineWidth = Math.max(4, u * .016);
    c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke();
    c.strokeStyle = p.color || '#39d98a'; c.lineCap = 'round';
    c.shadowColor = p.color || '#39d98a'; c.shadowBlur = u * .015;
    c.beginPath(); c.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * target * pr); c.stroke();
    c.shadowBlur = 0;
    // ticks
    c.strokeStyle = 'rgba(190,215,255,.5)'; c.lineWidth = 2;
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * Math.PI * 2;
      c.beginPath();
      c.moveTo(cx + Math.cos(a) * R * 1.12, cy + Math.sin(a) * R * 1.12);
      c.lineTo(cx + Math.cos(a) * R * 1.2, cy + Math.sin(a) * R * 1.2);
      c.stroke();
    }
    text(c, Math.round(target * pr * 100) + '%', cx, cy, (p.size || .07) * H, p.color || '#39d98a', {});
    if (p.label) text(c, p.label, cx, cy + R * 1.45, (p.labSize || .026) * H, '#cfe6ff', { ls: 2 });
  }

  function callout(c, t, W, H, p) {
    const u = U(W, H);
    const pop = ease('outBack', t / .45);
    if (pop <= 0) return;
    const bx = (p.x !== undefined ? p.x : .7) * W, by = (p.y !== undefined ? p.y : .3) * H;
    const tx = (p.tx !== undefined ? p.tx : .5) * W, ty = (p.ty !== undefined ? p.ty : .45) * H;
    const col = p.color || '#ffd94a';
    // arrow (bezier with arrowhead)
    const pr = ease('outCubic', clamp01(t / .5));
    const mx2 = (bx + tx) / 2, my2 = Math.min(by, ty) - u * .06;
    c.strokeStyle = col; c.lineWidth = Math.max(3, u * .007); c.lineCap = 'round';
    c.beginPath(); c.moveTo(bx, by);
    c.quadraticCurveTo(lerp(bx, mx2, pr), lerp(by, my2, pr), lerp(bx, tx, pr), lerp(by, ty, pr));
    c.stroke();
    const ang = Math.atan2(ty - my2, tx - mx2);
    c.fillStyle = col;
    c.beginPath();
    c.moveTo(tx, ty);
    c.lineTo(tx - Math.cos(ang - .45) * u * .035, ty - Math.sin(ang - .45) * u * .035);
    c.lineTo(tx - Math.cos(ang + .45) * u * .035, ty - Math.sin(ang + .45) * u * .035);
    c.closePath(); c.fill();
    bubble(c, bx, by, p.text || 'NOTE', (p.size || .03) * H * Math.min(1.15, pop), col);
  }

  function transition(c, t, W, H, p) {
    const u = U(W, H);
    const pr = clamp01(t / (p.dur || .4));
    const col = p.color || '#39d98a';
    if (p.type === 'flash') {
      c.globalAlpha = Math.sin(pr * Math.PI) * (p.alpha || .95);
      c.fillStyle = p.flashColor || '#ffffff'; c.fillRect(0, 0, W, H);
      c.globalAlpha = 1;
    } else if (p.type === 'bars') {
      const close = pr < .5 ? ease('inOutCubic', pr * 2) : 1 - ease('inOutCubic', (pr - .5) * 2);
      c.fillStyle = p.barColor || '#05060e';
      const bw = u * .16 * close;
      c.fillRect(0, 0, W, bw); c.fillRect(0, H - bw, W, bw); c.fillRect(0, 0, bw, H); c.fillRect(W - bw, 0, bw, H);
    } else if (p.type === 'iris') {
      const r = (1 - ease('inOutCubic', pr)) * U(W, H) * 1.1;
      c.save();
      c.beginPath(); c.rect(0, 0, W, H); c.arc(W / 2, H / 2, Math.max(0, r), 0, 7, true);
      c.fillStyle = p.color || '#05060e'; c.fill('evenodd'); c.restore();
    } else { // wipe
      const x = (pr * 1.4 - .2) * W;
      c.fillStyle = p.barColor || col;
      c.fillRect(x - W * .65, 0, W * .65, H);
      c.fillStyle = 'rgba(255,255,255,.85)';
      c.fillRect(x - u * .008, 0, u * .016, H);
    }
  }

  function playbar(c, t, W, H, p, markers) {
    const y = (p.y !== undefined ? p.y : .94) * H;
    const x0 = (p.x || .06) * W, x1 = (p.x1 || .94) * W;
    const dur = p.duration || 10;
    c.strokeStyle = 'rgba(190,215,255,.4)'; c.lineWidth = Math.max(2, U(W, H) * .004);
    c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    c.fillStyle = '#39d98a';
    c.fillRect(x0, y - 2, (x1 - x0) * clamp01(t / dur), 4);
    (markers || []).forEach(m => {
      const mx = x0 + (x1 - x0) * clamp01(m.t / dur);
      const hot = Math.abs(t - m.t) < .25;
      c.fillStyle = hot ? '#ffd94a' : 'rgba(255,217,74,.85)';
      c.beginPath(); c.arc(mx, y, hot ? U(W, H) * .012 : U(W, H) * .007, 0, 7); c.fill();
      if (hot || p.labels) text(c, m.label, mx, y - U(W, H) * .035, (p.size || .02) * H, '#ffd94a', {});
    });
    const px = x0 + (x1 - x0) * clamp01(t / dur);
    c.fillStyle = '#fff'; c.beginPath(); c.arc(px, y, U(W, H) * .008, 0, 7); c.fill();
  }

  /* ================= scene composer ================= */
  function createScene(opts) {
    opts = opts || {};
    const layers = [];
    const scene = {
      duration: opts.duration || 10,
      markers: (opts.markers || []).slice().sort((a, b) => a.t - b.t),
      layers,
      add(layer) { layers.push(Object.assign({ at: 0, dur: null, hold: false }, layer)); return scene; },
      render(c, t, W, H) {
        for (const L of layers) {
          const lt = t - L.at;
          if (lt < 0) continue;
          if (L.dur != null && lt > L.dur && !L.hold) continue;
          const comp = typeof L.comp === 'string' ? COMPONENTS[L.comp] : L.comp;
          if (!comp) continue;
          c.save();
          if (L.alpha !== undefined) c.globalAlpha = L.alpha;
          comp(c, lt, W, H, L);
          c.restore();
        }
      },
      markersAt(t) { return scene.markers.filter(m => Math.abs(m.t - t) < .001); },
      markersBetween(a, b) { return scene.markers.filter(m => m.t >= a && m.t <= b); }
    };
    return scene;
  }

  /* Story-prop adapter: paint a motion component full-frame inside a shot prop.
   * Host supplies getCtx (e.g. rig.js ctx()). `from` = film time the prop's
   * local clock starts at (use the shot's t). */
  function storyProp(getCtx, compName, params, from) {
    const comp = typeof compName === 'string' ? COMPONENTS[compName] : compName;
    return function (o, t) {
      const c = getCtx();
      const W = c.canvas.width, H = c.canvas.height;
      c.save();
      c.setTransform(1, 0, 0, 1, 0, 0);
      comp(c, Math.max(0, t - (from || 0)), W, H, Object.assign({}, params, o && o.mg ? o.mg : {}));
      c.restore();
    };
  }

  const COMPONENTS = {
    bg, kinetic, counter, chart, hud, particles, glitchScreen,
    infographic, ringGauge, callout, transition,
    screen: screenContent
  };

  return {
    easings: E, ease, clamp01, clamp, lerp,
    rng, bucketRng, fmt, fmtInt,
    makeTrack, tween,
    U, rr, text, FONT,
    components: COMPONENTS,
    bg, kinetic, counter, chart, hud, particles, glitchScreen, screenContent,
    infographic, ringGauge, callout, transition, playbar, bubble,
    createScene, storyProp
  };
});
