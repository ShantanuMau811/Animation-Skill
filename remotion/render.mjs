// render.mjs - programmatic Remotion render (low-concurrency, CPU-safe).
// Usage:
//   node render.mjs --comp ToolchainTitle --out out/title.mp4 [--scale 0.5] [--crf 23] [--concurrency 1]
// Env: REMOTION_CHROMIUM  existing Chromium/Chrome executable (avoids Remotion's
//      browser download; used with the Animation-Skill sandbox Chromium).
//      ANIMATION_CONCURRENCY  default parallel frame renders (default 1 here).
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = {};
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith('--')) {
    const k = argv[i].slice(2);
    args[k] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true;
  }
}
const compId = args.comp || 'ToolchainTitle';
const out = path.resolve(args.out || path.join(here, 'out', compId + '.mp4'));
const scale = args.scale ? parseFloat(args.scale) : 0.5;
const crf = args.crf ? parseInt(args.crf, 10) : 23;
const concurrency = Math.max(1, parseInt(args.concurrency || process.env.ANIMATION_CONCURRENCY || '1', 10));
const chromiumExecutable =
  process.env.REMOTION_CHROMIUM ||
  (fs.existsSync('/tmp/chromium') ? '/tmp/chromium' : undefined);

console.log(`[remotion] comp=${compId} out=${out} scale=${scale} crf=${crf} concurrency=${concurrency}`);
console.log(`[remotion] browserExecutable=${chromiumExecutable || '(Remotion-managed)'}`);

const serveUrl = await bundle({
  entryPoint: path.join(here, 'src', 'index.jsx'),
  webpackOverride: (config) => config,
});
const composition = await selectComposition({ serveUrl, id: compId, browserExecutable: chromiumExecutable });

const t0 = Date.now();
await renderMedia({
  composition,
  serveUrl,
  codec: 'h264',
  outputLocation: out,
  scale,
  crf,
  concurrency,
  browserExecutable: chromiumExecutable,
  chromeMode: chromiumExecutable ? 'chrome-for-testing' : undefined,
  binariesDirectory: process.env.REMOTION_BINARIES || undefined,
  frameRange: args.frames ? args.frames.split(',').map(Number) : undefined,
  x264Preset: 'veryfast',
  onProgress: ({ progress }) => {
    if (Math.round(progress * 100) % 25 === 0) console.log(`[remotion] ${(progress * 100).toFixed(0)}%`);
  },
});
console.log(`[remotion] DONE ${out} in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
