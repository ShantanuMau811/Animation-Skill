// Last Courier — silent action short (9:16). Music bed + library SFX + burned beat captions.
// Hero couriers a package through the city while the villain chases.
export const cast = {
  hero:    { base: 'hero',   top: 'hoodie', topC: 'red',   pant: 'black', shoe: 'sneaker', hair: 'short', hairC: ['#6b3f22', '#4c2b16'] },
  villain: { base: 'man',    top: 'hoodie', topC: 'black', pant: 'black', shoe: 'sneaker', hair: 'short', hairC: ['#14141c', '#0c0c12'], hat: 'cap', hatC: 'black' },
  woman:   { base: 'woman',  top: 'tee',    topC: 'teal',  pant: 'jeans', shoe: 'sneaker', hair: 'long',  hairC: ['#2b2c38', '#1b1c26'] },
};
export default {
  title: 'LAST COURIER', aspect: '9:16', fps: 25, length: 32, season: 'summer', filmBars: .05,
  shots: [
    { t: 0, vo: "Package mil gaya — ab rukna nahi hai!",
      sfx: [{ name: 'car-horn', t: 2.6, gain: .5, dur: 1 }],
      set: 'street', cam: { on: [0, 1, 0], h: 3.0, span: 4.5 },
      props: [ { name: 'scooter', at: [2.6, -2.2], scale: 1.0 },
               { name: 'taxi', at: [-2.8, -3.0], scale: 1.2 } ],
      actors: [ { id: 'hero', path: [[0, -3.4, .8], [3.2, 2.6, .8]], pose: 'run', hold: 'bag', face: 'flat' }] },

    { t: 4, vo: "Peeche villain aa gaya!",
      sfx: [{ name: 'siren', t: .3, gain: .45, dur: 3.2 }, { name: 'car-horn', t: 2.8, gain: .5, dur: 1 }],
      set: 'street', cam: { on: 'hero', size: 'full', follow: true },
      props: [ { name: 'taxi', at: [1.5, -2.8], scale: 1.2 } ],
      actors: [ { id: 'hero', path: [[0, -1.5, .6], [4, 3.4, .6]], pose: 'run', hold: 'bag', face: 'flat' },
                { id: 'villain', path: [[0, -3.6, .2], [4, -.6, .2]], pose: 'run', face: 'angry' }] },

    { t: 8, vo: "Villain crates par phisla!",
      sfx: [{ name: 'door-bang', t: 2.6, gain: .7, dur: .8 }, { name: 'glass-break', t: 2.65, gain: .35, dur: .6 }],
      set: 'parking', cam: { on: [0, 1, 0], h: 3.0, span: 4.2 },
      props: [ { name: 'box', at: [-1.2, 0], scale: 1.2 } ],
      actors: [ { id: 'hero', path: [[0, -3.2, .9], [4, 3.0, .9]], pose: 'run', hold: 'bag', face: 'flat' },
                { id: 'villain', path: [[0, -3.4, .4], [2.6, -1.2, .4]], pose: 'run', face: 'angry',
                  do: [[2.6, 'cheeks', 'shock']] }] },

    { t: 12, vo: "Bheed ke beech se hero nikal gaya!",
      sfx: [{ name: 'car-horn', t: 1.2, gain: .4, dur: .8 }],
      set: 'villageSquare', cam: { on: [0, 1, 0], h: 3.2, span: 4.6 },
      actors: [ { id: 'hero', path: [[0, -3.6, -.5], [4, 3.6, -.5]], pose: 'run', hold: 'bag', face: 'flat' },
                { id: 'woman', at: [-6.5, -4.2], pose: 'idle', face: 'happy' }] },

    { t: 16, vo: "Chhalang! Rukna mana hai.",
      sfx: [{ name: 'door-bang', t: 2.0, gain: .6, dur: .7 }],
      set: 'road', cam: { on: 'hero', size: 'full', follow: true },
      props: [ { name: 'log', at: [.4, .6], scale: 1.1 } ],
      actors: [ { id: 'hero', path: [[0, -2.5, .6], [4, 3.2, .6]], pose: 'run', hold: 'bag', face: 'flat' }],
      fx: [{ name: 'impact', x: .5, y: .45, t: 2.0, s: 1.1 }] },

    { t: 20, vo: "Hero chhup gaya... villain dhoond raha hai.",
      sfx: [{ name: 'door-close', t: 2.8, gain: .5, dur: .8 }],
      set: 'yard', cam: { on: [0, 1, 0], h: 2.8, span: 4.0 },
      props: [ { name: 'box', at: [-2.9, -.6], scale: 1.3 } ],
      actors: [ { id: 'hero', at: [-2.2, .4], pose: 'think', hold: 'bag', face: 'flat' },
                { id: 'villain', path: [[0, 3.4, .8], [3, 1.2, .8]], pose: 'walk', face: 'angry' }] },

    { t: 24, vo: "Aakhri stretch — taxi tak pahunchna hai!",
      sfx: [{ name: 'siren', t: 0, gain: .35, dur: 1.6 }, { name: 'car-horn', t: 3.2, gain: .5, dur: .9 }],
      set: 'street', cam: { on: [0, 1, 0], h: 2.8, span: 4.4 },
      props: [ { name: 'taxi', at: [1.2, -1.6], scale: 1.2 } ],
      actors: [ { id: 'villain', at: [-1.8, .5], pose: 'think', face: 'angry' },
                { id: 'hero', path: [[0, -3.4, 1.2], [3.5, .8, 1.2]], pose: 'run', hold: 'bag', face: 'flat' }] },

    { t: 28, vo: "Delivery complete! Mission success.",
      sfx: [{ name: 'applause', t: 0, gain: .5, dur: 2.5 }, { name: 'alarm-bell', t: 1.2, gain: .4, dur: .8 }],
      set: 'villageSquare', cam: { on: [0, 1, 0], h: 2.9, span: 4.0 },
      props: [ { name: 'hotAirBalloon', at: [1.8, -6], y: 2.1, scale: 1.0, shadow: false },
               { name: 'taxi', at: [-2.4, -1.4], scale: 1.0 } ],
      actors: [ { id: 'hero', at: [-.5, .4], pose: 'show', hold: 'bag', face: 'happy' },
                { id: 'woman', at: [.7, .4], pose: 'cheer', face: 'happy' }],
      fx: ['confetti'] },
  ],
};
