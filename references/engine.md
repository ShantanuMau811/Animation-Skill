# story.js - everything the engine understands
Look at the catalogue images while you write. A complete working film is in `examples/sample/story.js`.

```js
import{oval,box,line,poly,at,cel,hand,PAL}from'/engine/rig.js'   // only if you draw new things
export const cast={}, props={}, sets={}, poses={}, faces={}, holds={}     // all optional
export default{ title:'...', aspect:'16:9' /* or '9:16' */, fps:25, length:/* voice.json length */, season:'summer', filmBars:.055 /* cinematic bars, fraction of height; 0 = off */, captions:{on:true} /* or false */,
 shots:[ {t:0, vo:'words spoken in this shot', set:'yard', cam:{...}, actors:[...], props:[...], fx:[...]}, ... ],
 thumbs:[ ... ] }
```
`t` = start in seconds of the whole film; a shot ends where the next begins; the first is 0. **Times inside a shot (`do`, `path`, `talk`, `t0`) count from the start of that shot.** `vo` is only printed on the storyboard. For long films split the list: `import p1 from './part1.js'` and `shots:[...p1,...p2]`.

## Space
Metres. x = right, y = up, z = toward the camera. An adult is 1.62 tall, about 0.9 wide with arms. The default camera looks from the front, so people stand near z 0; z 1 is closer, z -2 further back. Rooms are 9 wide, back wall at z -2.55: keep people between x -3.5 and 3.5, z -1.6 and 1.5, and camera yaw within 30.

## Sets
`set:'yard'` or with options `set:{name:'room.classroom',board:'LATE!'}`.
- Outdoor: `road` (runs along x; z -3 to 3; `yaw:180` looks at the other side), `yard` (cottage x -5.6, shed 3.4, well 7.4), `meadow`, `forest` (path along z), `street` (town houses), `beach` (sand floor), `desert`, `mountain`, `lake`, `riverbank`, `canyon`, `prairie`, `orchard`, `farm`, `vineyard`, `campsite`, `island`, `waterfall`, `snowfield`, `winterVillage`, `autumnPark`, `springGarden`, `sunflowerField`, `lavenderField`, `bambooGrove`, `cherryGrove`, `jungle`, `savanna`, `oasis`, `coastCliff`, `playground`, `picnicPark`, `highland`, `volcano`, `swamp`. Home exteriors: `houseFront`, `frontGarden`, `driveway`, `porch`, `patio`, `rooftopTerrace`, `greenhouse`, `treehouse`, `poolYard`. Transport: `highway`, `parking`, `gasStation`, `trainStation`, `harbor`, `airport`, `tunnel`, `bridge`, `busStop`. Scenes: `villageSquare`, `schoolyard`, `carnival`, `constructionSite`, `castleYard`, `stage`, `farmersMarket`, `cityCenter`. Options: `season` summer|autumn|winter, `seed`.
- Rooms: `room.living` `kitchen` `bedroom` `classroom` `office` `shop` `attic` `hospital` `gym` `cellar`, home `bathroom` `dining` `kidsRoom` `study` `laundry` `nursery` `guestRoom` `foyer` `playroom` `teenRoom` `dressingRoom` `tvRoom` `conservatory` `pantry` `musicRoom` `walkInCloset`, public `cafe` `restaurant` `bakery` `library` `laboratory` `salon` `pharmacy` `market` `bookstore` `artStudio` `photoStudio` `garage`. Options: `bare:true` (no furniture), `wall:'#hex'`, `curtain:'teal'`, `winX` 0-1, `season`. `noFurniture:true` on the shot hides furniture once.
- `void` flat colour for inserts: `{name:'void',bg:['#centre','#edge']}`.
- On the shot: `time:` day|sunset|night|storm|dream, `blur:14` soft background for inserts, `in:'fade'|'flash'`, `out:'fade'`.

## Camera
`cam:{on:'hero', size:'medium', yaw:0}` or `cam:{on:[x,y,z], h:2.4}`.
- `on` an actor id or a point; `size` wide|full|medium|close|ecu, or `h` = visible height in metres; `span` = width in metres that must fit (use for two or more people, matters in 9:16).
- `dx`,`dy` shift; `yaw` degrees around the subject; `pitch`; `fov` (30); `roll`.
- `push:.1` slow zoom in (negative = out).
- Size presets: `wide|full|medium|close|ecu`, plus `ots` (over-the-shoulder: behind the actor named by `on`, looking past them; shift with `dx`). For narration about screens and games, `ots` is the workhorse. Never let the camera's `to` push pass through a prop or actor between the camera and the subject: end-state distance must stay in front of the nearest figure. `to:{...}` any of the same fields as the end state, with `ease` io|lin|in|out|back, `from`, `dur`. `follow:true` moves along with a walking actor. `shake:.5`, `shakeFor:.4`.

## Actors
`{id:'hero', at:[x,z], face:'smirk', pose:'hips', yaw:20}`
- `yaw` where they look **on screen**: + right, - left, 0 at us, 180 away (back view). `view:'back'` with yaw +-60 = back view with the face still visible.
- Acting over time: `do:[[0,'idle','flat'],[.8,'point','shock',35]]` = [time, pose, face, yaw]; or objects `{t,pose,face,yaw,tilt,lean,look,pitch,hold}`. Poses blend by themselves.
- Walking: `path:[[0,-2,.5],[2.5,2,.5]]` = [time, x, z, y?]. Walk or run, direction and leg speed follow from the path (about 1.2 m/s strolls, 2 walks briskly, over 2.6 runs). On the spot: `gait:'walk'`.
- `talk:true` or `talk:[[.2,1.4]]` lips follow the voice. `hold:'cup'` or `{name:'phone',screen:'#fff'}`. `sit:'side'|'front'` with a chair/sofa prop just behind (z -.1), `floor:1`. `lean`, `scale`, `rot` (90 = lying down, set y), `alpha`, `front:true` draw on top. Same person twice: `{id:'hero2',char:'hero'}`.
- Poses: idle hips wave point pointup pointself cheer up shrug think cross cheeks facepalm carry hold show phone push pull thumb peace plead sneak shoulder lap (walk and run are automatic).
- Faces: smirk flat happy smile laugh sad cry puppy angry rage shock scared worried think sleep calm proud tired evil curious.

## Props
`{name:'table', at:[x,z], y:0, scale:1, dir:-1, c:'teal', path:[...], anim:'float'|'shake'|'pop', t0:.5, t1:2, rot:15, spin:2, front:true}`
- Furniture and things: table(cloth) chair stool sofa armchair bed desk shelf door(open) fridge stove counter tv(on) laptop lamp(on) plant rug box(text) chest(open) bucket suitcase rock log campfire sign(text) car(moving) bus(moving) ghost portal trophy cake cage.
- Vehicles: `taxi` `policeCar` `sportsCar` `convertible` `pickupTruck` `ambulance` `fireTruck` `deliveryTruck` `motorcycle` (`rider:'hero'`) `trainEngine` `tram` `rowboat` `sailboat` `airplane` `helicopter` `hotAirBalloon` - palette-aware (`c:`); `moving:true` spins wheels/rotors/propeller.
- From the artwork: cottage cottageQ shed well treeBig tree blossom pine bush flowers grass.
- `scooter`: `{name:'scooter', view:'side'|'q', rider:'postman', face:'flat', speed:6, path:[...]}` (speed 0 = parked, no `rider` = empty).
- Hand items (in `hold`, or big: `{name:'item',item:'clock',scale:2.2,y:.8}`): baguette broom phone letter note(text) book cup bag bucket key torch money ball flower gift mic clock(hour, fast).
- `handBig` for close-ups: `{name:'handBig', kind:'open|fist|point|peace|thumb', item:'letter', r:-.5, c:'burgundy'}` with `cam:{on:[0,.6,0],h:2}` and `blur:14`.
- Colours: red burgundy coral navy dark jeans yellow green teal purple orange grey white black pink brown.

Extra library: 100 more props (ASSETS100 block at the end of `engine/props.js`, catalogued in `docs/ASSETS100.md`) - food/drink/fruit, plants, animals, home/leisure, tools/school, fantasy and tech props, all palette-aware (`c:`) like the built-ins.

Scene library (SCENES100, catalogued in `docs/SCENES100.md`): 56 new `set:` backgrounds/scenes (30 outdoor, 9 home exteriors, 9 transport, 8 place scenes), 28 new `room.` interiors and 16 vehicle props, all registered in `asset_manifest.py`.

Things in front of people (a table they sit behind) need a larger z than the person.

## Motion graphics (`engine/motion.js`)
A creation/animation system for data-and-type visuals, loaded by `engine/index.html` before play.js as `window.MG` (UMD: also `require()`-able in Node; unit tests in `tests/motion_test.js`). Painters take local time `t` and normalised 0-1 frame coordinates: `fn(ctx,t,W,H,p)`. Components: `bg` (animated gradient/blobs/grid/rays/grain), `kinetic` (word-staggered typography with keyword highlight), `counter` (count-up with milestone rings; duration is `tdur`), `chart` (line/area/bars draw-on with end bubble), `hud` (corners, rings, scanline, live readouts, level bars), `particles` (drift/rise/burst, seeded), `glitchScreen` + `screen` content (sliced/RGB-fringe screen), `infographic` (timeline nodes), `ringGauge`, `callout` (arrow + bubble), `transition` (wipe/bars/flash/iris), plus `playbar` (progress bar with SFX markers). Timing primitives: 12 easings (`MG.easings`, `MG.ease(name,t)`), keyframe tracks (`MG.makeTrack([[t,v,easeToNext]..])`), `MG.tween(t,at,dur,from,to,ease)`, seeded `MG.rng`/`bucketRng`, counter formatting `MG.fmt(v,{prefix,suffix,decimals})`.

In a film, composite a component as a prop: `import{ctx}from'/engine/rig.js'` then `bubbles: MG.storyProp(ctx,'particles',{mode:'rise',count:70,size:.006,seed:4}, SHOT_T)` in `export const props`. **Prop painters receive global film time**, so the 4th argument is the shot's start time (`from`) - the component's local clock starts at 0 there (the same fix the payout balance counter needed). Per-instance tweaks can ride on the shot prop as `mg:{...}`. For a standalone sequence, build `MG.createScene({duration, markers:[{t,label,sfx,gain,dur}]})`, `scene.add({comp, at, dur, ...params})`, `scene.render(ctx,t,W,H)`; `scripts/render_motion.py PAGE OUT.mp4` steps it frame-by-frame in Chromium and mixes the markers' library sounds at their exact times (never synthesised). Proof: `projects/motion_demo/` (10 s: kinetic headline, money counter, chart in a HUD frame, glitch screen, transitions, marker playbar).

Use graphics where they beat character animation - money to a counter, growth to a chart, revelation to kinetic type, system failure to a glitching HUD, history to a timeline. Not in every scene, and keep them out of the bottom caption safe area.

## Autonomous assets (`scripts/asset_manifest.py`)
`python3 scripts/asset_manifest.py PROJECT [--apply]` runs **before** story.js: per sentence of `voice.json`/script it finds the needed visual elements (concept lexicon) and resolves each by searching, in order: this project's custom props in story.js, engine props/items and the sfx library, `engine/motion.js` components, parametric painter recipes (`--apply` emits them into story.js `export const props`, with a `.bak-manifest` backup; re-running is idempotent), then generated images in `PROJECT/art/`. Writes `ASSET_MANIFEST.md` + `.json` with statuses REUSED / PROCEDURAL-CUSTOM / PROCEDURAL / PROCEDURAL-GENERATED / GENERATED / GENERATED-PENDING (prompt queued in `art/GENERATED_PROMPTS.md`, gradient fallback in use) / MISSING. Exit 2 while anything is MISSING - add a recipe/keyword or report it; never skip silently. Proof: `projects/asset_test_unfamiliar/` (octopus engineer, glass dome, jellyfish, submarine, vent stacks, thermal pipe - none existed in the repo; backdrop AI-generated into `art/deepsea.jpg`).

Depth warning: `play.js` depth-sorts props, so a full-screen backdrop prop must sit far behind the action (`at:[0,-25]`) or it will paint **over** the subjects. Foreground particles belong at `at:[0,0]`.

## Effects
`fx:['rain']` or `{name:'impact',x:.5,y:.4,t:.3,s:1}` (x,y as part of the frame): rain snow leaves speed focus impact sparkle dust confetti.

## Sound effects
On a shot: `sfx:['door-knock']` or `sfx:[{name:'door-open',t:.4,gain:.8,dur:1.2}]`. `t` counts from the start of the shot and is the moment the sound begins, so match it to the frame where the thing happens. `gain` 1 is normal; `dur` cuts a long sound short with a fade. Names starting with `bed-` are backgrounds that run for the whole shot and join up across neighbouring shots (gain about .5).

All are real recordings (sources in `sfx/CREDITS.txt`):
- One-shots: door-open (1.17s), door-creak (2.78s), door-creak-long (4.4s), door-knock-light (1.9s), door-knock (1.4s), door-knock-hard (1.68s), door-bang (1.7s), door-slam (0.9s), door-close (1.3s), footsteps-stairs (3.8s), footsteps-sand (2.7s), footsteps-gravel (4.8s), footsteps-leaves (4.8s), dog-bark (1.1s), dog-barks (4.47s), cat-meow (1.06s), cat-meows (3.21s), cat-angry (5s), rooster (2.17s), chickens (5s), crow (3.7s), cow (3.99s), sheep (5s), glass-break (2.47s), window-break (4.61s), laugh-woman (3.48s), laugh-man (4.47s), sneeze (0.94s), cough (1.32s), snore (5s), breath-scared (5s), baby-cry (4.65s), applause (4.86s), alarm-bell (2.63s), alarm-beep (4.95s), car-horn (2s), siren (3.22s), fireworks (5s), water-drop (2.05s), splash (1.08s), pour (3.43s), can-open (0.85s), sip (2.97s), swallow (2.12s), typing (5s), train-stop (5s), church-bell (5s), thunder-long (9s), thunder (4.65s), car-rev (4.8s).
- Backgrounds: bed-rain (rain), bed-rain-heavy (heavy rain), bed-wind (winter wind), bed-birds (morning birds), bed-crickets (night crickets), bed-fire (burning fire), bed-sea (sea waves), bed-forest (birdsong), bed-truck (diesel engine idling), bed-motor (motorbike idling), bed-train (inside a slow train), bed-clock (clock ticking, one tick a second).

Automatic, so do not add them yourself: footsteps for walking people (wood, stone, grass or snow by place; sand when the set has `floor:'sand'`) and birds, crickets, wind or rain outdoors; `campfire` brings its fire. `sfxAuto:false` on a shot, or on the whole story, turns this off.

How to use them: a sound for each visible action that would make one (door, knock, glass, animal, clock, horn), about 1 in every 3 or 4 shots. Put a door sound on the cut to the door, not on the word. A sound may start before its picture to pull us into the next scene. Leave the emotional beats quiet. Never two loud effects at once, and none that is not shown or clearly suggested.

## Captions and film bars
Captions are drawn by the engine from `PROJECT/captions.json`, built by `scripts/captions.py` audio-first: speech-model word times from `voice.json` when available, else `scripts/audiocore.py` aligns the script words to `voice.wav` itself (real onsets, inter-word pauses, envelope nuclei; per-word method tags `asr|audio-pause|audio-env|audio-linear`), else the labelled `words_est`/uniform estimates. Every build is QA-checked against the audio and writes `sync_report.json`; exports are `.json` (engine), `.ass` and `.srt`. Cues are at most two lines; words appear karaoke-style: the word being spoken is underlined and lifted a touch, and keyword words (game, design, system, money...) stay yellow throughout. Style and on/off resolve, weakest to strongest: engine defaults < `style` in captions.json < `captions:{...}` in story.js < `?captions=0|1` on the engine URL (`storyboard.py --no-captions`, `render.py --no-captions`). Keys: `on, size, color, keyword, bg, pad, outline, shadow, bottom, maxW`; `filmBars` (0-.12, fraction of frame height) is story-level. Captions sit in the bottom safe area, above the lower film bar; keep faces and key props out of the bottom fifth of a 9:16 frame. Thumbnails never get captions or bars. Preview on real frames with `captions.py PROJECT --preview` before rendering. `scripts/timeline.py PROJECT` compares shots/cues/SFX against the audio timeline (`--retime` re-times shots to spoken words); `scripts/doctor.py PROJECT --preflight` gates every render; `scripts/qc.py PROJECT` inspects the exported MP4.

## Thumbnails
A thumb is a shot without `t`, plus `text:['TWO','LINES']`, optional `tx,ty` (0-1), `size`, `tw` (max width), `colors`. In 16:9 put the person at the right (`at:[2,.6]`, `scale:1.4`, `cam:{on:[.9,1.15,0],h:2.5}`) and the text sits left; in 9:16 the text sits on top.

## New things
- **Person**: `export const cast={baker:{base:'man',top:'coat',topC:'white',hat:'beanie',hatC:'white',tache:false,hair:'curly',hairC:['#2b2c38','#1b1c26']}}`. Fields: top hoodie|jacket|cardigan|tee|plaid|suit|coat; topC, pant (colours); skirt; shoe sneaker|boot|black; hair none|short|bowl|bob|bun|long|spiky|curly; hat postcap|cap|straw|beanie|crown; glasses shades tache goatee beard wrinkles lash clip strap; skin; scale (child .7-.85).
- **Prop**: `export const props={bear:(o,t)=>{ oval(0,-270,210,240,'#8a5a36','#65402a'); ... }}`. Origin on the ground, up is negative, 478 units = 1 metre. **`t` is global film time, not shot-local** - a counter that must start at a shot's beginning uses a film-time offset (`o.from`, or `MG.storyProp(ctx, comp, params, shotT)`), otherwise it starts at its end value. Helpers: `box(x,y,w,h,radius,col,shade)`, `oval(cx,cy,rx,ry,col,shade)`, `poly([[x,y]..],col,shade)`, `line([x,y,x,y..],width,col)` (FLAT point array: 4 numbers = straight, 6 = one quadratic curve, 8+ = polyline through the points; nested `[[x,y],...]` arrays silently draw nothing), `at(x,y,rotation,()=>{...},scale)`. Always give the shade colour, keep the outline, build from 5-15 simple shapes, use `t` for a small movement. Overlay props drawn `front:true` (a hood over a head, a back view) must share the actor's `at` and sit in the same shot as that actor; alone they render at the wrong scale. Check every new prop at full size on the board: pips, dots and small text vanish at contact-sheet size (draw dots with `box(x,y,d,d,d/2,...)`).
- **Set**: `export const sets={beach:(K,o,{THREE})=>{ K.ground('#efd9a0'); K.hills(); K.bill('pine',4,-9,6); K.wall(-9,9,-6); return{sky:true,floor:'sand'}; }}`. K has ground, plane, box, bill(asset,x,z,height), wall, fence, trees, scatter, hills.
- **Pose**: `export const poses={salute:(s,t)=>({l:{x:-122,y:-268},r:{x:92,y:-640,kind:'open',r:-2.4,front:1}})}` (hand positions; head centre is 0,-630, shoulders +-75,-458).
- **Anything else** in one shot: `draw:(c,{u,t,W,H,txt,K})=>{...}` paints on top (canvas 2D).

## Checks
`storyboard.py` reports engine errors, gaps, shots under .6 s, shots over 5.5 s, repeated framing and sound names that do not exist. It cannot see a cropped head or a wrong idea: look at the boards.
