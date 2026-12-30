// Blender-MCP fallback scene: rendered with the studio three.js engine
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
