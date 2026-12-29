import React from 'react';
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

/*
 * Toolchain proof compositions.
 * Direction techniques adapted (original code, not copied demos) from
 * Video Shotcraft recipe cards (Apache-2.0, Vincentwei1021/video-shotcraft):
 *  - opening/spotlight-hero-card: dark field, a light pool that travels in
 *    stations and locks onto the hero with a pulse, then the hero rises.
 *  - typography/vertical-word-roll-blur-cycle: a vertical word reel whose
 *    rows blur/grey with distance and only take the accent colour on settle.
 *  - data/chart-live-moves: a live-drawing chart whose axis rescales mid-shot.
 */

const FONT = "'Arial Black', Arial, sans-serif";
const GOLD = '#ffd94a';
const GREEN = '#39d98a';
const RED = '#e34a3c';

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const seg = (f, a, b) => clamp01((f - a) / (b - a));
const easeOutQuint = (t) => 1 - Math.pow(1 - t, 5);
const mixEase = (t) => 0.7 * easeOutQuint(t) + 0.3 * (1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2));

function Background({ hue = '#0b1e3a' }) {
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 90% at 50% 30%, ${hue} 0%, #05060e 70%)` }}>
      <AbsoluteFill style={{
        backgroundImage: 'linear-gradient(rgba(120,180,255,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(120,180,255,.06) 1px, transparent 1px)',
        backgroundSize: '80px 80px',
      }} />
    </AbsoluteFill>
  );
}

/* vertical word reel: position p accumulates over windows; rows blur/grey by distance */
function WordRoll({ words, rowH = 92, fontSize = 64, fps }) {
  const frame = useCurrentFrame();
  const t = frame / fps;
  const STEPS = [0.45, 1.15, 1.85]; // seconds each word lands
  const WIN = 0.4;
  let p = 0;
  for (const s of STEPS) p += mixEase(seg(t, s - WIN, s));
  p = Math.min(p, words.length - 1);
  return (
    <div style={{ height: rowH * 3, overflow: 'hidden', position: 'relative', width: 920, WebkitMaskImage: 'linear-gradient(transparent, black 22%, black 78%, transparent)', maskImage: 'linear-gradient(transparent, black 22%, black 78%, transparent)' }}>
      <div style={{ transform: `translateY(${rowH - p * rowH}px)` }}>
        {words.map((w, i) => {
          const d = Math.abs(i - p);
          const blur = d < 1 ? 3 * d : 3 + 2 * Math.min(d - 1, 1);
          const settled = clamp01(1 - 2.4 * d);
          const col = settled > 0.5 ? GOLD : '#8fa3bf';
          return (
            <div key={w} style={{
              height: rowH, lineHeight: rowH + 'px', textAlign: 'center', whiteSpace: 'nowrap',
              fontFamily: FONT, fontSize, color: col, filter: `blur(${blur.toFixed(2)}px)`,
              opacity: d < 1 ? 1 - 0.55 * d : Math.max(0.25, 0.4 - 0.15 * (d - 1)),
            }}>{w}</div>
          );
        })}
      </div>
    </div>
  );
}

export const ToolchainTitle = ({ title = 'CRYPLUV', rollWords = ['NEVER BLINKS', 'NEVER RUSHES', 'NEVER LOSES CONTROL'], subtitle = 'PROFESSIONAL TOOLCHAIN TEST' }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // spotlight pool: travels in stations, locks at f30 with a 6% pulse
  const poolX = interpolate(frame, [0, 10, 18, 30], [180, 700, 420, 540], { easing: Easing.inOut(Easing.cubic) });
  const lockPulse = 1 + 0.06 * Math.max(0, 1 - Math.abs(frame - 30) / 6);
  const rise = spring({ frame: frame - 30, fps, config: { damping: 12, stiffness: 90, mass: 0.9 } });
  const subA = interpolate(frame, [38, 55], [0, 1]);
  return (
    <AbsoluteFill>
      <Background />
      <div style={{
        position: 'absolute', width: 760, height: 760, borderRadius: '50%', left: poolX - 380, top: 380,
        transform: `scale(${lockPulse * (0.9 + 0.1 * seg(frame, 0, 30))})`,
        background: 'radial-gradient(circle, rgba(255,230,170,.34) 0%, rgba(255,220,150,.10) 45%, transparent 70%)',
      }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 34 }}>
        <div style={{ transform: `translateY(${(1 - rise) * 90}px) scale(${0.85 + 0.15 * rise})` }}>
          <div style={{ fontFamily: FONT, fontSize: 150, color: '#fff', letterSpacing: 2, textShadow: '0 10px 40px rgba(0,0,0,.6)' }}>{title}</div>
        </div>
        <WordRoll words={rollWords} fps={fps} />
        <div style={{ opacity: subA, marginTop: 26, fontFamily: FONT, fontSize: 34, color: '#bfe9ff', letterSpacing: 6 }}>
          {subtitle}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

function DigitColumn({ digit, delay, frame, rowH = 130, fontSize = 104 }) {
  const rows = [];
  for (let r = 0; r < 4; r++) for (let d = 0; d <= 9; d++) rows.push(d);
  const u = easeOutQuint(seg(frame, 12 + delay, 52 + delay));
  // start 3 full turns above the target digit, settle onto it
  const offset = -((30 + digit) - 30 * u) * rowH;
  return (
    <div style={{ width: 84, height: rowH, overflow: 'hidden' }}>
      <div style={{ transform: `translateY(${offset}px)` }}>
        {rows.map((d, i) => (
          <div key={i} style={{ height: rowH, lineHeight: rowH + 'px', textAlign: 'center', fontFamily: FONT, fontSize, color: GOLD }}>{d}</div>
        ))}
      </div>
    </div>
  );
}

function LiveChart({ frame, label = 'PORTFOLIO' }) {
  const W = 880, H = 300, padL = 150, padB = 34, padT = 16;
  const pts = [0.14, 0.26, 0.22, 0.4, 0.36, 0.55, 0.68, 0.8, 0.92, 1.0];
  const maxY = frame < 62 ? 100 : 200; // axis rescale shock mid-shot
  const path = pts.map((v, i) => {
    const x = padL + (W - padL - 20) * (i / (pts.length - 1));
    const y = padT + (H - padT - padB) * (1 - (v * (maxY === 200 ? 200 : 100)) / maxY);
    return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  const grow = seg(frame, 18, 78);
  const len = 1400;
  return (
    <svg width={W} height={H}>
      {[0.25, 0.5, 0.75, 1].map((f) => (
        <line key={f} x1={padL} x2={W - 10} y1={padT + (H - padT - padB) * (1 - f)} y2={padT + (H - padT - padB) * (1 - f)} stroke="rgba(160,200,255,.18)" strokeWidth="2" />
      ))}
      <path d={path} fill="none" stroke={GREEN} strokeWidth="7" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - grow)} />
      {[0.5, 1].map((f) => (
        <text key={f} x={padL - 14} y={padT + (H - padT - padB) * (1 - f) + 10} textAnchor="end" fill="#9fb6d8" fontSize="30" fontFamily="Arial" fontWeight="700">
          {Math.round(maxY * f)}%
        </text>
      ))}
      <text x={W - 16} y={padT + 6} textAnchor="end" fill={frame >= 62 ? GOLD : '#9fb6d8'} fontSize="28" fontFamily="Arial" fontWeight="700">
        {maxY === 200 ? 'AXIS ×2' : label}
      </text>
    </svg>
  );
}

export const ToolchainStats = ({ amount = 48250, prefix = '$', caption = 'FICTIONAL WINNINGS', chartLabel = 'PORTFOLIO', flag = 'ANOMALY 87%' }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const digits = String(amount).padStart(5, '0').split('').map(Number);
  const pop = spring({ frame: frame - 74, fps, config: { damping: 11, stiffness: 120 } });
  const feed = 'CH-' + String(7 + Math.floor(frame / 25)).padStart(2, '0');
  const corner = (style) => <div style={{ position: 'absolute', width: 54, height: 54, borderColor: GREEN, ...style }} />;
  return (
    <AbsoluteFill>
      <Background hue="#0d2b2e" />
      {corner({ left: 36, top: 36, borderLeft: '5px solid', borderTop: '5px solid' })}
      {corner({ right: 36, top: 36, borderRight: '5px solid', borderTop: '5px solid' })}
      {corner({ left: 36, bottom: 36, borderLeft: '5px solid', borderBottom: '5px solid' })}
      {corner({ right: 36, bottom: 36, borderRight: '5px solid', borderBottom: '5px solid' })}
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 44 }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 4 }}>
          <div style={{ fontFamily: FONT, fontSize: 110, color: GOLD, lineHeight: '130px' }}>{prefix}</div>
          {digits.map((d, i) => <DigitColumn key={i} digit={d} delay={i * 4} frame={frame} />)}
          <div style={{ fontFamily: FONT, fontSize: 34, color: '#bfe9ff', marginLeft: 18 }}>{caption}</div>
        </div>
        <LiveChart frame={frame} label={chartLabel} />
        <div style={{ fontFamily: 'Arial', fontWeight: 700, fontSize: 32, color: '#9fb6d8', letterSpacing: 3 }}>
          FEED {feed} · SIG {96 + (frame % 4)}%
        </div>
        <div style={{
          transform: `scale(${pop})`, opacity: seg(frame, 74, 82), background: '#3a0f0c', border: `4px solid ${RED}`,
          borderRadius: 18, padding: '18px 34px', fontFamily: FONT, fontSize: 44, color: '#ffb3ab',
        }}>{flag}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
