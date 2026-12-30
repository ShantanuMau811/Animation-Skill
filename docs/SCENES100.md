# SCENES100 - backgrounds, home, car & scene library

100 new engine assets in four groups. Outdoor/transport/scene entries are 3D `set:`
backgrounds (in `engine/world.js`), home/public interiors are `room.` presets,
and vehicles are 2D props in `engine/props.js`. All names are registered
in `scripts/asset_manifest.py`, so narration mentioning them classifies REUSED.

## Usage

```js
{t:0, vo:'...', set:'beach'}                                  // outdoor background
{t:5, vo:'...', set:'houseFront'}                            // home exterior scene
{t:9, vo:'...', set:'room.bathroom'}                          // home interior
{t:13, vo:'...', set:'room.cafe', board:'MENU'}               // public interior (board text)
{t:17, vo:'...', set:'highway', props:[{name:'taxi', at:[-3,0], moving:true}]}
{name:'motorcycle', at:[x,z], rider:'hero', moving:true}      // vehicles take c: palette + moving
```

Set options work as usual: `season` (summer|autumn|winter), `seed`, `time` on
the shot. `autumnPark` looks best with `season:'autumn'`. Beach/desert/island/
oasis/volcano set sand/stone footsteps where the engine supports floors.

## Backgrounds - outdoor sets (30)

- `beach` — beach (set)
- `desert` — desert (set)
- `mountain` — mountain (set)
- `lake` — lake (set)
- `riverbank` — riverbank (set)
- `canyon` — canyon (set)
- `prairie` — prairie (set)
- `orchard` — orchard (set)
- `farm` — farm (set)
- `vineyard` — vineyard (set)
- `campsite` — campsite (set)
- `island` — island (set)
- `waterfall` — waterfall (set)
- `snowfield` — snowfield (set)
- `winterVillage` — winter village (set)
- `autumnPark` — autumn park (set)
- `springGarden` — spring garden (set)
- `sunflowerField` — sunflower field (set)
- `lavenderField` — lavender field (set)
- `bambooGrove` — bamboo grove (set)
- `cherryGrove` — cherry grove (set)
- `jungle` — jungle (set)
- `savanna` — savanna (set)
- `oasis` — oasis (set)
- `coastCliff` — coast cliff (set)
- `playground` — playground (set)
- `picnicPark` — picnic park (set)
- `highland` — highland (set)
- `volcano` — volcano (set)
- `swamp` — swamp (set)

## Home - interior rooms (16)

- `bathroom` — bathroom (room)
- `dining` — dining (room)
- `kidsRoom` — kids room (room)
- `study` — study (room)
- `laundry` — laundry (room)
- `nursery` — nursery (room)
- `guestRoom` — guest room (room)
- `foyer` — foyer (room)
- `playroom` — playroom (room)
- `teenRoom` — teen room (room)
- `dressingRoom` — dressing room (room)
- `tvRoom` — tv room (room)
- `conservatory` — conservatory (room)
- `pantry` — pantry (room)
- `musicRoom` — music room (room)
- `walkInCloset` — walk in closet (room)

## Home - exterior scenes (9)

- `houseFront` — house front (set)
- `frontGarden` — front garden (set)
- `driveway` — driveway (set)
- `porch` — porch (set)
- `patio` — patio (set)
- `rooftopTerrace` — rooftop terrace (set)
- `greenhouse` — greenhouse (set)
- `treehouse` — treehouse (set)
- `poolYard` — pool yard (set)

## Car & Transport - vehicles (16)

- `taxi` — taxi (prop)
- `policeCar` — police car (prop)
- `sportsCar` — sports car (prop)
- `convertible` — convertible (prop)
- `pickupTruck` — pickup truck (prop)
- `ambulance` — ambulance (prop)
- `fireTruck` — fire truck (prop)
- `deliveryTruck` — delivery truck (prop)
- `motorcycle` — motorcycle (prop)
- `trainEngine` — train engine (prop)
- `tram` — tram (prop)
- `rowboat` — rowboat (prop)
- `sailboat` — sailboat (prop)
- `airplane` — airplane (prop)
- `helicopter` — helicopter (prop)
- `hotAirBalloon` — hot air balloon (prop)

## Car & Transport - scenes (9)

- `highway` — highway (set)
- `parking` — parking (set)
- `gasStation` — gas station (set)
- `trainStation` — train station (set)
- `harbor` — harbor (set)
- `airport` — airport (set)
- `tunnel` — tunnel (set)
- `bridge` — bridge (set)
- `busStop` — bus stop (set)

## Scenes - public interiors (12)

- `cafe` — cafe (room)
- `restaurant` — restaurant (room)
- `bakery` — bakery (room)
- `library` — library (room)
- `laboratory` — laboratory (room)
- `salon` — salon (room)
- `pharmacy` — pharmacy (room)
- `market` — market (room)
- `bookstore` — bookstore (room)
- `artStudio` — art studio (room)
- `photoStudio` — photo studio (room)
- `garage` — garage (room)

## Scenes - place sets (8)

- `villageSquare` — village square (set)
- `schoolyard` — schoolyard (set)
- `carnival` — carnival (set)
- `constructionSite` — construction site (set)
- `castleYard` — castle yard (set)
- `stage` — stage (set)
- `farmersMarket` — farmers market (set)
- `cityCenter` — city center (set)

Total: **100 assets**. QA: `projects/scenes100_test/` (vehicle contact sheet, set/room
thumbnails, engine integration shots) + `tests/scenes100_test.py`.
