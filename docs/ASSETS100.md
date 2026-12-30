# ASSETS100 - 100 extra engine props

New library props appended to `engine/props.js` (marked `ASSETS100` block),
drawn with the same rig helpers, palette system and cel style as the built-ins.
Usable in any film exactly like a built-in prop:

```js
{name:'icecream', at:[x,z], scale:1, c:'pink'}   // c = optional PAL palette override
```

They are registered in `scripts/asset_manifest.py` (`ENGINE_PROPS` + lexicon),
so sentences mentioning them classify as REUSED in the asset manifest.

## Food & Drink (25)

- `icecream` — icecream
- `donut` — donut
- `burger` — burger
- `pizzaSlice` — pizza slice
- `cupcake` — cupcake
- `popcorn` — popcorn
- `lollipop` — lollipop
- `candyJar` — candy jar
- `croissant` — croissant
- `pretzel` — pretzel
- `waffle` — waffle
- `sandwich` — sandwich
- `teapot` — teapot
- `juiceBox` — juice box
- `sodaCan` — soda can
- `espressoMachine` — espresso machine
- `milkBottle` — milk bottle
- `kettle` — kettle
- `watermelon` — watermelon
- `pineapple` — pineapple
- `grapes` — grapes
- `pear` — pear
- `bananaBunch` — banana bunch
- `strawberry` — strawberry
- `avocado` — avocado

## Plants (13)

- `sunflower` — sunflower
- `mushroom` — mushroom
- `cactus` — cactus
- `palmTree` — palm tree
- `bamboo` — bamboo
- `lotus` — lotus
- `bonsai` — bonsai
- `flowerPot` — flower pot
- `grassTuft` — grass tuft
- `pebblePile` — pebble pile
- `pinecone` — pinecone
- `acorn` — acorn
- `vinePatch` — vine patch

## Animals (12)

- `catSit` — cat sit
- `dogSit` — dog sit
- `bunny` — bunny
- `duckling` — duckling
- `owlPerch` — owl perch
- `turtleLand` — turtle land
- `snail` — snail
- `chick` — chick
- `butterfly` — butterfly
- `ladybug` — ladybug
- `beeHive` — bee hive
- `fishBowl` — fish bowl

## Home & Leisure (16)

- `umbrella` — umbrella
- `guitar` — guitar
- `wardrobe` — wardrobe
- `mirrorStand` — mirror stand
- `bathtub` — bathtub
- `tableFan` — table fan
- `washingMachine` — washing machine
- `vacuumCleaner` — vacuum cleaner
- `ironBoard` — iron board
- `sewingMachine` — sewing machine
- `rockingChair` — rocking chair
- `coatStand` — coat stand
- `shoeRack` — shoe rack
- `paperLantern` — paper lantern
- `bicycle` — bicycle
- `skateboard` — skateboard
## Tools, Work & School (16)

- `hammer` — hammer
- `wrench` — wrench
- `handsaw` — handsaw
- `drill` — drill
- `paintRoller` — paint roller
- `ladder` — ladder
- `toolbox` — toolbox
- `shovel` — shovel
- `gardenRake` — garden rake
- `wateringCan` — watering can
- `backpack` — backpack
- `calculator` — calculator
- `globe` — globe
- `telescope` — telescope
- `typewriter` — typewriter
- `easel` — easel

## Fantasy & Magic (10)

- `magicWand` — magic wand
- `crystalBall` — crystal ball
- `potionBottle` — potion bottle
- `spellBook` — spell book
- `wizardHat` — wizard hat
- `treasureMap` — treasure map
- `fireflyJar` — firefly jar
- `moonLamp` — moon lamp
- `starLamp` — star lamp
- `magicCauldron` — magic cauldron

## Tech & Signs (8)

- `tablet` — tablet
- `gameConsole` — game console
- `vrHeadset` — vr headset
- `robotToy` — robot toy
- `drone` — drone
- `trafficLight` — traffic light
- `arrowSign` — arrow sign
- `videoCamera` — video camera

Total: **100 assets**. QA: `projects/assets100_test/` contact sheets + `tests/assets100_test.py`.
