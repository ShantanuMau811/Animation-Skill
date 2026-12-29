# Remotion module (Animation-Skill toolchain)

Frame-accurate React compositions for motion graphics, rendered programmatically
at low concurrency for CPU-only machines (no GPU required).

- Compositions: `src/Compositions.jsx` — `ToolchainTitle` (spotlight lock + word-roll
  headline), `ToolchainStats` (digit-roll counter, live chart with axis rescale, HUD).
  `RewindTitle`/`RewindStats` reuse the same components with rewind-themed
  defaultProps (components accept title/rollWords/subtitle and
  amount/prefix/caption/chartLabel/flag; Toolchain defaults are unchanged).
  Direction follows Video Shotcraft recipe cards (Apache-2.0) — see
  `../docs/reports/TOOLCHAIN_REPORT.md` for attribution and the integration map.
- Render: `npm install` once, then e.g.
  `node render.mjs --comp ToolchainTitle --out out/title.mp4 --scale 0.5 --crf 23`
- Set `REMOTION_CHROMIUM=/path/to/chromium` to reuse an existing Chromium instead of
  Remotion downloading Chrome Headless Shell. `ANIMATION_CONCURRENCY=1` is the default
  in `render.mjs` (preview scale 0.5; use `--scale 1` for final quality).
- License note: Remotion has its own license (free for individuals/small teams;
  company license for larger for-profit use). See `docs/reports/TOOLCHAIN_REPORT.md`.
