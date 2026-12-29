# Shotcraft direction notes (adapted techniques, not vendored code)

Upstream: Video Shotcraft — https://github.com/Vincentwei1021/video-shotcraft
(observed at commit `7c8f06b`, license Apache-2.0). Only the *direction
method* is adopted here; no demos, template, workbench, or media from that
repository are copied into this project. Remotion compositions in `remotion/`
credit the cards they adapt in their header comments.

## Cards consulted and how they map to this studio

- **opening/spotlight-hero-card** — a dark field, a light pool that travels in
  stations and locks onto the single hero object (pulse on lock), then the
  hero rises with overshoot and settles. *Maps to:* the Remotion
  `ToolchainTitle` opening (pool sweep → lock pulse → spring rise), and in the
  Canvas studio to a `push` camera move + `pop` prop entrance. Rule kept:
  one hero, light does the directing, effects only on the hero.
- **typography/vertical-word-roll-blur-cycle** — a vertical word reel: each
  step mixes `0.7·outQuint + 0.3·outBack`, neighbouring rows blur/grey with
  distance, and the row only takes the accent colour the moment it settles.
  *Maps to:* `WordRoll` in `remotion/src/Compositions.jsx` and the kinetic
  typography component in `engine/motion.js`.
- **data/chart-live-moves** — charts that draw on live rather than appearing
  finished. *Maps to:* `LiveChart` (draw-on stroke, axis rescales mid-shot)
  and `MG.components.chart` (draw-on with end bubble).

## Standing direction rules adopted

1. Open on one hero; no multi-object choreography in the first beat.
2. Light/spotlight selects the subject before the camera moves.
3. Rises use overshoot springs; landings are exact (no trailing drift).
4. Rolling words/counters settle into the accent colour only on landing.
5. Data graphics animate their drawing; static finished charts are avoided.
6. Every shot names its technique, duration, and the sound pinned to its
   landing beat (sound events belong on actions, not on words).
