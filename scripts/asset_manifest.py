#!/usr/bin/env python3
"""asset_manifest.py - autonomous script-to-visual asset planning.

For every narration sentence: understand the words, identify the visual
elements the scene needs, search the existing library (engine props/items,
project custom props, motion.js components, project assets), and classify
each element as REUSED / PROCEDURAL-CUSTOM / PROCEDURAL (motion.js) /
PROCEDURAL-GENERATED (parametric painter recipes, emitted into story.js with
--apply) / GENERATED (AI image present under art/) / GENERATED-PENDING
(prompt written to art/GENERATED_PROMPTS.md) / MISSING (reported loudly with
a fallback suggestion - never silently skipped).

Usage:
  python3 scripts/asset_manifest.py PROJECT [--apply] [--json]
Exit: 0 = nothing missing, 2 = MISSING elements remain.
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Engine library props/items (from references/engine.md - kept in sync by hand;
# project custom props are always parsed live from story.js and take priority).
ENGINE_PROPS = set('''table chair stool sofa armchair bed desk shelf door fridge stove counter tv laptop lamp plant rug box chest bucket suitcase rock log campfire sign car bus ghost portal trophy cake cage cottage cottageQ shed well treeBig tree blossom pine bush flowers grass scooter baguette broom phone letter note book cup bag key torch money ball flower gift mic clock
road yard meadow forest street void bedroom living kitchen classroom office shop attic hospital gym cellar hero man woman icecream donut burger pizzaSlice cupcake popcorn lollipop candyJar croissant pretzel waffle sandwich teapot juiceBox sodaCan espressoMachine milkBottle kettle watermelon pineapple grapes pear bananaBunch strawberry avocado sunflower mushroom cactus palmTree bamboo lotus bonsai flowerPot grassTuft pebblePile pinecone acorn vinePatch catSit dogSit bunny duckling owlPerch turtleLand snail chick butterfly ladybug beeHive fishBowl umbrella guitar wardrobe mirrorStand bathtub tableFan washingMachine vacuumCleaner ironBoard sewingMachine rockingChair coatStand shoeRack paperLantern bicycle skateboard hammer wrench handsaw drill paintRoller ladder toolbox shovel gardenRake wateringCan backpack calculator globe telescope typewriter easel magicWand crystalBall potionBottle spellBook wizardHat treasureMap fireflyJar moonLamp starLamp magicCauldron tablet gameConsole vrHeadset robotToy drone trafficLight arrowSign videoCamera beach desert mountain lake riverbank canyon prairie orchard farm vineyard campsite island waterfall snowfield winterVillage autumnPark springGarden sunflowerField lavenderField bambooGrove cherryGrove jungle savanna oasis coastCliff playground picnicPark highland volcano swamp bathroom dining kidsRoom study laundry nursery guestRoom foyer playroom teenRoom dressingRoom tvRoom conservatory pantry musicRoom walkInCloset houseFront frontGarden driveway porch patio rooftopTerrace greenhouse treehouse poolYard taxi policeCar sportsCar convertible pickupTruck ambulance fireTruck deliveryTruck motorcycle trainEngine tram rowboat sailboat airplane helicopter hotAirBalloon highway parking gasStation trainStation harbor airport tunnel bridge busStop cafe restaurant bakery library laboratory salon pharmacy market bookstore artStudio photoStudio garage villageSquare schoolyard carnival constructionSite castleYard stage farmersMarket cityCenter'''.split())

MOTION_COMPONENTS = ['bg', 'kinetic', 'counter', 'chart', 'hud', 'particles',
                     'glitchScreen', 'infographic', 'ringGauge', 'callout',
                     'transition', 'screen']

# ---- procedural painter recipes (story.js prop code, studio style helpers) ----
RECIPES = {
'octopus': """octopus:(o,t)=>{const wob=Math.sin(t*2)*6;at(0,wob*.3,Math.sin(t*1.3)*.04,()=>{
 for(let i=0;i<6;i++){const bx=-120+i*48,sw=Math.sin(t*2.2+i*1.1)*22;poly([[bx,-150],[bx-14+sw*.4,-80],[bx+sw,-8],[bx+sw+16,-8],[bx-6,-86],[bx+8,-150]],'#7d55b5','#5d3d8d');}
 if(o.helmet){const c2=ctx();c2.strokeStyle='#c9930a';c2.lineWidth=14;c2.beginPath();c2.arc(0,-235,154,Math.PI*1.03,Math.PI*1.97);c2.stroke();}
 oval(0,-235,150,135,'#8a63c9','#5d3d8d');
 oval(-52,-248,17,23,'#ffffff','#d9d3e6',0,0);oval(52,-248,17,23,'#ffffff','#d9d3e6',0,0);
 oval(-52,-243,9,13,'#160b2e','#160b2e',0,0);oval(52,-243,9,13,'#160b2e','#160b2e',0,0);
 if(o.helmet){oval(0,-235,150,135,'rgba(180,230,255,.16)','rgba(180,230,255,.16)',0,0);box(-66,-386,132,26,12,'#c9930a','#8a5a12',0,0,0);}});}""",
'glassdome': """glassdome:(o,t)=>{const c2=ctx();c2.fillStyle='rgba(150,210,245,.15)';c2.strokeStyle='#bfe9ff';c2.lineWidth=9;c2.beginPath();c2.arc(0,-40,300,Math.PI,0);c2.closePath();c2.fill();c2.stroke();
 box(-190,-120,70,120,6,'#2d4a6b','#1b2c44');box(-95,-165,60,165,6,'#35587e','#223a56');box(15,-105,66,105,6,'#2d4a6b','#1b2c44');box(105,-140,58,140,6,'#35587e','#223a56');
 for(let i=0;i<5;i++){if(Math.sin(t*3+i*1.7)>0)box(-160+i*70,-95-(i%2)*32,14,18,3,'#ffd94a','#8a7a3a',0,0,0);}
 box(-320,-46,640,46,10,'#4a5270','#232635');const bl=Math.sin(t*4)>0;oval(0,-352,16,16,bl?'#e34a3c':'#6e2018',bl?'#e34a3c':'#6e2018',0,0);line([0,-340,0,-312],7,'#8a5a12');}""",
'jellyfish': """jellyfish:(o,t)=>{const bob=Math.sin(t*1.4+(o.seed||0))*14;at(0,bob,Math.sin(t*.8)*.05,()=>{const c2=ctx();const g=c2.createLinearGradient(0,-260,0,-110);g.addColorStop(0,'rgba(255,150,220,.92)');g.addColorStop(1,'rgba(180,90,255,.75)');c2.fillStyle=g;c2.beginPath();c2.arc(0,-150,78,Math.PI,0);c2.closePath();c2.fill();oval(0,-150,78,16,'rgba(255,180,235,.5)','rgba(255,180,235,.5)',0,0);
 for(let i=0;i<5;i++){const x=-52+i*26,sw=Math.sin(t*2.4+i)*12;poly([[x-7,-148],[x-9+sw*.5,-84],[x+sw,-16],[x+sw+9,-16],[x+3,-86],[x+6,-148]],'rgba(210,140,255,.8)','rgba(160,90,220,.8)');}
 oval(-24,-186,13,20,'rgba(255,255,255,.75)','rgba(255,255,255,.75)',0,0);});}""",
'submarine': """submarine:(o,t)=>{for(let i=0;i<5;i++){const bx=-330-i*44,by=-120-Math.sin(t*2+i)*8-((t*30+i*37)%18);oval(bx,by,9,9,'rgba(200,235,255,.65)','rgba(200,235,255,.65)',0,0);}
 oval(0,-150,300,105,'#c96a2d','#9a4f1d');poly([[238,-196],[310,-150],[238,-104]],'#d97c36','#9a4f1d');
 box(-78,-262,156,112,20,'#d97c36','#9a4f1d');box(-40,-292,70,36,10,'#e08a44','#9a4f1d');
 for(let i=0;i<4;i++){const x=-150+i*92;oval(x,-158,30,30,'#bfe9ff','#7a4a24');oval(x-8,-166,9,9,'rgba(255,255,255,.8)','rgba(255,255,255,.8)',0,0);}
 poly([[-252,-228],[-318,-262],[-300,-150],[-252,-120]],'#d97c36','#9a4f1d');
 at(-322,-150,t*7,()=>{box(-8,-54,16,108,8,'#8a5a12','#65402a',0,0,0);});}""",
'ventstack': """ventstack:(o,t)=>{poly([[-72,0],[-40,-150],[-16,-235],[24,-235],[46,-150],[72,0]],'#4a3a32','#2c211c');poly([[-54,-72],[-20,-122],[32,-110],[54,-62],[30,-18]],'#5d4a3a','#3a2c22');oval(2,-240,27,12,'#ff8a30','#c95a12',0,0);
 for(let i=0;i<4;i++){const pu=((t*.35+i*.27)%1);const a2=0.7*(1-pu);oval(2+Math.sin(t+i*2)*14*pu,-258-pu*150,16+pu*32,12+pu*20,'rgba(205,212,224,'+a2+')','rgba(205,212,224,'+a2+')',0,0);}
 for(let i=0;i<3;i++)oval(-95+i*85,-15,27,13,'#3a2c22','#241a14',0,0);}""",
'pipeflow': """pipeflow:(o,t)=>{box(-160,-300,320,110,16,'#5a6c88','#39465c');oval(-160,-245,24,55,'#71859f','#39465c',0,0);oval(160,-245,24,55,'#71859f','#39465c',0,0);
 box(-300,-190,600,120,18,'#5a6c88','#39465c');oval(-300,-130,26,60,'#71859f','#39465c',0,0);oval(300,-130,26,60,'#71859f','#39465c',0,0);
 for(const fx of[-180,0,180])box(fx-14,-196,28,132,8,'#8a5a12','#65402a',0,0,0);
 box(-240,-152,480,44,10,'#0e2a3a','#081a26',0,0,0);
 for(let i=0;i<8;i++){const x=-240+((i*64+t*90)%512);box(x,-140,36,20,8,'#ffb14a','#e07f1e',0,0,0);}
 oval(150,-262,46,46,'#f4f6ff','#cfd6ee',0,0);const na=Math.sin(t*1.8)*.9;line([150,-262,150+Math.cos(-Math.PI/2+na)*31,-262+Math.sin(-Math.PI/2+na)*31],6,'#c0392b');box(131,-284,38,17,6,'#8a5a12','#65402a',0,0,0);}""",
'rocket': """rocket:(o,t)=>{const fl=1+Math.sin(t*22)*.18;poly([[-26,-120],[0,-120-78*fl],[26,-120]],'#ff8a30','#e06412');oval(0,-118,34,52,'#f4f6ff','#cfd6ee');oval(0,-150,20,26,'#bfe9ff','#7ab5d9',0,0);poly([[-30,-118],[-64,-52],[-28,-52]],'#e34a3c','#b3242c');poly([[30,-118],[64,-52],[28,-52]],'#e34a3c','#b3242c');box(-30,-66,60,16,6,'#39405a','#232635',0,0,0);}""",
'volcano': """volcano:(o,t)=>{poly([[-320,0],[-150,-300],[-58,-300],[58,-300],[150,-300],[320,0]],'#6b4a3a','#463024');oval(0,-302,62,17,'#ff8a30','#c95a12',0,0);for(let i=0;i<3;i++){const pu=((t*.3+i*.33)%1);oval(Math.sin(t+i*3)*26*pu,-320-pu*130,20+pu*36,14+pu*22,'rgba(190,196,210,'+(0.65*(1-pu))+')','rgba(190,196,210,'+(0.65*(1-pu))+')',0,0);}for(let i=0;i<6;i++){const ly=-280+i*46;box(-40+Math.sin(i*7)*16,ly,26,12,5,'#ff8a30','#c95a12',0,0,0);}}""",
}

# concept lexicon: keyword regex -> (element label, method, detail)
# method: reuse-list | mg:<component> | recipe:<id> | generated:<promptkey>
LEXICON = [
 (r'\b(money|dollars?|balance|winnings?|payout|jackpot|\$\d)', 'money counter', 'reuse', ['balcard', 'counter', 'money']),
 (r'\b(chart|graph|growth|percent(age)?|statistic|data|market)\b', 'data chart', 'mg:chart', []),
 (r'\b(casino|slot machine|slots)\b', 'slot machines', 'reuse', ['slotui', 'slotsrow']),
 (r'\b(phone|screenshot|comment|post(ed)?|internet|notification)\b', 'phone / comments screen', 'reuse', ['commentfeed', 'phoneui', 'notifstack', 'phone']),
 (r'\b(screen|interface|system|glitch|inconsistency)\b', 'tech screen / glitch UI', 'reuse', ['glitchui', 'gameui', 'tv']),
 (r'\b(account|review|banned|ban)\b', 'account review / ban graphic', 'reuse', ['reviewui', 'ban']),
 (r'\b(vip|private table|special treatment)\b', 'VIP treatment visuals', 'reuse', ['vipcard', 'trophy', 'doorway']),
 (r'\b(drinks?|cocktail)\b', 'drink glass', 'reuse', ['drinkglass', 'cup']),
 (r'\b(roulette|table games?)\b', 'gaming table', 'reuse', ['roulette', 'table']),
 (r'\b(camera|surveillance|security)\b', 'security cameras', 'reuse', ['camsec']),
 (r'\b(map|location|route|journey|travels?)\b', 'map + route callout', 'mg:callout', []),
 (r'\b(timeline|history|years?|journey through)\b', 'timeline infographic', 'mg:infographic', []),
 (r'\b(octopus)\b', 'octopus character', 'recipe:octopus', []),
 (r'\b(helmet)\b', 'diving helmet (octopus variant)', 'recipe:octopus', []),
 (r'\b(glass dome|dome)\b', 'glass dome habitat', 'recipe:glassdome', []),
 (r'\b(jellyfish)\b', 'jellyfish lamps', 'recipe:jellyfish', []),
 (r'\b(submarine|tram)\b', 'submarine tram', 'recipe:submarine', []),
 (r'\b(vent|black smoker|smokers?)\b', 'hydrothermal vent stack', 'recipe:ventstack', []),
 (r'\b(pipes?|boiling water|thermal)\b', 'thermal pipe with flow + gauge', 'recipe:pipeflow', []),
 (r'\b(bubbles?)\b', 'rising bubbles', 'mg:particles', []),
 (r'\b(pressure|beacon|alarm)\b', 'pressure HUD readouts', 'mg:hud', []),
 (r'\b(rocket|spaceship|launch)\b', 'rocket', 'recipe:rocket', []),
 (r'\b(volcano|eruption|lava)\b', 'volcano', 'recipe:volcano', []),
 (r'\b(deep sea|underwater|ocean|beneath the waves|below the surface)\b', 'deep-sea backdrop', 'generated:deepsea', []),
 (r'\b(colony|station|city)\b', 'habitat backdrop', 'generated:deepsea', []),
# ASSETS100 lexicon entries (generated names - keep in sync with engine/props.js)
 (r'\b(ice\s?cream|sundae)\b', 'icecream', 'reuse', ['icecream']),
 (r'\b(donut|doughnut)\b', 'donut', 'reuse', ['donut']),
 (r'\b(burger|hamburger)\b', 'burger', 'reuse', ['burger']),
 (r'\b(pizza)\b', 'pizza slice', 'reuse', ['pizzaSlice']),
 (r'\b(cupcake|muffin)\b', 'cupcake', 'reuse', ['cupcake']),
 (r'\b(popcorn)\b', 'popcorn', 'reuse', ['popcorn']),
 (r'\b(lollipop|candy stick)\b', 'lollipop', 'reuse', ['lollipop']),
 (r'\b(candy jar)\b', 'candy jar', 'reuse', ['candyJar']),
 (r'\b(croissant)\b', 'croissant', 'reuse', ['croissant']),
 (r'\b(pretzel)\b', 'pretzel', 'reuse', ['pretzel']),
 (r'\b(waffle)\b', 'waffle', 'reuse', ['waffle']),
 (r'\b(sandwich)\b', 'sandwich', 'reuse', ['sandwich']),
 (r'\b(teapot|tea pot)\b', 'teapot', 'reuse', ['teapot']),
 (r'\b(juice box|juice carton)\b', 'juice box', 'reuse', ['juiceBox']),
 (r'\b(soda can|cola can)\b', 'soda can', 'reuse', ['sodaCan']),
 (r'\b(espresso|coffee machine)\b', 'espresso machine', 'reuse', ['espressoMachine']),
 (r'\b(milk bottle)\b', 'milk bottle', 'reuse', ['milkBottle']),
 (r'\b(kettle)\b', 'kettle', 'reuse', ['kettle']),
 (r'\b(watermelon|melon slice)\b', 'watermelon', 'reuse', ['watermelon']),
 (r'\b(pineapple)\b', 'pineapple', 'reuse', ['pineapple']),
 (r'\b(grapes|grape bunch)\b', 'grapes', 'reuse', ['grapes']),
 (r'\b(pear)\b', 'pear', 'reuse', ['pear']),
 (r'\b(banana)\b', 'banana bunch', 'reuse', ['bananaBunch']),
 (r'\b(strawberry|strawberries)\b', 'strawberry', 'reuse', ['strawberry']),
 (r'\b(avocado)\b', 'avocado', 'reuse', ['avocado']),
 (r'\b(sunflower)\b', 'sunflower', 'reuse', ['sunflower']),
 (r'\b(mushroom|toadstool)\b', 'mushroom', 'reuse', ['mushroom']),
 (r'\b(cactus)\b', 'cactus', 'reuse', ['cactus']),
 (r'\b(palm tree)\b', 'palm tree', 'reuse', ['palmTree']),
 (r'\b(bamboo)\b', 'bamboo', 'reuse', ['bamboo']),
 (r'\b(lotus)\b', 'lotus', 'reuse', ['lotus']),
 (r'\b(bonsai)\b', 'bonsai', 'reuse', ['bonsai']),
 (r'\b(flower pot|potted plant)\b', 'flower pot', 'reuse', ['flowerPot']),
 (r'\b(grass tuft)\b', 'grass tuft', 'reuse', ['grassTuft']),
 (r'\b(pebbles|pile of stones)\b', 'pebble pile', 'reuse', ['pebblePile']),
 (r'\b(pinecone|pine cone)\b', 'pinecone', 'reuse', ['pinecone']),
 (r'\b(acorn)\b', 'acorn', 'reuse', ['acorn']),
 (r'\b(vine|grapevine)\b', 'vine patch', 'reuse', ['vinePatch']),
 (r'\b(cat|kitten)\b', 'cat sit', 'reuse', ['catSit']),
 (r'\b(dog|puppy)\b', 'dog sit', 'reuse', ['dogSit']),
 (r'\b(bunny|rabbit)\b', 'bunny', 'reuse', ['bunny']),
 (r'\b(duckling|baby duck)\b', 'duckling', 'reuse', ['duckling']),
 (r'\b(owl)\b', 'owl perch', 'reuse', ['owlPerch']),
 (r'\b(tortoise|land turtle)\b', 'turtle land', 'reuse', ['turtleLand']),
 (r'\b(snail)\b', 'snail', 'reuse', ['snail']),
 (r'\b(chick|baby chicken)\b', 'chick', 'reuse', ['chick']),
 (r'\b(butterfly)\b', 'butterfly', 'reuse', ['butterfly']),
 (r'\b(ladybug|ladybird)\b', 'ladybug', 'reuse', ['ladybug']),
 (r'\b(beehive|bee hive)\b', 'bee hive', 'reuse', ['beeHive']),
 (r'\b(fishbowl|goldfish)\b', 'fish bowl', 'reuse', ['fishBowl']),
 (r'\b(umbrella)\b', 'umbrella', 'reuse', ['umbrella']),
 (r'\b(guitar)\b', 'guitar', 'reuse', ['guitar']),
 (r'\b(wardrobe|cupboard)\b', 'wardrobe', 'reuse', ['wardrobe']),
 (r'\b(standing mirror|full-length mirror)\b', 'mirror stand', 'reuse', ['mirrorStand']),
 (r'\b(bathtub|bath tub)\b', 'bathtub', 'reuse', ['bathtub']),
 (r'\b(table fan|desk fan)\b', 'table fan', 'reuse', ['tableFan']),
 (r'\b(washing machine)\b', 'washing machine', 'reuse', ['washingMachine']),
 (r'\b(vacuum cleaner|vacuum)\b', 'vacuum cleaner', 'reuse', ['vacuumCleaner']),
 (r'\b(ironing board)\b', 'iron board', 'reuse', ['ironBoard']),
 (r'\b(sewing machine)\b', 'sewing machine', 'reuse', ['sewingMachine']),
 (r'\b(rocking chair)\b', 'rocking chair', 'reuse', ['rockingChair']),
 (r'\b(coat stand|hat stand)\b', 'coat stand', 'reuse', ['coatStand']),
 (r'\b(shoe rack)\b', 'shoe rack', 'reuse', ['shoeRack']),
 (r'\b(paper lantern|lantern)\b', 'paper lantern', 'reuse', ['paperLantern']),
 (r'\b(bicycle|bike|cycle)\b', 'bicycle', 'reuse', ['bicycle']),
 (r'\b(skateboard)\b', 'skateboard', 'reuse', ['skateboard']),
 (r'\b(hammer)\b', 'hammer', 'reuse', ['hammer']),
 (r'\b(wrench|spanner)\b', 'wrench', 'reuse', ['wrench']),
 (r'\b(handsaw|\bsaw\b)\b', 'handsaw', 'reuse', ['handsaw']),
 (r'\b(drill|power drill)\b', 'drill', 'reuse', ['drill']),
 (r'\b(paint roller)\b', 'paint roller', 'reuse', ['paintRoller']),
 (r'\b(ladder)\b', 'ladder', 'reuse', ['ladder']),
 (r'\b(toolbox|tool box)\b', 'toolbox', 'reuse', ['toolbox']),
 (r'\b(shovel|spade)\b', 'shovel', 'reuse', ['shovel']),
 (r'\b(garden rake|\brake\b)\b', 'garden rake', 'reuse', ['gardenRake']),
 (r'\b(watering can)\b', 'watering can', 'reuse', ['wateringCan']),
 (r'\b(backpack|school bag|rucksack)\b', 'backpack', 'reuse', ['backpack']),
 (r'\b(calculator)\b', 'calculator', 'reuse', ['calculator']),
 (r'\b(globe|world globe)\b', 'globe', 'reuse', ['globe']),
 (r'\b(telescope)\b', 'telescope', 'reuse', ['telescope']),
 (r'\b(typewriter)\b', 'typewriter', 'reuse', ['typewriter']),
 (r'\b(easel)\b', 'easel', 'reuse', ['easel']),
 (r'\b(magic wand|\bwand\b)\b', 'magic wand', 'reuse', ['magicWand']),
 (r'\b(crystal ball)\b', 'crystal ball', 'reuse', ['crystalBall']),
 (r'\b(potion|magic bottle|flask)\b', 'potion bottle', 'reuse', ['potionBottle']),
 (r'\b(spell ?book|magic book)\b', 'spell book', 'reuse', ['spellBook']),
 (r'\b(wizard hat|witch hat|pointy hat)\b', 'wizard hat', 'reuse', ['wizardHat']),
 (r'\b(treasure map)\b', 'treasure map', 'reuse', ['treasureMap']),
 (r'\b(fireflies|firefly jar)\b', 'firefly jar', 'reuse', ['fireflyJar']),
 (r'\b(moon lamp|crescent lamp)\b', 'moon lamp', 'reuse', ['moonLamp']),
 (r'\b(star lamp)\b', 'star lamp', 'reuse', ['starLamp']),
 (r'\b(cauldron)\b', 'magic cauldron', 'reuse', ['magicCauldron']),
 (r'\b(\btablet\b|ipad)\b', 'tablet', 'reuse', ['tablet']),
 (r'\b(game console|controller|gamepad|joystick)\b', 'game console', 'reuse', ['gameConsole']),
 (r'\b(vr headset|virtual reality|vr goggles)\b', 'vr headset', 'reuse', ['vrHeadset']),
 (r'\b(robot toy|toy robot)\b', 'robot toy', 'reuse', ['robotToy']),
 (r'\b(drone)\b', 'drone', 'reuse', ['drone']),
 (r'\b(traffic light|signal light)\b', 'traffic light', 'reuse', ['trafficLight']),
 (r'\b(arrow sign|direction sign)\b', 'arrow sign', 'reuse', ['arrowSign']),
 (r'\b(video camera|camcorder)\b', 'video camera', 'reuse', ['videoCamera']),
# SCENES100 lexicon entries (backgrounds/home/car/scenes - keep in sync with engine/world.js + engine/props.js)
 (r'\b(beach|seaside|shoreline)\b', 'beach', 'reuse', ['beach']),
 (r'\b(desert|sand dunes)\b', 'desert', 'reuse', ['desert']),
 (r'\b(mountain|mountainside)\b', 'mountain', 'reuse', ['mountain']),
 (r'\b(\blake\b)\b', 'lake', 'reuse', ['lake']),
 (r'\b(riverbank|river bank|riverside)\b', 'riverbank', 'reuse', ['riverbank']),
 (r'\b(canyon|gorge)\b', 'canyon', 'reuse', ['canyon']),
 (r'\b(prairie|grassland plains)\b', 'prairie', 'reuse', ['prairie']),
 (r'\b(orchard|apple trees)\b', 'orchard', 'reuse', ['orchard']),
 (r'\b(\bfarm\b|farmland|barn)\b', 'farm', 'reuse', ['farm']),
 (r'\b(vineyard|grape vines)\b', 'vineyard', 'reuse', ['vineyard']),
 (r'\b(campsite|camping)\b', 'campsite', 'reuse', ['campsite']),
 (r'\b(\bisland\b)\b', 'island', 'reuse', ['island']),
 (r'\b(waterfall)\b', 'waterfall', 'reuse', ['waterfall']),
 (r'\b(snowfield|snowy field)\b', 'snowfield', 'reuse', ['snowfield']),
 (r'\b(winter village|snowy village)\b', 'winter village', 'reuse', ['winterVillage']),
 (r'\b(autumn park|fall park)\b', 'autumn park', 'reuse', ['autumnPark']),
 (r'\b(spring garden|flower garden)\b', 'spring garden', 'reuse', ['springGarden']),
 (r'\b(sunflower field)\b', 'sunflower field', 'reuse', ['sunflowerField']),
 (r'\b(lavender field)\b', 'lavender field', 'reuse', ['lavenderField']),
 (r'\b(bamboo grove|bamboo forest)\b', 'bamboo grove', 'reuse', ['bambooGrove']),
 (r'\b(cherry grove|cherry blossom trees)\b', 'cherry grove', 'reuse', ['cherryGrove']),
 (r'\b(\bjungle\b)\b', 'jungle', 'reuse', ['jungle']),
 (r'\b(savanna|savannah)\b', 'savanna', 'reuse', ['savanna']),
 (r'\b(oasis)\b', 'oasis', 'reuse', ['oasis']),
 (r'\b(cliff|cliffs|seaside cliff)\b', 'coast cliff', 'reuse', ['coastCliff']),
 (r'\b(playground|park swings)\b', 'playground', 'reuse', ['playground']),
 (r'\b(picnic park|picnic lawn)\b', 'picnic park', 'reuse', ['picnicPark']),
 (r'\b(highland|highlands)\b', 'highland', 'reuse', ['highland']),
 (r'\b(volcano)\b', 'volcano', 'reuse', ['volcano']),
 (r'\b(swamp|marsh)\b', 'swamp', 'reuse', ['swamp']),
 (r'\b(bathroom|bathtub room)\b', 'bathroom', 'reuse', ['bathroom']),
 (r'\b(dining room|dining)\b', 'dining', 'reuse', ['dining']),
 (r'\b(kids\'? room|children\'?s room|kid\'?s bedroom)\b', 'kids room', 'reuse', ['kidsRoom']),
 (r'\b(\bstudy\b|home office|desk room)\b', 'study', 'reuse', ['study']),
 (r'\b(laundry room|washing room)\b', 'laundry', 'reuse', ['laundry']),
 (r'\b(nursery|baby room)\b', 'nursery', 'reuse', ['nursery']),
 (r'\b(guest room|guest bedroom)\b', 'guest room', 'reuse', ['guestRoom']),
 (r'\b(foyer|entrance hall|hallway)\b', 'foyer', 'reuse', ['foyer']),
 (r'\b(playroom|toy room)\b', 'playroom', 'reuse', ['playroom']),
 (r'\b(teen\'?s room|teen bedroom)\b', 'teen room', 'reuse', ['teenRoom']),
 (r'\b(dressing room|walk-in wardrobe)\b', 'dressing room', 'reuse', ['dressingRoom']),
 (r'\b(tv room|television room|living room tv)\b', 'tv room', 'reuse', ['tvRoom']),
 (r'\b(conservatory|sunroom|greenhouse room)\b', 'conservatory', 'reuse', ['conservatory']),
 (r'\b(pantry)\b', 'pantry', 'reuse', ['pantry']),
 (r'\b(music room|practice room)\b', 'music room', 'reuse', ['musicRoom']),
 (r'\b(walk-in closet|wardrobe room)\b', 'walk in closet', 'reuse', ['walkInCloset']),
 (r'\b(house front|front of (the )?house|house exterior)\b', 'house front', 'reuse', ['houseFront']),
 (r'\b(front garden)\b', 'front garden', 'reuse', ['frontGarden']),
 (r'\b(driveway)\b', 'driveway', 'reuse', ['driveway']),
 (r'\b(\bporch\b|veranda)\b', 'porch', 'reuse', ['porch']),
 (r'\b(patio)\b', 'patio', 'reuse', ['patio']),
 (r'\b(rooftop terrace|roof terrace)\b', 'rooftop terrace', 'reuse', ['rooftopTerrace']),
 (r'\b(greenhouse)\b', 'greenhouse', 'reuse', ['greenhouse']),
 (r'\b(treehouse|tree house)\b', 'treehouse', 'reuse', ['treehouse']),
 (r'\b(pool yard|swimming pool|poolside)\b', 'pool yard', 'reuse', ['poolYard']),
 (r'\b(\btaxi\b|cab ride)\b', 'taxi', 'reuse', ['taxi']),
 (r'\b(police car|patrol car)\b', 'police car', 'reuse', ['policeCar']),
 (r'\b(sports car|racing car)\b', 'sports car', 'reuse', ['sportsCar']),
 (r'\b(convertible)\b', 'convertible', 'reuse', ['convertible']),
 (r'\b(pickup truck|pickup)\b', 'pickup truck', 'reuse', ['pickupTruck']),
 (r'\b(ambulance)\b', 'ambulance', 'reuse', ['ambulance']),
 (r'\b(fire truck|fire engine|firetruck)\b', 'fire truck', 'reuse', ['fireTruck']),
 (r'\b(delivery truck|delivery van)\b', 'delivery truck', 'reuse', ['deliveryTruck']),
 (r'\b(motorcycle|motorbike)\b', 'motorcycle', 'reuse', ['motorcycle']),
 (r'\b(train engine|locomotive|steam train)\b', 'train engine', 'reuse', ['trainEngine']),
 (r'\b(\btram\b|streetcar)\b', 'tram', 'reuse', ['tram']),
 (r'\b(rowboat|rowing boat)\b', 'rowboat', 'reuse', ['rowboat']),
 (r'\b(sailboat|yacht)\b', 'sailboat', 'reuse', ['sailboat']),
 (r'\b(airplane|aeroplane|plane take|jumbo jet)\b', 'airplane', 'reuse', ['airplane']),
 (r'\b(helicopter|chopper)\b', 'helicopter', 'reuse', ['helicopter']),
 (r'\b(hot air balloon)\b', 'hot air balloon', 'reuse', ['hotAirBalloon']),
 (r'\b(highway|motorway|expressway)\b', 'highway', 'reuse', ['highway']),
 (r'\b(parking lot|car park|parked cars)\b', 'parking', 'reuse', ['parking']),
 (r'\b(gas station|petrol station|fuel station)\b', 'gas station', 'reuse', ['gasStation']),
 (r'\b(train station|railway station)\b', 'train station', 'reuse', ['trainStation']),
 (r'\b(harbor|harbour|port dock)\b', 'harbor', 'reuse', ['harbor']),
 (r'\b(\bairport\b|runway)\b', 'airport', 'reuse', ['airport']),
 (r'\b(\btunnel\b)\b', 'tunnel', 'reuse', ['tunnel']),
 (r'\b(\bbridge\b)\b', 'bridge', 'reuse', ['bridge']),
 (r'\b(bus stop|bus shelter)\b', 'bus stop', 'reuse', ['busStop']),
 (r'\b(\bcafe\b|café|coffee shop)\b', 'cafe', 'reuse', ['cafe']),
 (r'\b(restaurant|dining hall)\b', 'restaurant', 'reuse', ['restaurant']),
 (r'\b(bakery|bake shop)\b', 'bakery', 'reuse', ['bakery']),
 (r'\b(\blibrary\b)\b', 'library', 'reuse', ['library']),
 (r'\b(laboratory|\blab\b)\b', 'laboratory', 'reuse', ['laboratory']),
 (r'\b(salon|hair salon|barber)\b', 'salon', 'reuse', ['salon']),
 (r'\b(pharmacy|chemist)\b', 'pharmacy', 'reuse', ['pharmacy']),
 (r'\b(\bmarket\b|marketplace)\b', 'market', 'reuse', ['market']),
 (r'\b(bookstore|bookshop|book store)\b', 'bookstore', 'reuse', ['bookstore']),
 (r'\b(art studio|artist studio|painting studio)\b', 'art studio', 'reuse', ['artStudio']),
 (r'\b(photo studio|photography studio)\b', 'photo studio', 'reuse', ['photoStudio']),
 (r'\b(\bgarage\b)\b', 'garage', 'reuse', ['garage']),
 (r'\b(village square|town square)\b', 'village square', 'reuse', ['villageSquare']),
 (r'\b(schoolyard|school yard|school playground)\b', 'schoolyard', 'reuse', ['schoolyard']),
 (r'\b(carnival|funfair|fairground)\b', 'carnival', 'reuse', ['carnival']),
 (r'\b(construction site|building site)\b', 'construction site', 'reuse', ['constructionSite']),
 (r'\b(castle yard|castle courtyard|castle)\b', 'castle yard', 'reuse', ['castleYard']),
 (r'\b(\bstage\b|concert stage)\b', 'stage', 'reuse', ['stage']),
 (r'\b(farmers? market)\b', 'farmers market', 'reuse', ['farmersMarket']),
 (r'\b(city center|city centre|downtown)\b', 'city center', 'reuse', ['cityCenter']),
]
GENERATED_PROMPTS = {
 'deepsea': '2D cartoon deep-sea hydrothermal vent landscape background for a story animation: dark teal water, rocky black-smoker chimneys with small bubble trails, purple coral clusters, soft light rays from above, thick outlines, flat cel shading, no characters, no text, wide 16:9 composition',
}


def project_custom_props(story_path):
    if not os.path.exists(story_path):
        return []
    s = open(story_path).read()
    i = s.find('export const props=')
    seg = s[i:] if i >= 0 else s
    j = seg.find('export const cast')
    if j > 0:
        seg = seg[:j]
    j = seg.find('export default')
    if j > 0:
        seg = seg[:j]
    return re.findall(r'(?m)^\s*(\w+)\s*:\s*(?:\(|o\s*=>)', seg)


def library_index(project):
    customs = project_custom_props(os.path.join(project, 'story.js'))
    sfx = [os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, 'sfx')) if f.endswith('.ogg')] \
        if os.path.isdir(os.path.join(ROOT, 'sfx')) else []
    assets = [os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, 'assets'))] \
        if os.path.isdir(os.path.join(ROOT, 'assets')) else []
    art = []
    ad = os.path.join(project, 'art')
    if os.path.isdir(ad):
        art = [f for f in os.listdir(ad) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
    return {'custom': customs, 'engine': ENGINE_PROPS, 'sfx': sfx, 'assets': assets, 'art': art}


def sentences_of(project):
    vj = os.path.join(project, 'voice.json')
    if os.path.exists(vj):
        try:
            v = json.load(open(vj))
            sents = [(float(a), float(b), t) for a, b, t in v.get('sentences', [])]
            if sents:
                return sents
        except Exception:
            pass
    txt = open(os.path.join(project, 'script.txt')).read()
    parts = [p.strip() for p in re.split(r'(?<=[.!?])\s+', txt.replace('\n', ' ')) if p.strip()]
    return [(0, 0, p) for p in parts]


def classify(lib, method, candidates):
    if method == 'reuse':
        for c in candidates:
            if c in lib['custom']:
                return 'PROCEDURAL-CUSTOM', f'project prop `{c}` (procedurally drawn in story.js)'
        for c in candidates:
            if c in lib['engine'] or c in lib['assets'] or c in lib['sfx']:
                return 'REUSED', f'library asset `{c}`'
        return 'MISSING', 'no library/custom prop found; fallback: draw procedurally (see references/engine.md "New things")'
    if method.startswith('mg:'):
        comp = method[3:]
        if comp in MOTION_COMPONENTS:
            return 'PROCEDURAL', f'motion.js component `{comp}` (engine/motion.js)'
        return 'MISSING', f'motion component `{comp}` not found'
    if method.startswith('recipe:'):
        rid = method[7:]
        if rid in lib['custom']:
            return 'PROCEDURAL-CUSTOM', f'project prop `{rid}` (procedurally drawn in story.js)'
        if rid in RECIPES:
            return 'PROCEDURAL-GENERATED', f'parametric recipe `{rid}` (emitted with --apply)'
        return 'MISSING', f'no recipe for `{rid}`'
    if method.startswith('generated:'):
        key = method.split(':', 1)[1]
        hits = [f for f in lib['art'] if key.lower() in f.lower() or 'deepsea' in f.lower()]
        if hits:
            return 'GENERATED', f'AI-generated image `art/{hits[0]}`'
        return 'GENERATED-PENDING', 'prompt in art/GENERATED_PROMPTS.md; fallback: procedural gradient backdrop'
    return 'MISSING', 'unknown method'


def apply_recipes(project, needed_recipes):
    story = os.path.join(project, 'story.js')
    s = open(story).read()
    have = set(project_custom_props(story))
    todo = [r for r in needed_recipes if r not in have and r in RECIPES]
    if not todo:
        return []
    anchor = s.find('export const props={')
    assert anchor >= 0, 'story.js has no export const props block'
    seg_end = s.find('\nexport default', anchor)
    seg_end2 = s.find('\nexport const cast', anchor)
    ends = [e for e in (seg_end, seg_end2) if e > 0]
    end = min(ends) if ends else len(s)
    close = s.rfind('};', anchor, end)
    assert close > anchor, 'could not locate props block close'
    bak = story + '.bak-manifest'
    if not os.path.exists(bak):
        open(bak, 'w').write(s)
    insertion = ''.join(RECIPES[r] + ',\n' for r in todo)
    # ensure the previous last entry ends with a comma
    before = s[:close].rstrip()
    sep = '' if before.endswith((',', '{')) else ','
    s2 = s[:close] + sep + '\n' + insertion + s[close:]
    open(story, 'w').write(s2)
    return todo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--apply', action='store_true', help='emit generated prop painters into story.js (with .bak-manifest backup)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    P = a.project
    lib = library_index(P)
    # motion components actually present in engine/motion.js
    mj = os.path.join(ROOT, 'engine', 'motion.js')
    if os.path.exists(mj):
        mm = re.search(r'const COMPONENTS = \{([^}]*)\}', open(mj).read(), re.S)
        if mm:
            present = re.findall(r'(\w+)\s*(?:,|:)', mm.group(1))
            globals()['MOTION_COMPONENTS'] = [x for x in present if x in MOTION_COMPONENTS] or MOTION_COMPONENTS
    sents = sentences_of(P)
    scenes, recipes_needed, missing = [], [], 0
    for idx, (t0, t1, text) in enumerate(sents):
        elems = []
        seen = set()
        for rx, label, method, cands in LEXICON:
            if re.search(rx, text, re.I) and label not in seen:
                seen.add(label)
                status, detail = classify(lib, method, cands)
                if status == 'PROCEDURAL-GENERATED':
                    recipes_needed.append(method[7:])
                if status == 'MISSING':
                    missing += 1
                elems.append({'element': label, 'status': status, 'detail': detail, 'method': method})
        scenes.append({'scene': idx + 1, 't0': round(t0, 2), 't1': round(t1, 2), 'text': text, 'elements': elems})
    applied = apply_recipes(P, sorted(set(recipes_needed))) if a.apply else []
    if applied:  # statuses change: rerun classification quickly for applied recipes
        lib = library_index(P)
        for sc in scenes:
            for e in sc['elements']:
                if e['method'].startswith('recipe:'):
                    e['status'], e['detail'] = classify(lib, e['method'], [])
    # generated prompts file for pending items
    pending = sorted({e['method'].split(':')[1] for sc in scenes for e in sc['elements'] if e['status'] == 'GENERATED-PENDING'})
    if pending:
        ad = os.path.join(P, 'art'); os.makedirs(ad, exist_ok=True)
        with open(os.path.join(ad, 'GENERATED_PROMPTS.md'), 'w') as f:
            f.write('# Generated-image prompts (provider queue)\n\n')
            for k in pending:
                f.write(f'## {k}\n\n{GENERATED_PROMPTS.get(k, k)}\n\n')
    counts = {}
    for sc in scenes:
        for e in sc['elements']:
            counts[e['status']] = counts.get(e['status'], 0) + 1
    report = {'project': P, 'counts': counts, 'applied_recipes': applied,
              'library': {'custom_props': lib['custom'], 'art': lib['art'],
                          'motion_components': MOTION_COMPONENTS},
              'scenes': scenes}
    md = [f'# Asset manifest - {os.path.basename(P.rstrip("/"))}', '',
          f"Sentences/scenes analysed: {len(scenes)} · element classifications: {counts}" +
          (f" · recipes applied this run: {applied}" if applied else ''), '',
          'Statuses: REUSED (library) · PROCEDURAL-CUSTOM (drawn in this project\'s story.js) · '
          'PROCEDURAL (motion.js component) · PROCEDURAL-GENERATED (parametric recipe) · '
          'GENERATED (AI image in art/) · GENERATED-PENDING (prompt queued, fallback in use) · MISSING (reported, not skipped).', '']
    for sc in scenes:
        md.append(f"## Scene {sc['scene']} ({sc['t0']:.2f}-{sc['t1']:.2f}s) — {sc['text']}")
        if not sc['elements']:
            md.append('- (no specific visual elements detected - director\'s discretion)')
        for e in sc['elements']:
            md.append(f"- **{e['element']}** — `{e['status']}` — {e['detail']}")
        md.append('')
    md.append('## Library searched')
    md.append(f"- project custom props ({len(lib['custom'])}): {', '.join(lib['custom']) or '(none)'}")
    md.append(f"- engine props/items: {len(ENGINE_PROPS)} names · sfx library: {len(lib['sfx'])} sounds · artwork files: {len(lib['assets'])}")
    md.append(f"- motion.js components: {', '.join(MOTION_COMPONENTS)}")
    md.append(f"- generated art in art/: {', '.join(lib['art']) or '(none)'}")
    open(os.path.join(P, 'ASSET_MANIFEST.md'), 'w').write('\n'.join(md) + '\n')
    json.dump(report, open(os.path.join(P, 'ASSET_MANIFEST.json'), 'w'), indent=1, ensure_ascii=False)
    print(f"manifest: {len(scenes)} scenes, classifications {counts}" + (f", applied {applied}" if applied else ''))
    if missing:
        print(f'MISSING elements: {missing} (see ASSET_MANIFEST.md)', file=sys.stderr)
    if a.json:
        print(json.dumps(report, ensure_ascii=False)[:400])
    sys.exit(2 if missing else 0)


if __name__ == '__main__':
    main()
