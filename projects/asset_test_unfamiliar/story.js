// Asset-generation test: completely unfamiliar subjects (deep-sea vent colony).
// Props octopus/glassdome/jellyfish/submarine/ventstack/pipeflow do NOT exist yet -
// they are generated into this file by scripts/asset_manifest.py --apply (recipes).
import{oval,line,box,poly,cel,at,ctx}from'/engine/rig.js';
import{txt}from'/engine/props.js';
import'/engine/motion.js';
const MG=window.MG;
const DEEP=new Image();DEEP.src='/project/art/deepsea.jpg';
export const props={
 deepbg:(o,t)=>{const c=ctx(),W=c.canvas.width,H=c.canvas.height;c.save();c.setTransform(1,0,0,1,0,0);
  if(DEEP.complete&&DEEP.naturalWidth){const s=Math.max(W/DEEP.naturalWidth,H/DEEP.naturalHeight);c.drawImage(DEEP,(W-DEEP.naturalWidth*s)/2,(H-DEEP.naturalHeight*s)/2,DEEP.naturalWidth*s,DEEP.naturalHeight*s);}
  else{const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0d3a4a');g.addColorStop(1,'#04121e');c.fillStyle=g;c.fillRect(0,0,W,H);}
  c.restore();},
 bubbles:MG.storyProp(ctx,'particles',{mode:'rise',count:70,size:.006,seed:4,cols:['#bfe9ff','#ffffff','#8fd0f4']},0)
,
glassdome:(o,t)=>{const c2=ctx();c2.fillStyle='rgba(150,210,245,.15)';c2.strokeStyle='#bfe9ff';c2.lineWidth=9;c2.beginPath();c2.arc(0,-40,300,Math.PI,0);c2.closePath();c2.fill();c2.stroke();
 box(-190,-120,70,120,6,'#2d4a6b','#1b2c44');box(-95,-165,60,165,6,'#35587e','#223a56');box(15,-105,66,105,6,'#2d4a6b','#1b2c44');box(105,-140,58,140,6,'#35587e','#223a56');
 for(let i=0;i<5;i++){if(Math.sin(t*3+i*1.7)>0)box(-160+i*70,-95-(i%2)*32,14,18,3,'#ffd94a','#8a7a3a',0,0,0);}
 box(-320,-46,640,46,10,'#4a5270','#232635');const bl=Math.sin(t*4)>0;oval(0,-352,16,16,bl?'#e34a3c':'#6e2018',bl?'#e34a3c':'#6e2018',0,0);line([0,-340,0,-312],7,'#8a5a12');},
jellyfish:(o,t)=>{const bob=Math.sin(t*1.4+(o.seed||0))*14;at(0,bob,Math.sin(t*.8)*.05,()=>{const c2=ctx();const g=c2.createLinearGradient(0,-260,0,-110);g.addColorStop(0,'rgba(255,150,220,.92)');g.addColorStop(1,'rgba(180,90,255,.75)');c2.fillStyle=g;c2.beginPath();c2.arc(0,-150,78,Math.PI,0);c2.closePath();c2.fill();oval(0,-150,78,16,'rgba(255,180,235,.5)','rgba(255,180,235,.5)',0,0);
 for(let i=0;i<5;i++){const x=-52+i*26,sw=Math.sin(t*2.4+i)*12;poly([[x-7,-148],[x-9+sw*.5,-84],[x+sw,-16],[x+sw+9,-16],[x+3,-86],[x+6,-148]],'rgba(210,140,255,.8)','rgba(160,90,220,.8)');}
 oval(-24,-186,13,20,'rgba(255,255,255,.75)','rgba(255,255,255,.75)',0,0);});},
octopus:(o,t)=>{const wob=Math.sin(t*2)*6;at(0,wob*.3,Math.sin(t*1.3)*.04,()=>{
 for(let i=0;i<6;i++){const bx=-120+i*48,sw=Math.sin(t*2.2+i*1.1)*22;poly([[bx,-150],[bx-14+sw*.4,-80],[bx+sw,-8],[bx+sw+16,-8],[bx-6,-86],[bx+8,-150]],'#7d55b5','#5d3d8d');}
 if(o.helmet){const c2=ctx();c2.strokeStyle='#c9930a';c2.lineWidth=14;c2.beginPath();c2.arc(0,-235,154,Math.PI*1.03,Math.PI*1.97);c2.stroke();}
 oval(0,-235,150,135,'#8a63c9','#5d3d8d');
 oval(-52,-248,17,23,'#ffffff','#d9d3e6',0,0);oval(52,-248,17,23,'#ffffff','#d9d3e6',0,0);
 oval(-52,-243,9,13,'#160b2e','#160b2e',0,0);oval(52,-243,9,13,'#160b2e','#160b2e',0,0);
 if(o.helmet){oval(0,-235,150,135,'rgba(180,230,255,.16)','rgba(180,230,255,.16)',0,0);box(-66,-386,132,26,12,'#c9930a','#8a5a12',0,0,0);}});},
pipeflow:(o,t)=>{box(-160,-300,320,110,16,'#5a6c88','#39465c');oval(-160,-245,24,55,'#71859f','#39465c',0,0);oval(160,-245,24,55,'#71859f','#39465c',0,0);
 box(-300,-190,600,120,18,'#5a6c88','#39465c');oval(-300,-130,26,60,'#71859f','#39465c',0,0);oval(300,-130,26,60,'#71859f','#39465c',0,0);
 for(const fx of[-180,0,180])box(fx-14,-196,28,132,8,'#8a5a12','#65402a',0,0,0);
 box(-240,-152,480,44,10,'#0e2a3a','#081a26',0,0,0);
 for(let i=0;i<8;i++){const x=-240+((i*64+t*90)%512);box(x,-140,36,20,8,'#ffb14a','#e07f1e',0,0,0);}
 oval(150,-262,46,46,'#f4f6ff','#cfd6ee',0,0);const na=Math.sin(t*1.8)*.9;line([150,-262,150+Math.cos(-Math.PI/2+na)*31,-262+Math.sin(-Math.PI/2+na)*31],6,'#c0392b');box(131,-284,38,17,6,'#8a5a12','#65402a',0,0,0);},
submarine:(o,t)=>{for(let i=0;i<5;i++){const bx=-330-i*44,by=-120-Math.sin(t*2+i)*8-((t*30+i*37)%18);oval(bx,by,9,9,'rgba(200,235,255,.65)','rgba(200,235,255,.65)',0,0);}
 oval(0,-150,300,105,'#c96a2d','#9a4f1d');poly([[238,-196],[310,-150],[238,-104]],'#d97c36','#9a4f1d');
 box(-78,-262,156,112,20,'#d97c36','#9a4f1d');box(-40,-292,70,36,10,'#e08a44','#9a4f1d');
 for(let i=0;i<4;i++){const x=-150+i*92;oval(x,-158,30,30,'#bfe9ff','#7a4a24');oval(x-8,-166,9,9,'rgba(255,255,255,.8)','rgba(255,255,255,.8)',0,0);}
 poly([[-252,-228],[-318,-262],[-300,-150],[-252,-120]],'#d97c36','#9a4f1d');
 at(-322,-150,t*7,()=>{box(-8,-54,16,108,8,'#8a5a12','#65402a',0,0,0);});},
ventstack:(o,t)=>{poly([[-72,0],[-40,-150],[-16,-235],[24,-235],[46,-150],[72,0]],'#4a3a32','#2c211c');poly([[-54,-72],[-20,-122],[32,-110],[54,-62],[30,-18]],'#5d4a3a','#3a2c22');oval(2,-240,27,12,'#ff8a30','#c95a12',0,0);
 for(let i=0;i<4;i++){const pu=((t*.35+i*.27)%1);const a2=0.7*(1-pu);oval(2+Math.sin(t+i*2)*14*pu,-258-pu*150,16+pu*32,12+pu*20,'rgba(205,212,224,'+a2+')','rgba(205,212,224,'+a2+')',0,0);}
 for(let i=0;i<3;i++)oval(-95+i*85,-15,27,13,'#3a2c22','#241a14',0,0);},
};
export const cast={};
export default{title:'VENT STATION TEST',aspect:'9:16',fps:25,length:16.4,season:'summer',filmBars:.04,
shots:[
 {t:0,vo:"Three hundred metres down, the vent station wakes up.",set:{name:'void',bg:['#0d3a4a','#04121e']},cam:{on:[0,1.1,0],h:3.2,span:5},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'ventstack',at:[-1.7,-1.4],scale:1.35,shadow:false},{name:'ventstack',at:[1.8,-1.9],scale:1.05,shadow:false},{name:'bubbles',at:[0,0],scale:1,shadow:false}]},
 {t:2,vo:"An octopus engineer in a brass helmet checks the glass dome.",set:{name:'void',bg:['#0d3a4a','#04121e']},cam:{on:[0,1,0],h:2.8,span:4},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'glassdome',at:[0,-1.7],scale:1.5,shadow:false},{name:'octopus',at:[.25,-.1],scale:1.35,helmet:1,shadow:false}]},
 {t:4,vo:"Jellyfish lamps drift around the submarine tram.",set:{name:'void',bg:['#0a2e3d','#030d16']},cam:{on:[0,1.1,0],h:3,span:4.6},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'jellyfish',at:[-1.5,-1],y:1.7,scale:1.1,seed:1,shadow:false},{name:'jellyfish',at:[1.6,-1.5],y:2.1,scale:.9,seed:3,shadow:false},{name:'jellyfish',at:[.2,-2.1],y:2.5,scale:.7,seed:5,shadow:false},{name:'submarine',path:[[0,-2.6,-1],[1.9,2.4,-1]],scale:1.5,shadow:false}]},
 {t:6,vo:"Thermal pipes carry boiling water through the colony.",set:{name:'void',bg:['#0a2e3d','#030d16']},cam:{on:[0,.9,0],h:2.4,span:4},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'pipeflow',at:[0,-.3],y:.65,scale:1.6,shadow:false},{name:'ventstack',at:[-2.1,-1.2],scale:1.1,shadow:false}]},
 {t:8,vo:"Bubbles rise from the black smokers.",set:{name:'void',bg:['#0d3a4a','#04121e']},cam:{on:[0,1,0],h:2.6,span:4.4},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'ventstack',at:[-1.6,-1.2],scale:1.3,shadow:false},{name:'ventstack',at:[0,-1.7],scale:1.55,shadow:false},{name:'ventstack',at:[1.6,-1.2],scale:1.2,shadow:false},{name:'bubbles',at:[0,0],scale:1,shadow:false}]},
 {t:10,vo:"Pressure rising in the dome, the beacon blinks red.",set:{name:'void',bg:['#06121e','#02060c']},cam:{on:[0,1.1,0],h:3.4,span:5.2},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'glassdome',at:[0,-1.5],scale:1.9,shadow:false},{name:'octopus',at:[-1.1,-.2],scale:.95,helmet:1,shadow:false}]},
 {t:12,vo:"The colony lights flicker back to life.",set:{name:'void',bg:['#0d3a4a','#04121e']},cam:{on:[0,1,0],h:3,span:4.6},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'glassdome',at:[-.4,-1.6],scale:1.6,shadow:false},{name:'jellyfish',at:[1.7,-1.2],y:1.8,scale:1,seed:2,shadow:false},{name:'ventstack',at:[2,-1.8],scale:1.1,shadow:false}]},
 {t:14,vo:"Deep below the waves, the station hums on.",out:'fade',set:{name:'void',bg:['#0a2e3d','#030d16']},cam:{on:[0,1.1,0],h:3.6,span:5.6},props:[{name:'deepbg',at:[0,-25],scale:1,shadow:false},{name:'ventstack',at:[-2,-1.6],scale:1.2,shadow:false},{name:'ventstack',at:[2.1,-1.5],scale:1.15,shadow:false},{name:'glassdome',at:[0,-2],scale:1.8,shadow:false},{name:'submarine',at:[1.6,-2.2],y:1.5,scale:.8,shadow:false},{name:'bubbles',at:[0,0],scale:1,shadow:false}]}
]};
