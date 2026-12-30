// Vector props. Every prop: (o,t)=>draw. Origin = ground centre, 775 units = one adult (1.62 m). Colours via o.c = palette name.
import{PAL,cel,line,at,box,oval,poly,ctx,INK,HOLDS,CAST,riderSide,riderQ,hand}from'./rig.js';
export const IMG={};const P=(o,d)=>PAL[o.c||d];const wood=['#b57a45','#8d5a2f'],woodD=['#8a5a36','#65402a'],metal=['#c9cdd6','#9298a6'];
const txt=(s,x,y,size,col='#2c125c',font='Lilita One')=>{const c=ctx();c.fillStyle=col;c.font=`${size}px "${font}",sans-serif`;c.textAlign='center';c.textBaseline='middle';c.fillText(s,x,y);};
const flip=(im,f)=>{const c=ctx();c.save();if(f){c.translate(im.width,0);c.scale(-1,1);}c.drawImage(im,0,0);c.restore();};
const img=(n,h)=>o=>{const c=ctx(),i=IMG[n],H=o.h||h,w=H*i.width/i.height;c.save();if(o.flip)c.scale(-1,1);c.drawImage(i,-w/2,-H+H*.015,w,H);c.restore();};
function spin(x,y,r,t,v,sx=1){const g=ctx();g.save();g.translate(x,y);g.scale(sx,1);g.rotate(t*v/.45);g.lineWidth=5;g.lineCap='round';for(let i=0;i<5;i++){g.rotate(Math.PI*2/5);g.strokeStyle='rgba(255,255,255,.55)';g.beginPath();g.arc(0,0,r*.66,0,.5);g.stroke();g.strokeStyle='rgba(25,25,35,.5)';g.beginPath();g.arc(0,0,r*.66,.62,1);g.stroke();}g.restore();}
export const PROPS={
 table:o=>{const w=o.w||620;for(const s of[-1,1])box(s*(w/2-50)-17,-270,34,270,6,...wood);box(-w/2,-300,w,40,12,...wood);if(o.cloth){const c=ctx(),p=new Path2D();p.moveTo(-w/2-8,-306);p.lineTo(w/2+8,-306);p.lineTo(w/2+18,-190);for(let i=8;i>=0;i--)p.quadraticCurveTo(-w/2-18+(i+.5)*(w+36)/9,-170,-w/2-18+i*(w+36)/9,-190);p.closePath();cel(p,'#fff','#ddd3e2',6,-6);c.save();c.clip(p);c.fillStyle=P(o,'red')[0];for(let y=0;y<4;y++)for(let x=0;x<30;x++)if((x+y)%2)c.fillRect(-w/2-20+x*34,-306+y*34,34,34);c.restore();c.strokeStyle=INK;c.lineWidth=8;c.stroke(p);}},
 chair:o=>{const C=P(o,'brown');box(-88,-470,24,470,8,C[0],C[1]);box(64,-215,22,215,8,C[0],C[1]);box(-92,-236,184,34,12,C[0],C[1]);},
 stool:o=>{line([-50,-190,-70,0],26);line([-50,-190,-70,0],14,wood[0]);line([50,-190,70,0],26);line([50,-190,70,0],14,wood[0]);box(-80,-220,160,36,16,...wood);},
 sofa:o=>{const C=P(o,'orange'),w=o.w||760;box(-w/2+20,-430,w-40,300,50,C[0],C[1]);box(-w/2+70,-230,w/2-74,110,30,C[2],C[0]);box(4,-230,w/2-74,110,30,C[2],C[0]);for(const s of[-1,1])box(s*(w/2-46)-46,-300,92,270,40,C[0],C[1]);box(-w/2+40,-126,w-80,90,20,C[0],C[1]);for(const s of[-1,1])box(s*(w/2-70)-14,-36,28,36,6,...woodD);},
 armchair:o=>PROPS.sofa({...o,w:430}),
 bed:o=>{const C=P(o,'teal'),w=o.w||900;box(-w/2,-420,46,420,14,...wood);box(w/2-40,-280,40,280,14,...wood);box(-w/2+30,-190,w-60,110,14,...wood);box(-w/2+44,-262,w-88,90,30,'#fff','#ddd3e2');box(-w/2+60,-320,190,84,34,'#fff','#e6d7ea');box(-w/2+(o.open?330:250),-292,w-(o.open?378:298),150,34,C[0],C[1]);},
 desk:o=>{box(-300,-300,600,34,10,...wood);box(-280,-266,150,266,8,...wood);for(let i=0;i<3;i++){box(-268,-250+i*80,126,66,8,'#c78d56','#a56d3b',4,-4,6);oval(-205,-217+i*80,8,8,'#f3bd32','#c98f1c',0,4);}box(250,-266,30,266,6,...wood);},
 shelf:o=>{const w=o.w||420,h=o.h||820;box(-w/2,-h,w,h,10,...wood);const c=ctx(),R=Math.floor(h/190),K=['red','teal','yellow','navy','green','purple','orange'];for(let r=0;r<R;r++){const y=-h+24+r*(h-30)/R,H=(h-30)/R-22;c.fillStyle='#6d4425';c.fillRect(-w/2+20,y,w-40,H);let x=-w/2+26,i=r*3+1;while(x<w/2-60){const bw=20+(i*7)%16,bh=H*(.62+((i*13)%7)/24);if(i%9)box(x,y+H-bh,bw,bh,3,...PAL[K[i%7]].slice(0,2),3,-3,4);x+=bw+3;i++;}}},
 door:o=>{const C=P(o,'brown');box(-175,-860,350,860,16,...woodD);if(o.open){ctx().fillStyle='#2a2036';ctx().fillRect(-145,-826,290,826);poly([[-145,-826],[-20,-770],[-20,0],[-145,0]],C[0],C[1]);}else{box(-145,-826,290,826,10,C[0],C[1]);for(const y of[-780,-400])box(-105,y,210,330,12,C[2],C[0],-6,6,6);oval(105,-430,17,17,'#f3bd32','#c98f1c');}},
 fridge:o=>{const C=P(o,'teal');box(-165,-820,330,810,40,C[0],C[1]);line([-160,-540,160,-540],7);box(110,-760,20,150,9,...metal,2,-2,6);box(110,-500,20,220,9,...metal,2,-2,6);},
 stove:o=>{box(-190,-330,380,330,14,...metal);box(-145,-230,290,180,18,'#2b2c38','#1b1c26');line([-120,-256,120,-256],12,'#6a7080');for(let i=0;i<4;i++)oval(-120+i*80,-292,14,14,'#2b2c38','#1b1c26',0,5);box(-200,-352,400,26,8,'#3a3b45','#26272e');},
 counter:o=>{const w=o.w||700,C=P(o,'green');box(-w/2,-330,w,330,8,C[0],C[1]);for(let x=-w/2+16;x<w/2-100;x+=(w-32)/Math.round(w/180))box(x,-290,(w-32)/Math.round(w/180)-14,260,10,C[2],C[0],-4,5,6);box(-w/2-14,-360,w+28,40,10,...wood);},
 tv:o=>{box(-230,-160,460,150,14,...woodD);box(-210,-520,420,340,34,...woodD);const c=ctx(),g=c.createLinearGradient(-170,-490,150,-220);g.addColorStop(0,o.on===false?'#30313d':'#bfe9ff');g.addColorStop(1,o.on===false?'#1b1c26':'#5fb0ea');c.fillStyle=g;c.beginPath();c.roundRect(-176,-488,300,276,26);c.fill();c.lineWidth=7;c.strokeStyle=INK;c.stroke();oval(164,-440,18,18,...metal,0,5);oval(164,-380,18,18,...metal,0,5);line([-20,-524,-80,-640],8);line([10,-524,70,-640],8);},
 laptop:o=>{box(-120,-14,240,14,6,...metal,2,-3,6);box(-108,-160,216,146,12,'#3a3b45','#26272e',3,-3,7);const c=ctx();c.fillStyle='#8fd0f4';c.fillRect(-94,-146,188,118);if(o.text)txt(o.text,0,-88,34);},
 lamp:o=>{line([0,-30,0,-560],18);line([0,-30,0,-560],8,'#b58a4a');oval(0,-14,70,16,'#b58a4a','#8a6530');poly([[-70,-700],[70,-700],[120,-540],[-120,-540]],'#fbe3a0','#e8bf62');if(o.on!==false){const c=ctx(),g=c.createRadialGradient(0,-600,20,0,-600,330);g.addColorStop(0,'rgba(255,226,140,.5)');g.addColorStop(1,'rgba(255,226,140,0)');c.fillStyle=g;c.fillRect(-340,-940,680,680);}},
 plant:o=>{for(const[a,l]of[[-1.1,190],[-.6,260],[-.1,300],[.4,260],[.95,200]])at(0,-120,a,()=>oval(0,-l/2,32,l/2,'#3f9b57','#2c7541',0,7));poly([[-70,-150],[70,-150],[50,0],[-50,0]],'#e07a3f','#b75726');},
 rug:o=>{const C=P(o,'red');oval(0,0,o.w||420,(o.w||420)*.17,C[0],C[1]);oval(0,0,(o.w||420)*.72,(o.w||420)*.11,'#f6e7c6','#e6d0a0');oval(0,0,(o.w||420)*.45,(o.w||420)*.06,C[0],C[1]);},
 box:o=>{const w=o.w||240,h=o.h||190;box(-w/2,-h,w,h,8,'#d2a063','#b07f45');line([-w/2,-h+44,w/2,-h+44],5);box(-22,-h,44,64,2,'#ecd29c','#d9b877',2,-2,5);if(o.text)txt(o.text,0,-h/2+26,o.size||48);},
 chest:o=>{box(-170,-170,340,170,14,...wood);const c=ctx();if(o.open){box(-170,-330,340,120,40,...woodD);c.fillStyle='#ffd94a';c.fillRect(-150,-210,300,46);for(let i=0;i<9;i++)oval(-130+i*33,-196-(i%3)*12,22,20,'#ffdd55','#e0a823',0,5);}else box(-176,-260,352,110,44,...wood);for(const s of[-1,1])box(s*120-14,-(o.open?170:256),28,o.open?170:256,4,'#f3bd32','#c98f1c',3,-3,6);box(-24,-184,48,54,8,'#f3bd32','#c98f1c');},
 bucket:o=>{line([-70,-150,0,-290,70,-150],9);poly([[-84,-156],[84,-156],[62,0],[-62,0]],...wood);line([-78,-116,78,-116],16);line([-78,-116,78,-116],8,'#8d93a3');line([-68,-40,68,-40],16);line([-68,-40,68,-40],8,'#8d93a3');if(o.water!==false)oval(0,-156,78,15,'#7cc4ee','#4f9fd4');},
 suitcase:o=>{const C=P(o,'brown');box(-46,-316,92,60,18,C[1],C[1]);box(-160,-270,320,260,26,C[0],C[1]);for(const x of[-90,60])box(x,-270,30,260,2,C[2],C[0],2,-2,5);},
 rock:o=>poly([[-170,0],[-190,-90],[-110,-200],[20,-240],[150,-180],[190,-60],[160,0]],'#a9a39c','#7f7974',14,-14),
 log:o=>{box(-230,-110,460,110,50,...woodD);oval(200,-55,44,54,'#e0b27a','#c18d52');oval(200,-55,22,28,'#e0b27a','#c18d52',0,4);},
 campfire:(o,t)=>{line([-90,-10,90,-46],34);line([-90,-10,90,-46],22,woodD[0]);line([90,-10,-90,-46],34);line([90,-10,-90,-46],22,wood[0]);for(const[s,a,b]of[[1,'#f28a2e','#e4502f'],[.62,'#ffd34d','#f6a52f']]){const f=1+Math.sin((t||0)*13)*.06,p=new Path2D();p.moveTo(-78*s,-50);p.bezierCurveTo(-110*s,-150,-30*s,-170,-20*s,-280*s*f);p.bezierCurveTo(50*s,-220,20*s,-170,56*s,-190*s);p.bezierCurveTo(110*s,-120,90*s,-60,70*s,-50);p.closePath();cel(p,a,b,4,6,s==1?8:0);}},
 sign:o=>{const w=o.w||360;box(-17,-430,34,430,6,...woodD);box(-w/2,-520,w,190,16,...wood);if(o.text)txt(o.text,0,-424,o.size||80,'#fff8e6');},
 car:(o,t)=>{const C=P(o,'red'),b=Math.sin((t||0)*30)*(o.moving?2:0),c=ctx();c.save();c.translate(0,b);const p=new Path2D();p.moveTo(-560,-110);p.lineTo(-560,-270);p.quadraticCurveTo(-550,-330,-430,-335);p.lineTo(-300,-500);p.quadraticCurveTo(-270,-540,-200,-540);p.lineTo(120,-540);p.quadraticCurveTo(180,-540,220,-490);p.lineTo(340,-340);p.quadraticCurveTo(550,-320,570,-230);p.lineTo(570,-110);p.closePath();cel(p,C[0],C[1],14,-14);poly([[-370,-345],[-262,-490],[-60,-490],[-60,-345]],'#bfe6fa','#8cc6e6');poly([[-26,-345],[-26,-490],[120,-490],[270,-345]],'#bfe6fa','#8cc6e6');line([-43,-340,-43,-120],6);line([-20,-290,40,-290],11);oval(540,-240,26,32,'#fff3bd','#f0cf6a');box(-572,-270,30,60,8,'#d63b34','#a02323');c.restore();for(const x of[-330,340]){oval(x,-96,104,104,'#35363f','#22232b');oval(x,-96,58,58,...metal);if(o.moving)spin(x,-96,80,t||0,6);}},
 bus:(o,t)=>{const C=P(o,'yellow');box(-900,-960,1800,860,70,C[0],C[1],16,-16);for(let i=0;i<6;i++)box(-840+i*240,-880,210,250,20,'#bfe6fa','#8cc6e6');box(620,-880,240,730,16,'#bfe6fa','#8cc6e6');line([-890,-520,600,-520],20,C[1]);for(const x of[-560,480]){oval(x,-110,130,130,'#35363f','#22232b');oval(x,-110,66,66,...metal);if(o.moving)spin(x,-110,100,t||0,6);}},
 scooter:(o,t)=>{const c=ctx(),v=o.speed??6,ch=o.rider&&(typeof o.rider=='string'?CAST[o.rider]:o.rider),vb=v?Math.sin(t*46)*1.6+Math.sin(t*17)*1.4:0,r={t,face:o.face||{},yaw:o.yaw};c.save();if(o.view=='q'){c.translate(-300,-600+vb);c.rotate(Math.sin(t*3.1)*.008);flip(IMG.sc_q,1);if(ch)riderQ(ch,r);c.save();const m=new Path2D();[[1400,250],[1800,250],[1800,440],[1660,440],[1672,480],[1684,600],[1680,765],[1640,790],[1600,895],[1400,895]].forEach(([a,b],i)=>m[i?'lineTo':'moveTo'](625-(a-1415),b-270));c.clip(m);flip(IMG.sc_q,1);if(v)spin(533,508,82,t,v,.72);c.restore();if(ch)riderQ(ch,r,true);}
  else{c.translate(-430,-608+vb);if(ch)riderSide(ch,r,true);flip(IMG.sc_side,1);if(v){spin(205,510,96,t,v);spin(753,510,96,t,v);}if(ch)riderSide(ch,r);}c.restore();},
 crowd:(o,t)=>{},ghost:(o,t)=>{const y=Math.sin(t*2)*18,c=ctx();c.save();c.translate(0,-120+y);c.globalAlpha=.88;const p=new Path2D();p.moveTo(-150,0);p.lineTo(-150,-330);p.bezierCurveTo(-150,-560,150,-560,150,-330);p.lineTo(150,0);for(let i=0;i<4;i++)p.quadraticCurveTo(112-i*75,-70,75-i*75,0);p.closePath();cel(p,'#fff','#d5d3f0',12,-10);for(const s of[-1,1])oval(s*48,-350,20,30,INK,INK,0,0);oval(0,-270,18,24,INK,INK,0,0);c.restore();},
 portal:(o,t)=>{const c=ctx(),C=P(o,'purple');for(let i=5;i>0;i--){c.save();c.translate(0,-400);c.rotate(t*(i%2?1:-1)*.8);c.scale(1,1);oval(0,0,60+i*50+Math.sin(t*4+i)*8,80+i*62,i%2?C[0]:C[2],C[1],0,i==5?9:0);c.restore();}},
 trophy:o=>{box(-60,-40,120,40,8,...woodD);box(-16,-110,32,74,6,'#f3bd32','#c98f1c');for(const s of[-1,1]){const c=ctx();c.lineWidth=22;c.strokeStyle=INK;c.beginPath();c.ellipse(s*78,-220,36,46,0,0,7);c.stroke();c.lineWidth=10;c.strokeStyle='#f3bd32';c.stroke();}const p=new Path2D();p.moveTo(-86,-300);p.lineTo(86,-300);p.bezierCurveTo(86,-150,40,-104,0,-100);p.bezierCurveTo(-40,-104,-86,-150,-86,-300);cel(p,'#ffd34d','#e0a823',10,-8);},
 cake:o=>{box(-130,-110,260,110,18,'#f9bccf','#e08fae');box(-130,-122,260,44,20,'#fff','#e6d7ea');for(const x of[-60,0,60]){box(x-7,-180,14,60,4,'#7cc4ee','#4f9fd4',1,-1,5);oval(x,-196,9,15,'#ffd34d','#f28a2e',0,4);}},
 cage:o=>{box(-190,-30,380,30,8,...metal);box(-190,-600,380,34,14,...metal);for(let i=0;i<8;i++){line([-176+i*50,-570,-176+i*50,-26],15);line([-176+i*50,-570,-176+i*50,-26],7,metal[0]);}},
 cottage:img('cot_front',2300),cottageQ:img('cot_q',2400),shed:img('shed',1500),well:img('well',1050),treeBig:img('tree_big',2700),tree:img('tree_can',2100),blossom:img('pink',2300),pine:img('pine',2600),bush:img('bush',430),flowers:img('flowers',380),grass:img('wild',230)};
// ---- items that go in a hand (also usable as big insert objects with prop:{name:'item',item:'phone'})
Object.assign(HOLDS,{
 baguette:o=>at(0,0,o.r??1.0,()=>{box(-165,-25,330,50,25,'#dd9a3c','#c07c28',0,-10,7);const c=ctx();for(let i=0;i<4;i++){c.fillStyle='#f3cd86';c.strokeStyle='#c07c28';c.lineWidth=3;c.beginPath();c.ellipse(-117+i*78,-4,24,6,-.5,0,7);c.fill();c.stroke();}}),
 broom:o=>at(0,0,o.r??.25,()=>{line([0,-260,0,200],24);line([0,-260,0,200],12,'#a9713f');box(-70,190,140,34,8,...woodD);poly([[-66,222],[66,222],[96,330],[-96,330]],'#e8c47a','#c99c4b');for(let i=-2;i<3;i++)line([i*26,236,i*38,322],4,'#c99c4b');}),
 phone:o=>at(6,-46,o.r??0,()=>{box(-34,-62,68,124,14,'#2b2c38','#1b1c26',2,-3,6);const c=ctx();c.fillStyle=o.screen||'#8fd0f4';c.beginPath();c.roundRect(-26,-52,52,100,6);c.fill();}),
 letter:o=>at(0,-20,o.r??-.1,()=>{box(-84,-56,168,112,8,'#fffdf5','#e6d7ea',3,-3,7);line([-80,-52,0,14,80,-52],6);if(o.seal!==false)oval(0,12,17,17,'#e4302f','#b3242c',0,5);}),
 note:o=>at(0,-50,o.r??0,()=>{box(-70,-90,140,180,6,'#fff6da','#e9d6a4',3,-3,7);if(o.text)o.text.split('\n').forEach((s,i,a)=>txt(s,0,-60+i*36+(a.length<3?30:0),30));else for(let i=0;i<5;i++)line([-46,-58+i*28,(i%2?30:46),-58+i*28],5,'#8a6d9a');}),
 book:o=>{const C=P(o,'teal');box(-74,-104,148,130,8,C[0],C[1],4,-4,7);box(-56,-86,112,40,6,C[2],C[0],2,-2,4);},
 cup:o=>{box(-34,-60,68,80,12,'#fff','#e6d7ea',4,-4,7);const c=ctx();c.lineWidth=16;c.strokeStyle=INK;c.beginPath();c.arc(42,-22,18,-1.4,1.4);c.stroke();c.lineWidth=6;c.strokeStyle='#fff';c.stroke();},
 bag:o=>{const C=P(o,'brown');box(-80,10,160,130,18,C[0],C[1]);const c=ctx();c.lineWidth=9;c.strokeStyle=INK;c.beginPath();c.arc(0,14,40,Math.PI,0);c.stroke();},
 bucket:o=>{line([-60,40,0,-10,60,40],8);poly([[-72,36],[72,36],[54,170],[-54,170]],...wood);line([-66,74,66,74],14);line([-66,74,66,74],7,'#8d93a3');},
 key:o=>{const c=ctx();c.lineWidth=26;c.strokeStyle=INK;c.beginPath();c.arc(0,-60,26,0,7);c.stroke();line([0,-32,0,50,0,50],26);c.lineWidth=13;c.strokeStyle='#f3bd32';c.beginPath();c.arc(0,-60,26,0,7);c.stroke();line([0,-32,0,50,0,50],12,'#f3bd32');line([0,24,26,24],14);line([0,24,24,24],7,'#f3bd32');},
 torch:(o,t)=>{poly([[-20,-90],[20,-90],[12,60],[-12,60]],...wood);const s=1+Math.sin((t||0)*14)*.08;oval(0,-130,34*s,56*s,'#f28a2e','#e4502f',0,7);oval(0,-116,18,30,'#ffd34d','#f6a52f',0,0);},
 money:o=>{for(let i=2;i>=0;i--)box(-70+i*6,-40-i*10,140,72,6,'#7cc08a','#4f9763',3,-3,6);oval(0,-4,20,20,'#dff2df','#a9d3b0',0,5);},
 ball:o=>{const C=P(o,'orange');oval(0,-50,58,58,C[0],C[1]);line([-56,-56,0,-30,56,-56],6);line([0,-106,-20,-50,0,6],6);},
 flower:o=>{line([0,60,0,-60],12);line([0,60,0,-60],6,'#3f9b57');for(let i=0;i<6;i++)oval(Math.cos(i*1.05)*26,-80+Math.sin(i*1.05)*26,17,17,'#f08fb0','#cf6b8f',0,5);oval(0,-80,15,15,'#ffd34d','#e0a823',0,5);},
 gift:o=>{const C=P(o,'purple');box(-80,-120,160,130,8,C[0],C[1]);box(-14,-120,28,130,0,'#f3bd32','#c98f1c',2,-2,5);box(-90,-140,180,36,8,C[2],C[0]);oval(-24,-156,24,14,'#f3bd32','#c98f1c',.4,6);oval(24,-156,24,14,'#f3bd32','#c98f1c',-.4,6);},
 mic:o=>{box(-13,-40,26,120,10,'#3a3b45','#26272e',3,-3,7);oval(0,-66,34,38,...metal);},
 clock:(o,t)=>{const c=ctx(),R=100,h=(o.hour??10)+(t||0)*(o.fast||0),m=h%1*Math.PI*2;oval(0,0,R+14,R+14,'#8a5736','#65402a');oval(0,0,R,R,'#fdf8e6','#e9dcc0');for(let i=0;i<12;i++)at(0,0,i*Math.PI/6,()=>line([0,-R+12,0,-R+(i%3?20:30)],i%3?5:9));at(0,0,h/12*Math.PI*2,()=>line([0,6,0,-46],13));at(0,0,m,()=>line([0,8,0,-74],8));oval(0,0,9,9,'#e4302f','#b3242c',0,0);}});
PROPS.item=(o,t)=>HOLDS[o.item](o,t);
PROPS.handBig=(o,t)=>{const C=PAL[o.c||'red'];at(0,-300,o.r??-1.2,()=>{const p=[[-700,-70],[-90,-62],[-90,62],[-700,70]];poly(p,C[0],C[1],6,-14,9);box(-110,-76,60,152,16,C[0],C[1],5,-6,8);hand(o.kind||'open',10,0,0,o.m||1,2.3);if(o.item)at(o.ix??70,o.iy??-10,-(o.r??-1.2),()=>HOLDS[o.item](o,t),o.is||1.6);});};
// ===== ASSETS100 BEGIN =====
// 100 extra library props (food, plants, animals, home, tools, fantasy, tech),
// drawn with the same rig helpers / cel style as the built-in PROPS.
// Usage is identical to any engine prop: {name:'icecream', at:[x,z], scale:1}
// Palette-aware: pass c:'pink' etc. exactly like built-in props.
function aFood(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'ice': poly([[-52,-118],[52,-118],[0,12]],'#e0aa5e','#b57f36');line([-34,-88,18,-36],5,'#b57f36');line([34,-88,-18,-36],5,'#b57f36');oval(0,-166,66,56,C[0],C[1]);oval(-20,-216,50,42,'#fff6ea','#e6d7ea');oval(18,-254,15,15,'#e4302f','#b3242c',0,0);line([18,-264,30,-282],5,'#2c7541');break;
 case 'donut': oval(0,-12,132,20,'#f4f1e8','#cfc8b8');oval(0,-80,98,80,'#e8b06a','#c98a45');oval(0,-88,94,74,C[0],C[1]);for(let i=0;i<10;i++){const a=i*2.4;oval(Math.cos(a)*58,-88+Math.sin(a)*44,9,4,'#ffffff','#e6d7ea',a,0);}oval(0,-84,27,24,'#f4f1e8','#cfc8b8');break;
 case 'burger': box(-80,-94,160,36,16,'#f0b25e','#d18f3a');box(-86,-120,172,30,14,'#7a4a28','#5a3319');poly([[-70,-124],[70,-124],[40,-104],[-40,-104]],'#ffb14a','#e07f1e');poly([[-84,-132],[-52,-146],[-20,-130],[16,-146],[48,-130],[84,-140],[84,-122],[-84,-122]],'#3f9b57','#2c7541');box(-76,-148,152,18,9,'#e34a3c','#b3242c');oval(0,-176,84,54,'#f6c173','#d18f3a');for(const[x,y]of[[-38,-186],[2,-196],[38,-182],[-14,-168],[24,-164]])oval(x,y,8,5,'#fff6ea','#e6d7ea',0,0);break;
 case 'pizza': poly([[-86,-196],[86,-196],[0,8]],'#f6c12f','#e0a823');box(-92,-224,184,34,17,'#e0aa5e','#b57f36');for(const[x,y]of[[-38,-150],[36,-138],[0,-96],[-12,-52]])oval(x,y,21,21,'#c93a2e','#9c241b',0,0);line([0,-30,2,-4],8,'#f6c12f');break;
 case 'cupcake': poly([[-60,-122],[60,-122],[44,0],[-44,0]],C[0],C[1]);for(const x of[-36,-12,12,36])line([x,-116,x*.72,-8],6,C[1]);oval(0,-152,56,36,'#fff6ea','#ecd9a8');oval(-4,-196,64,42,'#ffe3ee','#f3b8d2');oval(-8,-236,42,32,'#fff6ea','#ecd9a8');oval(-4,-268,15,15,'#e4302f','#b3242c',0,0);break;
 case 'popcorn': poly([[-68,-172],[68,-172],[52,0],[-52,0]],C[0],C[1]);for(const x of[-40,-14,14,40])line([x,-166,x*.8,-10],8,'#ffffff');for(const[x,y,r]of[[-44,-186,26],[0,-204,30],[44,-186,26],[-22,-220,24],[24,-222,24],[0,-182,26]])oval(x,y,r,r,'#fff3d6','#ecd9a8',0,0);break;
 case 'lollipop': line([0,12,0,-118],13,'#ffffff');line([0,12,0,-118],12);oval(0,-182,64,64,C[0],C[1]);{const c=ctx();c.strokeStyle='#ffffff';c.lineWidth=9;c.lineCap='round';for(const r of[16,30,44]){c.beginPath();c.arc(0,-182,r,.4,4.4);c.stroke();}}break;
 case 'jar': for(const[x,y,col]of[[-38,-60,'#e34a3c'],[0,-44,'#f6c12f'],[38,-60,'#3f9b57'],[-20,-108,'#7d55b5'],[22,-104,'#ee8a30'],[-2,-140,'#e34a3c'],[-44,-150,'#f6c12f'],[44,-146,'#3f9b57']])oval(x,y,21,21,col,'#00000033',0,0);box(-74,-214,148,214,28,'rgba(190,230,250,.45)','rgba(120,170,200,.45)');line([-36,-196,-36,-40],10,'rgba(255,255,255,.75)');box(-60,-242,120,28,10,'#e34a3c','#b3242c');break;
 case 'croissant': for(let i=0;i<7;i++){const a=-1.15+i*(2.3/6),s=1-Math.abs(i-3)*.13;oval(Math.sin(a)*92,-52-Math.cos(a)*36,34*s,26*s,'#e8a858','#c9822e',-a);}break;
 case 'pretzel': {const c=ctx();c.lineCap='round';c.strokeStyle='#8a5a2e';c.lineWidth=30;c.beginPath();c.arc(0,-128,62,0,7);c.stroke();c.strokeStyle='#b57a45';c.lineWidth=17;c.beginPath();c.arc(0,-128,62,0,7);c.stroke();line([-52,-168,50,-88],22,'#8a5a2e');line([-52,-168,50,-88],13,'#b57a45');line([52,-168,-50,-88],22,'#8a5a2e');line([52,-168,-50,-88],13,'#b57a45');}for(const[x,y]of[[-30,-150],[24,-140],[44,-104],[-46,-96],[6,-82]])oval(x,y,6,4,'#ffffff','#e6d7ea',.5,0);break;
 case 'waffle': oval(0,-10,128,18,'#f4f1e8','#cfc8b8');box(-86,-198,172,152,26,'#e8a858','#c07c28');for(let i=1;i<4;i++){line([-86+i*43,-190,-86+i*43,-54],7,'#c07c28');line([-78,-198+i*38,78,-198+i*38],7,'#c07c28');}box(-26,-228,52,32,8,'#ffe9a8','#f3d27a');oval(38,-196,34,16,'rgba(138,90,46,.85)','rgba(138,90,46,.85)',0,0);break;
 case 'sandwich': box(-86,-66,172,30,12,'#f0d9a8','#dcbd82');poly([[-88,-70],[-52,-88],[-16,-70],[20,-88],[56,-70],[88,-84],[88,-64],[-88,-64]],'#3f9b57','#2c7541');box(-82,-96,164,16,7,'#ffb14a','#e07f1e');box(-80,-112,160,16,8,'#e34a3c','#b3242c');box(-86,-146,172,36,14,'#f6e3b4','#dcbd82');line([-86,-140,86,-140],7,'#b57f36');break;
 }}}
function aDrink(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'teapot': oval(0,-92,110,86,C[0],C[1]);box(-72,-22,144,22,9,C[1],C[1]);poly([[-92,-118],[-154,-158],[-134,-94],[-90,-82]],C[0],C[1]);oval(0,-170,46,20,C[2],C[1]);oval(0,-186,15,13,C[1],C[1]);{const c=ctx();c.lineWidth=15;c.strokeStyle=INK;c.beginPath();c.arc(104,-104,36,-1.2,1.2);c.stroke();c.lineWidth=8;c.strokeStyle=C[0];c.beginPath();c.arc(104,-104,36,-1.2,1.2);c.stroke();}break;
 case 'juice': box(-54,-170,108,170,10,C[0],C[1]);line([-54,-140,54,-140],6,C[1]);line([16,-170,36,-216,60,-216],13,'#e34a3c');oval(0,-84,30,30,'#ffffff','#e6d7ea',0,0);oval(0,-84,16,16,C[0],C[1],0,0);break;
 case 'can': box(-48,-182,96,182,12,C[0],C[1]);oval(0,-182,48,13,...metal);box(-48,-118,96,44,6,'#ffffff','#e6d7ea');oval(0,-96,20,20,C[0],C[1],0,0);line([-30,-160,-30,-40],9,'rgba(255,255,255,.6)');break;
 case 'espresso': box(-106,-302,212,212,18,C[0],C[1]);box(-84,-282,168,36,10,'#232635','#11131c');for(let i=0;i<3;i++)oval(-48+i*44,-264,10,10,['#e34a3c','#f6c12f','#3f9b57'][i],'#00000033',0,0);box(-34,-168,68,44,8,...metal);line([26,-146,86,-110],14,'#232635');box(-30,-84,60,52,10,'#fff6ea','#e6d7ea');line([-12,-92,-12,-110],10,'#f6ecd8');box(-90,-34,180,22,8,...metal);for(let i=0;i<2;i++){const w=Math.sin(t*3+i*2)*8;line([-24+i*44,-300-70+Math.sin(t*3+i)*6,-20+i*44+w,-330],7,'rgba(255,255,255,.85)');}break;
 case 'milk': poly([[-36,-118],[-36,-190],[-17,-230],[17,-230],[36,-190],[36,-118]],'#fdf8ee','#e6d7ea');box(-36,-118,72,118,8,'#fdf8ee','#e6d7ea');box(-20,-234,40,22,8,'#e34a3c','#b3242c');box(-36,-104,72,44,6,'#ffffff','#e6d7ea');oval(-12,-88,11,8,'#232635','#232635',.4,0);oval(14,-76,9,7,'#232635','#232635',-.3,0);break;
 case 'kettle': box(-80,-142,160,126,28,C[0],C[1]);poly([[74,-128],[128,-168],[120,-104],[76,-96]],C[0],C[1]);box(-76,-150,152,20,9,C[1],C[1]);oval(0,-162,16,13,'#232635','#11131c',0,0);{const c=ctx();c.lineWidth=15;c.strokeStyle=INK;c.beginPath();c.arc(0,-146,58,Math.PI*1.08,Math.PI*1.92);c.stroke();c.lineWidth=8;c.strokeStyle=C[1];c.beginPath();c.arc(0,-146,58,Math.PI*1.08,Math.PI*1.92);c.stroke();}for(let i=0;i<3;i++){const y=-176-(i*22+((t*26+i*18)%30));line([118+Math.sin(t*4+i)*5,y,124+Math.sin(t*4+i+1)*7,y-18],6,'rgba(255,255,255,.85)');}break;
 }}}
function aFruit(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'watermelon': oval(0,-8,140,18,'#f4f1e8','#cfc8b8');{const c=ctx();const arc=(r,col,w)=>{c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.arc(0,-128,r,0,Math.PI);c.stroke();};arc(108,'#2c7541',14);arc(96,'#fdf8ee',12);arc(84,'#e34a5e',26);c.fillStyle='#232635';for(const[x,y]of[[-44,-72],[0,-58],[44,-72],[-22,-96],[24,-96]]) {c.beginPath();c.ellipse(x,y,6,9,.3,0,7);c.fill();}}line([-102,-128,102,-128],8,'#2c7541');break;
 case 'pineapple': oval(0,-148,76,108,'#f6c12f','#d1961a');{const c=ctx();c.save();c.beginPath();c.ellipse(0,-148,76,108,0,0,7);c.clip();c.strokeStyle='#d1961a';c.lineWidth=6;for(let i=-4;i<5;i++){c.beginPath();c.moveTo(-90,-148+i*36);c.lineTo(90,-148+i*36-70);c.stroke();c.beginPath();c.moveTo(-90,-148+i*36);c.lineTo(90,-148+i*36+70);c.stroke();}c.restore();}for(let i=0;i<5;i++){const a=-.9+i*.45;poly([[Math.sin(a)*26-10,-240],[Math.sin(a)*26+10,-240],[Math.sin(a)*52,-322]],'#3f9b57','#2c7541');}break;
 case 'grapes': line([0,-238,10,-268],9,'#8a5a2e');oval(30,-252,30,15,'#3f9b57','#2c7541',.5);for(const[x,y]of[[-36,-214],[36,-214],[0,-224],[-26,-176],[26,-176],[0,-186],[-14,-140],[14,-140],[0,-148],[0,-108]])oval(x,y,27,27,C[0],C[1],0,0);for(const[x,y]of[[-44,-220],[-12,-232],[30,-182]])oval(x,y,7,7,'#ffffff','#e6d7ea',0,0);break;
 case 'pear': oval(0,-82,68,74,C[0],C[1]);oval(0,-152,46,52,C[0],C[1]);line([2,-200,14,-228],8,'#8a5a2e');oval(34,-216,26,13,'#3f9b57','#2c7541',.5);oval(-24,-120,10,16,'rgba(255,255,255,.7)','rgba(255,255,255,.7)',0,0);break;
 case 'banana': {const c=ctx();const p=new Path2D();p.arc(-30,-190,128,.25,2.5);p.arc(6,-160,96,2.45,.3,true);p.closePath();cel(p,'#f6d94a','#d9a92a',6,-8,8);}line([86,-96,98,-112],10,'#8a5a2e');break;
 case 'strawberry': oval(0,-112,64,80,C[0],C[1]);poly([[-60,-128],[60,-128],[0,-6]],C[0],C[1]);for(const[x,y]of[[-30,-150],[0,-158],[30,-150],[-16,-110],[18,-112],[0,-82],[-8,-52]])oval(x,y,6,9,'#ffe9ec','#f3b8d2',0,0);for(let i=0;i<5;i++){const a=-1+i*.5;oval(Math.sin(a)*34,-196+Math.cos(a)*8,20,10,'#3f9b57','#2c7541',a);}line([0,-198,4,-220],7,'#2c7541');break;
 case 'avocado': at(0,0,-.12,()=>{oval(0,-112,72,98,'#2c7541','#1e5630');oval(0,-106,58,82,'#cfe89a','#a9cf6e');oval(0,-76,26,26,'#8a5a2e','#65402a',0,0);});break;
 }}}
function aPlant(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'sunflower': line([0,0,-6,-218],11,'#2c7541');oval(-34,-128,34,15,'#3f9b57','#2c7541',.5);for(let i=0;i<12;i++){const a=i*Math.PI/6;oval(Math.cos(a)*54,-272+Math.sin(a)*54,26,13,'#f6c12f','#d1961a',a);}oval(0,-272,46,46,'#7a4a28','#5a3319');for(const[x,y]of[[-16,-284],[12,-278],[-4,-258],[20,-288]])oval(x,y,6,9,'#4c2b16','#4c2b16',.3,0);break;
 case 'mushroom': box(-27,-112,54,112,18,'#f6ecd8','#d9c8a8');oval(0,-122,98,66,C[0],C[1]);line([-92,-116,92,-116],8,C[1]);for(const[x,y]of[[-44,-142],[10,-158],[48,-132]])oval(x,y,13,9,'#ffffff','#f6ecd8',0,0);break;
 case 'cactus': box(-36,-214,72,214,32,'#3f9b57','#2c7541');box(-92,-168,40,92,18,'#3f9b57','#2c7541');box(-58,-168,44,34,12,'#3f9b57','#2c7541');box(52,-196,40,108,18,'#3f9b57','#2c7541');box(30,-196,44,32,12,'#3f9b57','#2c7541');for(const x of[-16,0,16])line([x,-200,x,-24],5,'#2c7541');oval(0,-222,15,12,'#f08fb0','#cf6b8f',0,0);break;
 case 'palmTree': line([0,0,-14,-150,6,-290,30,-404],30,'#8a5a36');line([0,0,-14,-150,6,-290,30,-404],15,'#b57a45');for(let i=0;i<6;i++){const a=-2.7+i*.55;const x1=30+Math.cos(a)*70,y1=-404+Math.sin(a)*36,x2=30+Math.cos(a)*168,y2=-404+Math.sin(a)*90+66;line([30,-404,x1,y1,x2,y2],13,'#2c7541');}oval(18,-396,17,17,'#7a4a28','#5a3319',0,0);oval(44,-388,15,15,'#8a5a36','#65402a',0,0);break;
 case 'bamboo': for(const[sx,h]of[[-42,360],[0,448],[42,322]]){box(sx-13,-h,26,h,10,'#5cb85c','#3f9b57');for(let y=-70;y>-h+30;y-=72)line([sx-13,y,sx+13,y],6,'#2c7541');for(let i=0;i<3;i++)oval(sx+(i%2?26:-26),-h+24+i*16,26,9,'#3f9b57','#2c7541',(i%2?.6:-.6));}break;
 case 'lotus': oval(0,-14,152,26,'#7cc4ee','#4f9fd4');oval(-52,-30,52,16,'#3f9b57','#2c7541',.15);oval(56,-28,46,14,'#5cb85c','#2c7541',-.15);at(0,-52,0,()=>oval(0,-52,36,62,C[0],C[1]));at(0,-44,-.62,()=>oval(0,-44,32,54,C[2],C[0]));at(0,-44,.62,()=>oval(0,-44,32,54,C[2],C[0]));oval(0,-66,13,16,'#f6c12f','#d1961a',0,0);break;
 case 'bonsai': poly([[-96,-118],[96,-118],[76,0],[-76,0]],C[0],C[1]);line([0,-118,-14,-196,10,-252],22,'#8a5a36');line([10,-252,-52,-292],13,'#8a5a36');line([10,-252,56,-286],13,'#8a5a36');for(const[x,y,r]of[[-64,-306,44],[0,-330,54],[62,-304,42],[-18,-288,36],[34,-282,34]])oval(x,y,r,r*.62,'#3f9b57','#2c7541',0,0);break;
 case 'flowerPot': poly([[-62,-148],[62,-148],[46,0],[-46,0]],C[0],C[1]);box(-70,-176,140,34,10,C[2],C[0]);oval(0,-172,54,12,'#4c2b16','#2e1a0e',0,0);for(const[fx,fy,col]of[[-34,-224,'#f08fb0'],[0,-248,'#f6c12f'],[34,-224,'#7d55b5']]){line([fx*.5,-168,fx,fy+16],7,'#2c7541');oval(fx,fy,21,21,col,'#00000026',0,0);oval(fx,fy,8,8,'#ffffff','#e6d7ea',0,0);}break;
 case 'grassTuft': for(let i=0;i<9;i++){const x=-64+i*16,b=Math.sin(t*1.6+i)*4;line([x,0,x-14+((i%3)-1)*10+b,-64-(i%3)*22,x-26+((i%3)-1)*16+b,-96-(i%4)*14],8,i%2?'#3f9b57':'#5cb85c');}for(const[x,y]of[[-30,-84],[18,-104],[44,-76]])oval(x,y,7,7,'#ffffff','#e6d7ea',0,0);break;
 case 'pebblePile': oval(-52,-18,58,26,'#a9a39c','#7f7974');oval(38,-16,64,28,'#bcb6ae','#8f8880');oval(-6,-46,56,28,'#9d968e','#76706a');oval(16,-74,38,22,'#b5afa6','#8a847c');break;
 case 'pinecone': line([0,-236,2,-258],9,'#8a5a36');for(let r=0;r<5;r++){const y=-224+r*42,w=52-r*7;for(let i=-1;i<2;i++)oval(i*(w*.8),y,30,24,r%2?'#8a5a36':'#a9713f','#65402a',i*.35);}oval(0,-34,26,20,'#8a5a36','#65402a',0,0);break;
 case 'acorn': line([0,-216,8,-240],9,'#65402a');oval(0,-142,62,84,C[0],C[1]);poly([[-20,-58],[20,-58],[0,-6]],C[0],C[1]);oval(0,-198,66,38,'#8a5a36','#65402a');for(let i=-2;i<3;i++)line([i*24,-222,i*28,-184],5,'#65402a');break;
 case 'vinePatch': box(-122,-238,16,238,6,...woodD);box(106,-238,16,238,6,...woodD);line([-122,-196,114,-206],5,'#8a5a36');line([-122,-112,114,-120],5,'#8a5a36');const pts=[];for(let i=0;i<=12;i++)pts.push(-118+i*19,-150+Math.sin(i*1.7)*36);line(pts,10,'#3f9b57');for(let i=0;i<6;i++)oval(-96+i*38,-168+Math.sin(i*1.7+1)*34,20,12,'#5cb85c','#2c7541',(i%2?.6:-.6));for(const[x,y]of[[30,-196],[48,-186],[38,-172]])oval(x,y,12,12,'#7d55b5','#5d3d8d',0,0);break;
 }}}
function aAnimal(k,d){return(o,t)=>{const C=P(o,d);const eye=(x,y)=>{oval(x,y,9,13,'#232635','#232635',0,0);};switch(k){
 case 'catSit': oval(0,-88,78,92,C[0],C[1]);oval(0,-170,60,56,C[0],C[1]);poly([[-52,-208],[-30,-262],[-6,-218]],C[0],C[1]);poly([[52,-208],[30,-262],[6,-218]],C[0],C[1]);poly([[-38,-220],[-28,-248],[-14,-222]],'#f08fb0','#f9bccf');poly([[38,-220],[28,-248],[14,-222]],'#f08fb0','#f9bccf');eye(-22,-172);eye(22,-172);poly([[-6,-158],[6,-158],[0,-150]],'#e34a3c','#b3242c');for(const s of[-1,1]){line([s*16,-156,s*62,-162],4);line([s*16,-150,s*60,-146],4);}box(-34,-58,26,58,10,C[2],C[0]);box(8,-58,26,58,10,C[2],C[0]);line([56,-30,104,-22,118,-64],17,C[1]);break;
 case 'dogSit': oval(0,-96,84,100,C[0],C[1]);oval(0,-196,66,58,C[0],C[1]);oval(-58,-190,24,52,C[1],C[0],.25);oval(58,-190,24,52,C[1],C[0],-.25);oval(0,-172,30,22,C[2],C[0]);oval(0,-182,11,9,'#232635','#232635',0,0);eye(-26,-204);eye(26,-204);box(-6,-162,14,20,5,'#e34a3c','#b3242c');box(-36,-62,27,62,10,C[2],C[0]);box(9,-62,27,62,10,C[2],C[0]);at(66,-40,Math.sin(t*6)*.25,()=>line([0,0,44,-8,58,-34],16,C[1]));break;
 case 'bunny': oval(0,-84,72,88,C[0],C[1]);oval(0,-190,56,52,C[0],C[1]);at(-26,-248,-.12,()=>{oval(0,0,17,62,C[0],C[1]);oval(0,4,9,44,'#f9bccf','#f08fb0',0,0);});at(26,-248,.14,()=>{oval(0,0,17,62,C[0],C[1]);oval(0,4,9,44,'#f9bccf','#f08fb0',0,0);});eye(-20,-192);eye(20,-192);poly([[-5,-176],[5,-176],[0,-168]],'#f08fb0','#cf6b8f');box(-6,-164,12,14,3,'#ffffff','#e6d7ea');oval(-66,-52,22,22,'#ffffff','#e6d7ea',0,0);oval(-18,-10,26,10,C[2],C[0]);oval(24,-10,26,10,C[2],C[0]);break;
 case 'duckling': oval(0,-66,80,64,'#f6d94a','#d9a92a');oval(34,-148,50,48,'#f6d94a','#d9a92a');poly([[74,-146],[112,-136],[74,-124]],'#ee8a30','#c56a1b');eye(38,-154);oval(-14,-72,38,22,'#e8c53a','#c9a227',-.3);for(let i=0;i<3;i++)line([28+i*6,-192,24+i*10,-208],5,'#d9a92a');line([-16,-6,-20,4],8,'#ee8a30');line([16,-6,20,4],8,'#ee8a30');break;
 case 'owlPerch': line([-96,-14,-30,-22,70,-18,104,-34],20,'#8a5a36');oval(0,-150,72,102,C[0],C[1]);oval(0,-164,48,52,C[2],C[0]);poly([[-52,-218],[-38,-254],[-16,-222]],C[1],C[0]);poly([[52,-218],[38,-254],[16,-222]],C[1],C[0]);oval(-24,-178,17,19,'#ffffff','#e6d7ea',0,0);oval(24,-178,17,19,'#ffffff','#e6d7ea',0,0);eye(-24,-178);eye(24,-178);poly([[-8,-162],[8,-162],[0,-148]],'#ee8a30','#c56a1b');oval(-62,-144,20,48,C[1],C[0],.2);oval(62,-144,20,48,C[1],C[0],-.2);for(const[x,y]of[[-18,-118],[6,-104],[22,-126]])oval(x,y,7,5,C[1],C[1],0,0);line([-16,-52,-14,-24],7,'#ee8a30');line([16,-52,14,-24],7,'#ee8a30');break;
 case 'turtleLand': oval(0,-78,108,80,C[0],C[1]);poly([[24,-148],[70,-96],[20,-52],[-40,-84]],C[2],C[0]);poly([[-70,-120],[-16,-152],[0,-92],[-62,-84]],C[2],C[0]);line([-104,-64,104,-64],9,C[1]);oval(102,-72,34,32,C[2],C[0]);eye(112,-80);box(-72,-22,26,22,8,C[1],C[0]);box(46,-22,26,22,8,C[1],C[0]);break;
 case 'snail': oval(0,-26,110,28,C[2],C[0]);at(58,-70,0,()=>oval(14,-16,44,30,C[2],C[0]));oval(-34,-140,80,80,C[0],C[1]);{const c=ctx();c.strokeStyle=C[1];c.lineWidth=8;c.beginPath();c.arc(-34,-140,52,-.4,4.6);c.stroke();c.beginPath();c.arc(-34,-140,28,2,6.8);c.stroke();}line([86,-84,98,-128],8,C[2]);line([70,-82,64,-124],8,C[2]);eye(98,-132);eye(64,-128);break;
 case 'chick': oval(0,-62,62,58,'#f6d94a','#d9a92a');for(let i=0;i<3;i++)line([-6+i*7,-116,-10+i*12,-134],6,'#d9a92a');poly([[-10,-70],[14,-70],[2,-54]],'#ee8a30','#c56a1b');eye(-18,-86);eye(20,-86);oval(-34,-58,24,16,'#e8c53a','#c9a227',.4);oval(36,-58,24,16,'#e8c53a','#c9a227',-.4);line([-14,-8,-16,2],7,'#ee8a30');line([12,-8,14,2],7,'#ee8a30');break;
 case 'butterfly': for(const s of[-1,1]){at(s*8,-196,s*.5,()=>oval(s*52,0,56,34,C[0],C[1]));at(s*8,-150,s*-.5,()=>oval(s*44,0,44,28,C[2],C[0]));}oval(0,-168,13,44,'#00000033','#00000033',0,0);line([0,-206,-18,-238],6);line([0,-206,18,-238],6);oval(-20,-242,7,7,'#232635','#232635',0,0);oval(20,-242,7,7,'#232635','#232635',0,0);break;
 case 'ladybug': oval(0,-8,86,14,'rgba(0,0,0,.18)','rgba(0,0,0,.18)',0,0);oval(0,-52,80,64,C[0],C[1]);oval(46,-96,30,24,'#00000022','#00000022',0,0);line([0,-112,0,-14],7,'#232635');for(const[x,y]of[[-36,-78],[32,-84],[-14,-56],[44,-52],[-48,-44]])oval(x,y,11,9,'#232635','#11131c',0,0);for(const s of[-1,1]){line([s*66,-40,s*96,-28],8);line([s*70,-22,s*98,-10],8);}line([-8,-118,-20,-136],6);line([8,-118,22,-136],6);break;
 case 'beeHive': const bs=Math.sin(t*2.2)*4;for(let i=0;i<4;i++){const y=-44-i*44,w=108-i*13;oval(0,y-bs*(i*.3),w,w*.42,i%2?'#d9a92a':'#f6c12f',i%2?'#d1961a':'#b57f1e',0,0);}oval(0,-34,20,13,'#4c2b16','#2e1a0e',0,0);at(120,-150+bs*2,0,()=>{oval(0,0,24,18,'#f6c12f','#d1961a');for(const x of[-8,4])line([x,-16,x,-2],9,'#232635');oval(-6,-16,15,9,'rgba(255,255,255,.85)','rgba(230,238,250,.85)',-.5,0);oval(8,-18,13,8,'rgba(255,255,255,.85)','rgba(230,238,250,.85)',.5,0);});break;
 case 'fishBowl': oval(0,-8,96,15,'#a9a39c','#7f7974');for(const[x,y]of[[-40,-18],[0,-12],[44,-18]])oval(x,y,17,10,'#cfc8b8','#a9a39c',0,0);for(const s of[-1,1])line([s*56,-30,s*66,-84],8,'#3f9b57');{const c=ctx();c.fillStyle='rgba(170,225,250,.4)';c.beginPath();c.arc(0,-128,104,0,7);c.fill();c.lineWidth=8;c.strokeStyle=INK;c.stroke();c.beginPath();c.arc(0,-128,104,.5,2.6);c.stroke();}at(-16+Math.sin(t*1.4)*18,-128,0,()=>{oval(0,0,34,19,'#ee8a30','#c56a1b');poly([[30,0],[52,-14],[52,14]],'#ee8a30','#c56a1b');eye(-14,-3);});for(let i=0;i<3;i++){const y=-190-((t*22+i*34)%70);oval(26+Math.sin(t*3+i)*6,y,6,6,'rgba(255,255,255,.9)','rgba(220,238,250,.9)',0,0);}break;
 }}}
function aStar(cx,cy,r,rot=0){const pts=[];for(let i=0;i<10;i++){const a=rot+i*Math.PI/5,rr=i%2?r*.48:r;pts.push([cx+Math.cos(a)*rr,cy+Math.sin(a)*rr]);}return pts;}
function aHome(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'umbrella': line([0,-470,0,-40],13,'#8a5a36');line([0,-40,18,-24,18,-52],11,'#8a5a36');{const c=ctx();const p=new Path2D();p.arc(0,-470,190,Math.PI,0);for(let i=8;i>=0;i--){const x=-190+i*(380/8);p.quadraticCurveTo(x+24,-440,x+47,-470);}p.closePath();cel(p,C[0],C[1],6,-8,8);c.save();c.clip(p);c.strokeStyle=C[1];c.lineWidth=7;for(let i=-3;i<4;i++){c.beginPath();c.moveTo(0,-470);c.lineTo(i*64,-452);c.stroke();}c.restore();}line([0,-470,0,-492],12);break;
 case 'guitar': at(0,-150,-.42,()=>{oval(0,0,104,124,'#c96a2d','#9a4f1d');oval(0,-96,76,86,'#d97c36','#9a4f1d');oval(0,-58,34,34,'#2b1a10','#160b2e',0,0);box(-13,-258,26,120,6,'#8a5a36','#65402a');box(-20,-318,40,64,10,'#8a5a36','#65402a');for(const x of[-16,0,16])line([x,-310,x,-60],3,'rgba(43,26,16,.8)');box(-30,-96,60,16,6,'#4c2b16','#2e1a0e');});break;
 case 'wardrobe': box(-154,-618,308,618,14,C[0],C[1]);box(-170,-648,340,40,12,C[1],C[1]);for(const s of[-1,1]){box(s*76-64,-580,128,520,10,C[2],C[0]);oval(s*14,-300,11,11,'#f3bd32','#c98f1c',0,0);}box(-40,-618,7,618,4,'#00000022','#00000022',0,0,0);for(const s of[-1,1])box(s*118,-26,28,26,6,...woodD);break;
 case 'mirrorStand': oval(0,-348,108,154,...metal);oval(0,-348,90,134,'#cfe9f7','#8fb8cc');oval(-30,-392,26,44,'rgba(255,255,255,.75)','rgba(255,255,255,.75)',.5,0);line([0,-196,0,-52],16,...metal);for(const s of[-1,1]){line([0,-60,s*72,0],14,...metal);oval(s*76,-4,15,9,...metal,0,0);}oval(0,-510,13,13,...metal,0,0);break;
 case 'bathtub': box(-196,-196,392,150,36,'#fdf8ee','#cfd6ee');oval(0,-196,196,34,'#fdf8ee','#cfd6ee');oval(0,-200,168,24,'#7cc4ee','#4f9fd4');for(const[x,y,r]of[[-70,-222,17],[-18,-236,22],[40,-224,18],[88,-214,13]])oval(x,y,r,r,'#ffffff','#e6f2fb',0,0);for(const s of[-1,1])box(s*128,-52,36,52,8,...metal);line([150,-196,150,-268,108,-268],13,...metal);oval(96,-268,11,11,'#e34a3c','#b3242c',0,0);break;
 case 'tableFan': box(-54,-96,108,22,10,C[1],C[1]);box(-9,-232,18,140,7,...metal);at(0,-330,0,()=>{const c=ctx();c.strokeStyle=INK;c.lineWidth=9;c.beginPath();c.arc(0,0,106,0,7);c.stroke();c.strokeStyle=C[0];c.lineWidth=6;c.beginPath();c.arc(0,0,106,0,7);c.stroke();at(0,0,t*9,()=>{for(let i=0;i<3;i++)at(0,0,i*2.1,()=>oval(48,0,52,26,C[2],C[0],.5));});c.strokeStyle='rgba(70,70,90,.5)';c.lineWidth=4;for(const r of[38,66,92]){c.beginPath();c.arc(0,0,r,0,7);c.stroke();}oval(0,0,17,17,...metal,0,0);});break;
 case 'washingMachine': box(-152,-332,304,332,20,C[0],C[1]);box(-152,-332,304,64,18,C[1],C[1]);oval(-96,-300,21,21,'#39405a','#232635',0,0);for(let i=0;i<4;i++)oval(-40+i*34,-300,9,9,['#e34a3c','#f6c12f','#3f9b57','#7cc4ee'][i],'#00000022',0,0);oval(0,-168,104,104,'#39405a','#232635');oval(0,-168,84,84,'#7cc4ee','#4f9fd4');for(const[x,y,r,col]of[[-30,-190,30,'#f08fb0'],[26,-150,26,'#ffffff'],[-4,-128,22,'#f6c12f']])oval(x,y,r,r*.8,col,'#00000022',0,0);for(const s of[-1,1])box(s*116,-14,32,14,5,'#39405a','#232635');break;
 case 'vacuumCleaner': box(-130,-148,250,120,30,C[0],C[1]);box(-70,-188,120,48,16,C[1],C[1]);line([-30,-176,30,-176,8,-214],12,'#39405a');line([110,-96,196,-176,238,-96],26,'#39405a');line([110,-96,196,-176,238,-96],16,C[1]);box(150,-52,176,52,16,'#39405a','#232635');for(const s of[-1,1])oval(s*66,-8,24,24,'#39405a','#232635',0,0);break;
 case 'ironBoard': poly([[-190,-258],[120,-258],[196,-224],[120,-196],[-190,-196]],C[0],C[1]);for(const s of[-1,1]){line([s*110,-210,s*150,-16],14,...metal);line([s*110,-210,s*150,-16],7,'#8d93a3');}line([-128,-196,128,-196],10,...metal);at(60,-258,-.08,()=>{poly([[-58,0],[52,0],[70,-16],[46,-52],[-44,-52],[-66,-14]],'#7cc4ee','#4f9fd4');line([-30,-50,26,-50,18,-72,-22,-72],12,'#39405a');});break;
 case 'sewingMachine': box(-150,-64,300,64,14,C[0],C[1]);box(92,-286,58,222,18,C[0],C[1]);box(-128,-286,252,62,20,C[0],C[1]);box(-150,-252,44,188,16,C[0],C[1]);line([-128,-92,-128,-150],10,...metal);oval(-128,-88,10,8,...metal,0,0);box(-150,-84,150,22,6,C[2],C[0]);oval(20,-316,17,17,'#e34a3c','#b3242c',0,0);line([112,-286,112,-250],7,'#888');line([-30,-300,60,-300],5,'#e34a3c');break;
 case 'rockingChair': for(const s of[-1,1])line([s*86,-40,s*70,-300,s*70,-470],16,...wood);line([-86,-470,86,-470],18,...wood);for(let i=0;i<3;i++)box(-72,-452+i*70,144,34,10,...wood);box(-104,-300,208,36,12,...woodD);for(const s of[-1,1]){line([s*70,-300,s*86,-40],14,...woodD);line([s*86,-40,s*40,-6,s*-40,-2,s*-86,-8],12,...woodD);}break;
 case 'coatStand': box(-13,-560,26,560,10,...woodD);oval(0,-16,86,16,...woodD);for(let i=0;i<4;i++){const a=-2.6+i*1.05;line([0,-520,Math.cos(a)*84,-520+Math.sin(a)*64-10],13,...woodD);oval(Math.cos(a)*88,-530+Math.sin(a)*64,11,11,...wood,0,0);}at(56,-486,-.3,()=>{oval(0,-16,44,15,'#e34a3c','#b3242c');poly([[-34,-16],[34,-16],[24,-58],[-24,-58]],'#e34a3c','#b3242c');});break;
 case 'shoeRack': for(const s of[-1,1])box(s*146-13,-330,26,330,8,...wood);for(const y of[-300,-150]){box(-160,y,320,20,8,...wood);for(let i=0;i<3;i++){const x=-104+i*104;box(x,y+20,74,26,10,['#e34a3c','#30486f','#f6c12f'][i],'#00000026');oval(x+62,y+34,22,13,['#e34a3c','#30486f','#f6c12f'][i],'#00000026',0,0);}}for(const s of[-1,1])box(s*146-13,-14,26,14,6,...woodD);break;
 case 'paperLantern': line([0,-430,0,-350],8,'#39405a');box(-34,-356,68,20,8,'#39405a','#232635');oval(0,-240,94,108,C[0],C[1]);for(let i=-2;i<3;i++)line([i*34,-336+Math.abs(i)*10,i*38,-150-Math.abs(i)*8],5,C[1]);box(-26,-140,52,18,8,'#39405a','#232635');for(let i=-1;i<2;i++)line([i*12,-122,i*14,-84-Math.abs(i)*8],7,'#e34a3c');{const c=ctx(),g=c.createRadialGradient(0,-240,10,0,-240,190);g.addColorStop(0,'rgba(255,214,120,.4)');g.addColorStop(1,'rgba(255,214,120,0)');c.fillStyle=g;c.fillRect(-190,-430,380,380);}break;
 case 'bicycle': for(const s of[-1,1]){const c=ctx();c.strokeStyle=INK;c.lineWidth=11;c.beginPath();c.arc(s*154,-112,106,0,7);c.stroke();c.strokeStyle=C[0];c.lineWidth=6;c.beginPath();c.arc(s*154,-112,106,0,7);c.stroke();oval(s*154,-112,13,13,...metal,0,0);}line([-154,-112,-30,-120,-52,-252],13,C[0]);line([-52,-252,126,-238],13,C[0]);line([126,-238,154,-112],13,C[0]);line([-30,-120,126,-238],13,C[0]);line([-154,-112,126,-238],9,C[0]);box(-76,-266,56,16,8,'#39405a','#232635');line([112,-238,104,-272,80,-272],11,'#39405a');oval(-30,-120,17,17,...metal,0,0);poly([[150,-252],[196,-252],[188,-196],[158,-196]],'#c98a45','#a9713f');for(let i=0;i<3;i++)line([154,-240+i*16,192,-240+i*16],5,'#8a5a2e');break;
 case 'skateboard': at(0,-52,-.05,()=>{box(-170,-18,340,26,12,'#e34a3c','#b3242c');box(-170,-26,340,10,5,'#39405a','#232635');poly([[-170,-14],[-196,-30],[-170,-34]],'#e34a3c','#b3242c');poly([[170,-14],[196,-30],[170,-34]],'#e34a3c','#b3242c');});for(const s of[-1,1]){oval(s*118,-14,20,20,'#fdf8ee','#cfc8b8',0,0);oval(s*118,-14,8,8,'#e34a3c','#b3242c',0,0);}break;
 }}}
function aTool(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'hammer': box(-14,-208,28,208,10,...wood);box(-54,-252,108,48,12,...metal);poly([[-54,-252],[-92,-268],[-84,-222],[-54,-208]],...metal);break;
 case 'wrench': at(0,-120,.45,()=>{box(-14,-120,28,240,12,...metal);{const c=ctx();c.strokeStyle=INK;c.lineWidth=24;c.beginPath();c.arc(0,-132,30,.7,5.2);c.stroke();c.strokeStyle='#c9cdd6';c.lineWidth=14;c.beginPath();c.arc(0,-132,30,.7,5.2);c.stroke();c.beginPath();c.arc(0,128,22,0,7);c.strokeStyle=INK;c.lineWidth=20;c.stroke();c.strokeStyle='#c9cdd6';c.lineWidth=11;c.beginPath();c.arc(0,128,22,0,7);c.stroke();}});break;
 case 'handsaw': poly([[-178,-158],[118,-188],[142,-118],[-150,-102]],'#c9cdd6','#9298a6');line([-150,-104,-128,-88,-106,-102,-84,-88,-62,-100,-40,-88,-18,-99,4,-88,26,-98,48,-88,70,-97,92,-88,114,-96,134,-108],8,'#9298a6');box(104,-206,76,96,18,...woodD);oval(140,-158,20,26,'#2b1a10','#160b2e',0,0);break;
 case 'drill': box(-96,-196,176,78,20,C[0],C[1]);box(70,-182,44,50,8,...metal);poly([[114,-178],[152,-166],[114,-154]],'#39405a','#232635');box(-84,-120,54,96,14,'#39405a','#232635');box(-96,-32,78,34,8,'#232635','#11131c');line([-52,-140,-44,-128],10,'#e34a3c');for(let i=0;i<3;i++)line([-70+i*26,-196,-70+i*26,-176],6,C[1]);break;
 case 'paintRoller': box(-112,-238,224,46,20,'#bfe9ff','#7cc4ee');line([-112,-238,-112,-214],10,'#39405a');line([112,-222,150,-150,60,-96],13,...metal);at(52,-84,-.5,()=>box(-16,-52,32,104,14,'#39405a','#232635'));for(const[x,y]of[[-70,-192],[-10,-186],[52,-194]])line([x,y-20,x,y],8,'#7cc4ee');break;
 case 'ladder': for(const s of[-1,1])line([s*66,0,s*54,-430],20,...wood);for(let i=0;i<5;i++){const y=-70-i*74;line([-62+i*1,y,62-i*1,y],15,...woodD);}break;
 case 'toolbox': box(-154,-152,308,152,16,C[0],C[1]);line([-154,-104,154,-104],9,C[1]);{const c=ctx();c.lineWidth=17;c.strokeStyle=INK;c.beginPath();c.arc(0,-152,52,Math.PI,0);c.stroke();c.lineWidth=9;c.strokeStyle=C[1];c.beginPath();c.arc(0,-152,52,Math.PI,0);c.stroke();}box(-18,-118,36,36,8,...metal);for(const x of[-118,118])box(x-14,-152,28,60,7,C[1],C[1]);break;
 case 'shovel': at(0,-160,.35,()=>{line([0,-190,0,120],18,...wood);line([0,120,0,190],24,...metal);poly([[-52,180],[52,180],[34,268],[0,300],[-34,268]],'#a9b2c2','#767e8e');line([-52,196,52,196],9,'#767e8e');{const c=ctx();c.lineWidth=15;c.strokeStyle=INK;c.beginPath();c.arc(0,-196,30,Math.PI,0);c.stroke();c.strokeStyle='#b57a45';c.lineWidth=8;c.beginPath();c.arc(0,-196,30,Math.PI,0);c.stroke();}});break;
 case 'gardenRake': line([0,10,0,-330],18,...wood);line([0,10,0,-330],9,'#b57a45');box(-118,-352,236,26,10,...metal);for(let i=0;i<7;i++)line([-96+i*32,-340,-104+i*32,-272],11,...metal);break;
 case 'wateringCan': box(-112,-152,224,152,24,C[0],C[1]);poly([[-104,-128],[-176,-196],[-150,-108],[-100,-92]],C[2],C[0]);oval(-172,-182,24,15,C[0],C[1],.6);{const c=ctx();c.lineWidth=15;c.strokeStyle=INK;c.beginPath();c.arc(6,-150,62,Math.PI*1.05,Math.PI*1.95);c.stroke();c.lineWidth=8;c.strokeStyle=C[1];c.beginPath();c.arc(6,-150,62,Math.PI*1.05,Math.PI*1.95);c.stroke();}for(let i=0;i<3;i++){const y=-196-((t*20+i*16)%44);line([-182+Math.sin(t*3+i)*4,y,-186+Math.sin(t*3+i)*5,y-16],6,'#7cc4ee');}break;
 case 'backpack': box(-96,-246,192,246,44,C[0],C[1]);box(-96,-262,192,52,24,C[1],C[1]);box(-54,-128,108,96,20,C[2],C[0]);line([-54,-108,54,-108],7,'#ffffff');oval(0,-196,14,14,'#f3bd32','#c98f1c',0,0);for(const s of[-1,1]){line([s*96,-220,s*124,-160,s*110,-60],16,C[1]);}box(88,-120,34,70,12,C[1],C[1]);line([-20,-262,20,-262],12,C[1]);break;
 case 'calculator': box(-64,-202,128,202,18,'#39405a','#232635');box(-44,-178,88,36,8,'#b8e6c8','#8fd0a8');for(let i=0;i<3;i++)line([-30,-166+i*2,-6,-166+i*2],0);for(const[x,y]of[[-30,-162],[2,-160],[30,-164]])oval(x,y,5,7,'#232635','#232635',0,0);for(let r=0;r<3;r++)for(let cI=0;cI<3;cI++)box(-42+cI*30,-118+r*36,22,24,6,r==2&&cI==2?'#e34a3c':'#fdf8ee',r==2&&cI==2?'#b3242c':'#cfd6ee');break;
 case 'globe': box(-72,-18,144,18,8,...woodD);box(-10,-84,20,66,8,...metal);at(0,-252,-.18,()=>{oval(0,0,104,104,'#5fb0e8','#3d8ac2');poly([[-62,-30],[-24,-52],[6,-22],[-16,6],[-54,2]],'#3f9b57','#2c7541');poly([[28,26],[66,44],[48,78],[18,54]],'#3f9b57','#2c7541');poly([[-4,-70],[30,-62],[18,-34],[-14,-42]],'#5cb85c','#2c7541');{const c=ctx();c.strokeStyle='#8a5a36';c.lineWidth=9;c.beginPath();c.arc(0,0,118,Math.PI*.7,Math.PI*1.7);c.stroke();}});line([26,-368,40,-392],8,...metal);break;
 case 'telescope': for(const s of[-1,1])line([0,-196,s*104,0],15,...woodD);line([0,-196,0,-8],15,...woodD);at(0,-262,-.55,()=>{box(-150,-30,300,60,26,C[0],C[1]);box(118,-24,56,48,10,...metal);box(-176,-16,30,32,8,'#39405a','#232635');oval(168,0,17,22,'#bfe9ff','#7cc4ee',0,0);});oval(0,-220,18,18,...metal,0,0);break;
 case 'typewriter': box(-148,-158,296,118,16,C[0],C[1]);box(-70,-300,140,150,6,'#fdf8ee','#e6d7ea');for(let i=0;i<4;i++)line([-52,-272+i*30,(i%2?18:38),-272+i*30],6,'#8a93a3');line([-160,-168,160,-168],22,'#232635');oval(-168,-168,14,14,'#232635','#11131c',0,0);oval(168,-168,14,14,'#232635','#11131c',0,0);for(let i=0;i<8;i++)oval(-100+i*28,-96,10,10,'#fdf8ee','#cfd6ee',0,0);for(let i=0;i<7;i++)oval(-84+i*28,-66,10,10,'#fdf8ee','#cfd6ee',0,0);break;
 case 'easel': for(const s of[-1,1])line([0,-430,s*128,0],17,...wood);line([0,-430,0,-14],17,...woodD);line([-104,-120,104,-120],15,...woodD);box(-108,-368,216,224,8,'#fdf8ee','#e6d7ea');oval(52,-316,24,24,'#f6c12f','#d1961a',0,0);poly([[-108,-176],[-30,-252],[40,-200],[108,-216],[108,-144],[-108,-144]],'#7cc4ee','#4f9fd4');poly([[-108,-158],[0,-196],[108,-168],[108,-144],[-108,-144]],'#3f9b57','#2c7541');break;
 }}}
function aMagic(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'magicWand': line([-92,-26,66,-204],15,'#8a5a36');line([-92,-26,66,-204],7,'#b57a45');poly(aStar(86,-228,36,.3),'#f6c12f','#d1961a');for(const[x,y,s]of[[150,-180,13],[40,-272,11],[128,-268,9]])poly(aStar(x,y,s,.4),'#ffffff','#e6f2fb');break;
 case 'crystalBall': poly([[-64,-34],[64,-34],[44,0],[-44,0]],'#7d55b5','#5d3d8d');box(-16,-72,32,40,8,'#5d3d8d','#3f2a66');oval(0,-158,84,84,'rgba(190,220,255,.4)','rgba(120,160,220,.5)');{const c=ctx();c.strokeStyle='rgba(180,140,255,.85)';c.lineWidth=9;c.beginPath();c.arc(0,-158,44,.4,3.4);c.stroke();c.beginPath();c.arc(0,-158,24,2.4,5.6);c.stroke();}oval(-28,-196,16,9,'rgba(255,255,255,.9)','rgba(255,255,255,.9)',.6,0);break;
 case 'potionBottle': oval(0,-104,86,86,'rgba(190,230,250,.5)','rgba(120,170,200,.5)');oval(0,-72,68,52,C[0],C[1]);box(-20,-214,40,72,10,'rgba(190,230,250,.5)','rgba(120,170,200,.5)');box(-17,-234,34,26,8,'#c98a45','#a9713f');for(let i=0;i<3;i++){const y=-118-((t*16+i*26)%56);oval(-22+i*20,y,7,7,'rgba(255,255,255,.85)','rgba(255,255,255,.85)',0,0);}box(-24,-104,48,30,7,'#fdf8ee','#e6d7ea');poly(aStar(0,-89,11,.3),'#e34a3c','#b3242c');break;
 case 'spellBook': box(-88,-190,192,190,12,C[1],C[0]);box(-72,-172,168,172,8,'#fdf8ee','#e6d7ea');box(-96,-196,26,196,10,C[0],C[1]);poly(aStar(14,-98,34,.2),'#f6c12f','#d1961a');for(const[x,y]of[[-52,-160],[64,-160],[-52,-28],[64,-28]])oval(x,y,7,7,'#f6c12f','#d1961a',0,0);box(66,-112,30,22,6,...metal);break;
 case 'wizardHat': poly([[-92,-118],[92,-118],[26,-316],[74,-344],[-16,-288],[-34,-210]],C[0],C[1]);oval(0,-112,150,26,C[1],C[0]);box(-58,-158,116,34,10,C[1],C[1]);for(const[x,y]of[[-30,-214],[28,-250],[-8,-178]])poly(aStar(x,y,13,.3),'#f6c12f','#d1961a');break;
 case 'treasureMap': {const c=ctx();const p=new Path2D();p.moveTo(-150,-210);p.quadraticCurveTo(-60,-244,0,-218);p.quadraticCurveTo(80,-192,150,-224);p.quadraticCurveTo(168,-120,140,-40);p.quadraticCurveTo(40,-8,-50,-36);p.quadraticCurveTo(-130,-60,-150,-140);p.closePath();cel(p,'#ecd9a8','#c9a86a',5,-6,8);c.save();c.clip(p);c.setLineDash([2,12]);c.strokeStyle='#8a5a2e';c.lineWidth=8;c.lineCap='round';c.beginPath();c.moveTo(-110,-180);c.quadraticCurveTo(-30,-120,10,-150);c.quadraticCurveTo(60,-176,92,-110);c.stroke();c.restore();}line([84,-118,104,-98],9,'#e34a3c');line([104,-118,84,-98],9,'#e34a3c');poly(aStar(-116,-186,17,.2),'#8a5a2e','#65402a');for(const s of[-1,1]){box(s*150-10,-210,20,190,9,'#d9b877','#b57a45');}break;
 case 'fireflyJar': box(-66,-214,132,214,24,'rgba(190,230,250,.4)','rgba(120,170,200,.45)');box(-74,-238,148,28,10,'#39405a','#232635');for(const x of[-36,0,36])oval(x,-224,6,6,'#232635','#11131c',0,0);for(let i=0;i<7;i++){const x=-44+((i*37)%88),y=-70-((i*53)%110),a=.35+.65*Math.abs(Math.sin(t*2.4+i*1.7));oval(x,y,8,8,'rgba(235,255,160,'+a+')','rgba(235,255,160,'+a+')',0,0);}for(let i=0;i<4;i++)line([-40+i*24,-8,-34+i*26,-44],7,'#3f9b57');break;
 case 'moonLamp': box(-70,-24,140,24,10,...woodD);box(-10,-84,20,60,8,...metal);{const c=ctx();const p=new Path2D();p.arc(0,-176,86,.6,5.4);p.arc(30,-176,70,5.2,.8,true);p.closePath();cel(p,'#ffe9a8','#e8c53a',5,-6,8);const g=c.createRadialGradient(0,-176,8,0,-176,150);g.addColorStop(0,'rgba(255,226,140,.4)');g.addColorStop(1,'rgba(255,226,140,0)');c.fillStyle=g;c.fillRect(-150,-326,300,300);}for(const[x,y]of[[-92,-120],[96,-150],[-70,-230]])poly(aStar(x,y,11,.3),'#ffffff','#e6f2fb');break;
 case 'starLamp': box(-64,-24,128,24,10,...woodD);box(-9,-78,18,54,8,...metal);poly(aStar(0,-176,88,.15),'#f6c12f','#d1961a');{const c=ctx(),g=c.createRadialGradient(0,-176,8,0,-176,150);g.addColorStop(0,'rgba(255,214,120,.45)');g.addColorStop(1,'rgba(255,214,120,0)');c.fillStyle=g;c.fillRect(-150,-326,300,300);}oval(0,-176,20,20,'#fff3d6','#f6c12f',0,0);break;
 case 'magicCauldron': for(let i=0;i<3;i++){const s=1+Math.sin(t*13+i*2)*.16;oval(-40+i*42,-96,20,30*s,'#ff8a30','#e4502f',0,0);oval(-40+i*42,-92,10,18*s,'#ffd34d','#f6a52f',0,0);}for(const s of[-1,1])box(s*92-14,-44,28,44,8,'#232635','#11131c');oval(0,-150,122,102,'#343a52','#232635');oval(0,-196,122,30,'#5cb85c','#3f9b57');for(let i=0;i<4;i++){const y=-206-((t*18+i*22)%36);oval(-66+i*40,y,11,11,'rgba(190,255,170,.9)','rgba(120,220,90,.9)',0,0);}line([36,-196,96,-288],13,'#8a5a36');oval(104,-296,17,12,'#8a5a36','#65402a',.6);{const c=ctx();c.lineWidth=13;c.strokeStyle=INK;c.beginPath();c.arc(-118,-170,26,.4,2.8);c.stroke();c.beginPath();c.arc(118,-170,26,.3,2.7);c.stroke();}break;
 }}}
function aTech(k,d){return(o,t)=>{const C=P(o,d);switch(k){
 case 'tablet': box(-86,-214,172,214,22,'#39405a','#232635');box(-68,-192,136,170,12,'#8fd0f4','#5fb0ea');poly([[-22,-96],[26,-70],[-22,-44]],'#ffffff','#e6f2fb');for(let i=0;i<3;i++)line([-48,-164+i*22,44-i*14,-164+i*22],6,'rgba(255,255,255,.85)');oval(0,-14,10,10,'#fdf8ee','#cfd6ee',0,0);break;
 case 'gameConsole': poly([[-150,-96],[-96,-150],[96,-150],[150,-96],[128,-28],[84,-30],[84,-96],[-84,-96],[-84,-30],[-128,-28]],C[0],C[1]);box(-38,-142,76,44,10,'#232635','#11131c');line([-56,-120,56,-120],7,'#7cc4ee');box(-128,-128,34,12,5,'#232635','#11131c');box(-112,-144,12,34,5,'#232635','#11131c');for(const[x,y,col]of[[96,-128,'#e34a3c'],[122,-112,'#f6c12f'],[96,-96,'#3f9b57'],[70,-112,'#7cc4ee']])oval(x,y,11,11,col,'#00000022',0,0);oval(-64,-112,15,15,'#232635','#11131c',0,0);oval(48,-108,13,13,'#232635','#11131c',0,0);break;
 case 'vrHeadset': box(-152,-196,304,126,52,C[0],C[1]);poly([[-118,-178],[118,-178],[96,-104],[-96,-104]],'#39405a','#232635');line([-70,-166,10,-116],14,'rgba(190,230,255,.75)');for(const s of[-1,1]){line([s*150,-150,s*196,-128],18,C[1]);oval(s*58,-186,8,8,'#7cc4ee','#7cc4ee',0,0);}box(-40,-96,80,26,10,C[1],C[1]);break;
 case 'robotToy': line([0,-336,0,-296],9,...metal);oval(0,-344,12,12,Math.sin(t*4)>0?'#e34a3c':'#7a241b',Math.sin(t*4)>0?'#b3242c':'#5a1a13',0,0);box(-78,-298,156,128,20,'#c9cdd6','#9298a6');for(const s of[-1,1])oval(s*86,-232,15,15,'#e34a3c','#b3242c',0,0);oval(-30,-244,15,18,'#232635','#11131c',0,0);oval(30,-244,15,18,'#232635','#11131c',0,0);oval(-30,-248,6,7,'#7cc4ee','#7cc4ee',0,0);oval(30,-248,6,7,'#7cc4ee','#7cc4ee',0,0);for(let i=0;i<3;i++)line([-22,-196+i*12,22,-196+i*12],6,'#39405a');box(-58,-168,116,106,16,C[0],C[1]);for(const[x,y,col]of[[-28,-140,'#e34a3c'],[0,-140,'#f6c12f'],[28,-140,'#3f9b57']])oval(x,y,10,10,col,'#00000022',0,0);for(const s of[-1,1]){line([s*58,-140,s*96,-96],16,...metal);oval(s*102,-86,15,15,'#39405a','#232635',0,0);}for(const s of[-1,1]){box(s*44-17,-66,34,44,10,'#39405a','#232635');box(s*44-24,-24,48,22,9,'#232635','#11131c');}break;
 case 'drone': for(const[dx,dy]of[[-118,-196],[118,-196],[-118,-96],[118,-96]]){line([0,-146,dx,dy],13,'#39405a');at(dx,dy,t*18,()=>{oval(-34,0,36,9,'rgba(70,70,90,.75)','rgba(70,70,90,.75)',0,0);oval(34,0,36,9,'rgba(70,70,90,.75)','rgba(70,70,90,.75)',0,0);});oval(dx,dy,12,12,'#39405a','#232635',0,0);}oval(0,-146,56,30,C[0],C[1]);oval(0,-118,17,17,'#232635','#11131c',0,0);oval(18,-140,8,8,Math.sin(t*5)>0?'#3f9b57':'#1e5630','#1e5630',0,0);oval(-18,-140,8,8,Math.sin(t*5+2)>0?'#e34a3c':'#7a1a12','#7a1a12',0,0);line([-26,-120,-34,-84],9,'#39405a');line([26,-120,34,-84],9,'#39405a');break;
 case 'trafficLight': box(-12,-420,24,420,8,...metal);box(-62,-30,124,26,10,...metal);box(-46,-452,92,300,24,'#39405a','#232635');const cols=['#e34a3c','#ffb14a','#3f9b57'];for(let i=0;i<3;i++){const y=-398+i*100;oval(0,y,30,30,i==0?cols[0]:'#565f7d',i==0?'#b3242c':'#39405a',0,0);box(-44,y-26,88,10,4,'#232635','#11131c');}break;
 case 'arrowSign': box(-11,-330,22,330,9,...woodD);poly([[-130,-300],[70,-300],[130,-262],[70,-224],[-130,-224]],C[0],C[1]);txt('GO',-20,-260,58,'#ffffff');for(const x of[-104,44])oval(x,-262,8,8,'#39405a','#232635',0,0);box(-30,-16,60,16,7,...woodD);break;
 case 'videoCamera': box(-152,-216,304,142,18,'#39405a','#232635');poly([[150,-206],[196,-186],[196,-104],[150,-88]],'#232635','#11131c');oval(196,-145,15,44,'#7cc4ee','#4f9fd4',0,0);box(-118,-252,120,38,10,'#232635','#11131c');line([-40,-216,-40,-252],12,'#232635');box(-152,-216,304,20,8,C[0],C[1]);oval(-118,-128,13,13,Math.sin(t*4)>0?'#e34a3c':'#7a241b',Math.sin(t*4)>0?'#b3242c':'#5a1a13',0,0);for(let i=0;i<3;i++)line([-60+i*26,-246,-60+i*26,-222],8,...metal);break;
 }}}
Object.assign(PROPS,{
 // FOOD & DRINK (25)
 icecream:aFood('ice','pink'), donut:aFood('donut','pink'), burger:aFood('burger','orange'), pizzaSlice:aFood('pizza','yellow'),
 cupcake:aFood('cupcake','purple'), popcorn:aFood('popcorn','red'), lollipop:aFood('lollipop','pink'), candyJar:aFood('jar','teal'),
 croissant:aFood('croissant','orange'), pretzel:aFood('pretzel','brown'), waffle:aFood('waffle','orange'), sandwich:aFood('sandwich','green'),
 teapot:aDrink('teapot','teal'), juiceBox:aDrink('juice','orange'), sodaCan:aDrink('can','red'), espressoMachine:aDrink('espresso','navy'),
 milkBottle:aDrink('milk','white'), kettle:aDrink('kettle','grey'),
 watermelon:aFruit('watermelon','green'), pineapple:aFruit('pineapple','yellow'), grapes:aFruit('grapes','purple'),
 pear:aFruit('pear','green'), bananaBunch:aFruit('banana','yellow'), strawberry:aFruit('strawberry','red'), avocado:aFruit('avocado','green'),
 // PLANTS (13)
 sunflower:aPlant('sunflower','green'), mushroom:aPlant('mushroom','red'), cactus:aPlant('cactus','green'), palmTree:aPlant('palmTree','green'),
 bamboo:aPlant('bamboo','green'), lotus:aPlant('lotus','pink'), bonsai:aPlant('bonsai','teal'), flowerPot:aPlant('flowerPot','orange'),
 grassTuft:aPlant('grassTuft','green'), pebblePile:aPlant('pebblePile','grey'), pinecone:aPlant('pinecone','brown'),
 acorn:aPlant('acorn','brown'), vinePatch:aPlant('vinePatch','green'),
 // ANIMALS (12)
 catSit:aAnimal('catSit','orange'), dogSit:aAnimal('dogSit','yellow'), bunny:aAnimal('bunny','white'), duckling:aAnimal('duckling','yellow'),
 owlPerch:aAnimal('owlPerch','brown'), turtleLand:aAnimal('turtleLand','green'), snail:aAnimal('snail','pink'), chick:aAnimal('chick','yellow'),
 butterfly:aAnimal('butterfly','purple'), ladybug:aAnimal('ladybug','red'), beeHive:aAnimal('beeHive','yellow'), fishBowl:aAnimal('fishBowl','teal'),
 // HOME & LEISURE (16)
 umbrella:aHome('umbrella','red'), guitar:aHome('guitar','brown'), wardrobe:aHome('wardrobe','teal'), mirrorStand:aHome('mirrorStand','grey'),
 bathtub:aHome('bathtub','teal'), tableFan:aHome('tableFan','teal'), washingMachine:aHome('washingMachine','white'), vacuumCleaner:aHome('vacuumCleaner','purple'),
 ironBoard:aHome('ironBoard','teal'), sewingMachine:aHome('sewingMachine','purple'), rockingChair:aHome('rockingChair','brown'), coatStand:aHome('coatStand','brown'),
 shoeRack:aHome('shoeRack','brown'), paperLantern:aHome('paperLantern','orange'), bicycle:aHome('bicycle','red'), skateboard:aHome('skateboard','red'),
 // TOOLS, WORK & SCHOOL (16)
 hammer:aTool('hammer','grey'), wrench:aTool('wrench','grey'), handsaw:aTool('handsaw','grey'), drill:aTool('drill','teal'),
 paintRoller:aTool('paintRoller','grey'), ladder:aTool('ladder','brown'), toolbox:aTool('toolbox','red'), shovel:aTool('shovel','grey'),
 gardenRake:aTool('gardenRake','grey'), wateringCan:aTool('wateringCan','teal'), backpack:aTool('backpack','purple'), calculator:aTool('calculator','grey'),
 globe:aTool('globe','grey'), telescope:aTool('telescope','navy'), typewriter:aTool('typewriter','teal'), easel:aTool('easel','brown'),
 // FANTASY & MAGIC (10)
 magicWand:aMagic('magicWand','yellow'), crystalBall:aMagic('crystalBall','purple'), potionBottle:aMagic('potionBottle','purple'), spellBook:aMagic('spellBook','purple'),
 wizardHat:aMagic('wizardHat','purple'), treasureMap:aMagic('treasureMap','brown'), fireflyJar:aMagic('fireflyJar','green'), moonLamp:aMagic('moonLamp','yellow'),
 starLamp:aMagic('starLamp','yellow'), magicCauldron:aMagic('magicCauldron','grey'),
 // TECH & SIGNS (8)
 tablet:aTech('tablet','grey'), gameConsole:aTech('gameConsole','purple'), vrHeadset:aTech('vrHeadset','navy'), robotToy:aTech('robotToy','teal'),
 drone:aTech('drone','grey'), trafficLight:aTech('trafficLight','grey'), arrowSign:aTech('arrowSign','teal'), videoCamera:aTech('videoCamera','red')
});
// ===== ASSETS100 END =====
// ===== SCENES100 BEGIN (vehicles) =====
const vWheel=(x,y,r,o,t)=>{oval(x,y,r,r,'#35363f','#22232b');oval(x,y,r*.55,r*.55,...metal);if(o.moving)spin(x,y,r*.78,t||0,6);};
const vGlass=pts=>poly(pts,'#bfe6fa','#8cc6e6');
function aCar(o,t,v={}){const C=P(o,v.def||'red'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*30)*(o.moving?2:0));
 if(v.sport){
  const p=new Path2D();p.moveTo(-580,-120);p.lineTo(-560,-250);p.quadraticCurveTo(-540,-302,-420,-308);p.lineTo(-180,-362);p.quadraticCurveTo(-120,-365,-60,-402);p.lineTo(240,-402);p.quadraticCurveTo(345,-400,425,-332);p.lineTo(572,-242);p.quadraticCurveTo(602,-200,590,-120);p.closePath();cel(p,C[0],C[1],14,-14);
  vGlass([[-235,-325],[-118,-342],[65,-342],[155,-325]]);
  line([-70,-332,-70,-160],6);line([120,-262,305,-262],12,C[1]);line([-60,-300,60,-300],11);
  line([-512,-285,-548,-368],13);line([-512,-285,-548,-368],6,'#8d93a3');box(-628,-408,185,42,13,C[1],C[0],5,-5,7);
 }else if(v.conv){
  const p=new Path2D();p.moveTo(-570,-120);p.lineTo(-570,-280);p.quadraticCurveTo(-560,-332,-440,-338);p.lineTo(-305,-338);p.lineTo(-242,-432);p.quadraticCurveTo(-226,-458,-180,-458);p.lineTo(-42,-458);p.lineTo(-10,-338);p.lineTo(285,-333);p.quadraticCurveTo(522,-328,566,-242);p.lineTo(576,-120);p.closePath();cel(p,C[0],C[1],14,-14);
  box(-525,-402,245,82,32,C[1],C[0],6,-6,7);
  vGlass([[-198,-448],[-62,-448],[-36,-348],[-172,-348]]);
  box(-125,-332,92,112,16,'#5a3a26','#3d2716',4,-4,6);box(55,-332,92,112,16,'#5a3a26','#3d2716',4,-4,6);
  line([-28,-298,42,-298],11);
 }else{
  const p=new Path2D();p.moveTo(-560,-110);p.lineTo(-560,-270);p.quadraticCurveTo(-550,-330,-430,-335);p.lineTo(-300,-500);p.quadraticCurveTo(-270,-540,-200,-540);p.lineTo(120,-540);p.quadraticCurveTo(180,-540,220,-490);p.lineTo(340,-340);p.quadraticCurveTo(550,-320,570,-230);p.lineTo(570,-110);p.closePath();cel(p,C[0],C[1],14,-14);
  vGlass([[-370,-345],[-262,-490],[-60,-490],[-60,-345]]);
  vGlass([[-26,-345],[-26,-490],[120,-490],[270,-345]]);
  line([-43,-340,-43,-120],6);line([-20,-290,42,-290],11);line([152,-290,218,-290],11);
 }
 oval(545,-238,26,32,'#fff3bd','#f0cf6a');box(-574,-274,30,62,8,'#d63b34','#a02323');
 if(v.taxi){for(let i=0;i<9;i++)box(-432+i*52,-302,44,34,4,i%2?'#ffffff':'#2b2c38',i%2?'#d9d3e2':'#1b1c26',2,-2,4);box(-88,-620,176,66,12,'#ffffff','#d9d3e2',3,-3,6);txt('TAXI',0,-586,42,'#160b2e');}
 if(v.police){const bl=Math.sin((t||0)*7)>0;box(-152,-594,142,48,10,bl?'#e4302f':'#8f1f24',bl?'#b3242c':'#6e181d',3,-3,6);box(-10,-594,142,48,10,bl?'#2d6fe4':'#1d4488',bl?'#2456ad':'#16335f',3,-3,6);box(-255,-302,185,54,8,'#ffffff','#d9d3e2',3,-3,5);txt('POLICE',-162,-264,34,'#24365a');}
 c.restore();
 if(v.sport){vWheel(-362,-100,98,o,t);vWheel(362,-100,98,o,t);}else{vWheel(-330,-96,104,o,t);vWheel(340,-96,104,o,t);}
}
function aPickup(o,t){const C=P(o,'teal'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*30)*(o.moving?2:0));
 box(-580,-388,430,253,14,C[0],C[1]);
 box(-548,-374,366,62,10,'#2b2c38','#1b1c26',3,-3,6);
 line([-580,-302,-150,-302],8,C[1]);
 box(-150,-478,340,343,20,C[0],C[1]);
 vGlass([[-110,-452],[62,-452],[112,-348],[-70,-348]]);
 box(190,-348,340,213,16,C[0],C[1]);
 box(-163,-182,702,38,10,'#39405a','#232635',3,-3,6);
 box(514,-332,44,96,8,'#8d93a3','#6a7080',3,-3,6);
 oval(550,-278,24,30,'#fff3bd','#f0cf6a');box(-598,-292,28,64,8,'#d63b34','#a02323');
 line([-60,-340,-60,-140],6,C[1]);line([-32,-316,36,-316],11);
 box(532,-212,62,46,9,...metal);
 c.restore();vWheel(-385,-112,104,o,t);vWheel(355,-112,104,o,t);}
function aVan(o,t,v={}){const C=P(o,v.def||'yellow'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*30)*(o.moving?2:0));
 box(-560,-608,770,473,18,C[0],C[1]);
 box(210,-448,310,313,18,C[0],C[1]);
 vGlass([[362,-422],[498,-422],[498,-302],[412,-302]]);
 line([240,-302,240,-140],6,C[1]);
 box(-560,-338,770,46,6,v.stripe||'#2b8f8c',v.stripeD||'#1f6c6b',3,-3,6);
 if(v.cross){txt('AMBULANCE',-177,-548,36,'#b3242c');box(-194,-482,28,102,5,'#e4302f','#b3242c',0,0,0);box(-224,-452,88,28,5,'#e4302f','#b3242c',0,0,0);}
 else txt(o.text||'DELIVER',-177,-458,70,'#24365a');
 oval(514,-278,24,30,'#fff3bd','#f0cf6a');box(522,-218,46,60,8,...metal);
 c.restore();vWheel(-360,-102,102,o,t);vWheel(335,-102,102,o,t);}
function aFire(o,t){const C=P(o,'red'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*30)*(o.moving?2:0));
 box(-620,-528,910,393,16,C[0],C[1]);
 box(290,-488,330,353,16,C[0],C[1]);
 vGlass([[325,-462],[482,-462],[542,-338],[325,-338]]);
 box(-620,-308,910,42,6,'#f6c12f','#d1961a',3,-3,6);
 for(const x of[-440,-260,-80,100])line([x,-508,x,-202],7,C[1]);
 txt(o.text||'FIRE',-185,-398,56,'#ffd94a');
 box(-602,-600,872,20,8,...metal);box(-602,-558,872,16,8,...metal);
 for(let x=-588;x<258;x+=68)box(x,-600,16,58,3,...metal,2,-2,4);
 const bl=Math.sin((t||0)*7)>0;box(332,-540,86,42,10,bl?'#e4302f':'#8f1f24',bl?'#b3242c':'#6e181d',3,-3,6);box(432,-540,86,42,10,bl?'#fff3bd':'#8a7a3a',bl?'#f0cf6a':'#6e5f2c',3,-3,6);
 oval(610,-282,24,30,'#fff3bd','#f0cf6a');box(624,-218,44,64,8,...metal);
 c.restore();vWheel(-440,-108,106,o,t);vWheel(430,-108,106,o,t);}
function aMotorcycle(o,t){const C=P(o,'red'),c=ctx(),bob=Math.sin((t||0)*28)*(o.moving?2.5:0);c.save();c.translate(0,bob);
 vWheel(-255,-96,96,o,t);vWheel(255,-96,96,o,t);
 line([-255,-96,-30,-250],20,'#39405a');line([-30,-250,150,-235],18,'#39405a');
 line([255,-96,200,-315],15,'#8d93a3');line([200,-315,240,-365],13);line([240,-365,272,-335],11);
 at(35,-282,.18,()=>oval(0,0,118,44,C[0],C[1]));
 box(-185,-312,165,36,14,'#2b2c38','#1b1c26',4,-4,7);
 box(-70,-205,135,95,12,...metal);
 line([-190,-125,150,-108],15,'#8d93a3');line([-190,-125,150,-108],6,'#39405a');
 oval(262,-302,26,31,'#fff3bd','#f0cf6a');
 line([-342,-152,-255,-216,-148,-166],13,C[0]);
 line([172,-216,242,-152],10,C[1]);
 if(o.rider){const ch=typeof o.rider=='string'?CAST[o.rider]:o.rider,C2=ch?PAL[ch.topC||'red']:PAL.red,P2=ch?PAL[ch.pant||'jeans']:PAL.jeans,SK=ch&&PAL[ch.skin]?PAL[ch.skin][0]:'#f2b98a';
  line([-45,-305,5,-465],62,C2[0]);line([-37,-308,15,-456],20,C2[1]);
  line([8,-440,105,-398],26,C2[0]);line([105,-398,228,-362],21,C2[0]);oval(233,-360,19,15,'#2b2c38','#1b1c26');
  line([-40,-298,58,-238],29,P2[0]);line([58,-238,42,-122],23,P2[0]);line([42,-122,98,-108],19,INK);
  oval(38,-538,60,66,SK,'#d99a68');
  const p=new Path2D();p.moveTo(-28,-545);p.quadraticCurveTo(38,-626,104,-545);p.quadraticCurveTo(38,-518,-28,-545);p.closePath();cel(p,'#e4302f','#b3242c',6,-5);
  box(58,-582,54,20,9,'#bfe6fa','#8cc6e6',2,-2,5);}
 c.restore();}
function aTrain(o,t){const C=P(o,'green'),c=ctx();
 vWheel(-390,-118,116,o,t);vWheel(-150,-118,116,o,t);vWheel(330,-72,66,o,t);vWheel(495,-72,66,o,t);
 c.save();c.translate(0,Math.sin((t||0)*24)*(o.moving?2:0));
 box(-230,-405,650,205,64,'#39405a','#232635',10,-10);
 oval(425,-302,88,96,'#2b2c38','#14161f');
 box(335,-525,72,140,9,'#2b2c38','#14161f',4,-4,7);box(318,-562,106,44,12,'#2b2c38','#14161f',4,-4,7);
 oval(110,-412,62,44,'#c9930a','#8a5a12');box(185,-472,26,66,6,'#c9930a','#8a5a12',3,-3,6);
 box(-565,-565,345,430,14,C[0],C[1]);
 vGlass([[-525,-525],[-405,-525],[-405,-385],[-525,-385]]);
 box(-595,-608,405,46,14,C[1],C[0]);
 line([-225,-315,412,-315],11,'#f3bd32');
 box(-585,-214,1215,38,9,'#2b2c38','#14161f',4,-4,7);
 poly([[634,-177],[480,-177],[624,-40]],'#b3242c','#8f1f24');
 box(460,-398,46,62,9,'#f3bd32','#c98f1c',3,-3,6);oval(483,-367,15,19,'#fff3bd','#f0cf6a',0,4);
 c.restore();
 if(o.moving)for(let i=0;i<3;i++){const pu=(((t||0)*.45+i*.33)%1);oval(372+Math.sin((t||0)*2+i*2.4)*20*pu,-590-pu*150,17+pu*30,13+pu*22,'rgba(220,226,238,'+(0.6*(1-pu))+')','rgba(220,226,238,'+(0.6*(1-pu))+')',0,0);}}
function aTram(o,t){const C=P(o,'teal'),c=ctx();
 vWheel(-320,-92,82,o,t);vWheel(320,-92,82,o,t);
 c.save();c.translate(0,Math.sin((t||0)*26)*(o.moving?1.6:0));
 box(-545,-560,1090,430,26,C[0],C[1]);
 box(-475,-648,950,94,44,'#8d93a3','#6a7080',8,-8);
 line([0,-648,-85,-738],10,INK);line([-85,-738,95,-738],10);line([95,-738,0,-648],10);line([-720,-742,720,-742],5,'#39405a');
 for(let i=0;i<5;i++)box(-475+i*198,-505,158,175,12,'#bfe6fa','#8cc6e6',3,-3,6);
 box(-545,-310,1090,36,6,'#f6efe2','#d9d3e2',3,-3,6);
 line([-95,-330,-95,-140],7,C[1]);line([95,-330,95,-140],7,C[1]);
 oval(540,-300,22,28,'#fff3bd','#f0cf6a');box(548,-362,26,72,8,'#d63b34','#a02323');
 box(-545,-170,1090,46,9,'#2b2c38','#1b1c26',4,-4,7);
 c.restore();}
function aRowboat(o,t){at(0,Math.sin((t||0)*1.7)*7,Math.sin((t||0)*1.1)*.015,()=>{
 const p=new Path2D();p.moveTo(-505,-205);p.quadraticCurveTo(-440,-35,-140,-26);p.lineTo(170,-26);p.quadraticCurveTo(440,-35,505,-205);p.closePath();cel(p,...wood,12,-10);
 oval(0,-208,455,30,'#8a5a36','#65402a');
 box(-240,-250,190,28,9,...woodD);box(50,-250,190,28,9,...woodD);
 at(150,-228,.65,()=>{line([0,0,270,0],12,woodD[0]);oval(292,0,44,17,...wood);});
 at(-120,-230,-.5,()=>{line([0,0,240,0],12,woodD[0]);oval(260,0,40,16,...wood);});
 line([-430,-6,-230,-6],9,'#7cc4ee');line([180,-10,380,-10],9,'#7cc4ee');});}
function aSailboat(o,t){const C=P(o,'red');at(0,Math.sin((t||0)*1.6)*8,Math.sin((t||0)*1.05)*.02,()=>{
 poly([[10,-578],[-262,-252],[10,-252]],'#ffffff','#d9d3e2');
 poly([[14,-555],[298,-252],[14,-252]],'#fff3bd','#ecd9a0');
 line([0,-185,0,-605],14,woodD[0]);
 line([0,-248,-255,-248],10,woodD[0]);
 line([0,-598,-408,-182],4,'#39405a');line([0,-598,408,-182],4,'#39405a');
 poly([[0,-605],[72,-583],[0,-560]],'#e4302f','#b3242c');
 const p=new Path2D();p.moveTo(-425,-175);p.quadraticCurveTo(-355,-32,-120,-24);p.lineTo(150,-24);p.quadraticCurveTo(355,-32,425,-175);p.closePath();cel(p,C[0],C[1],12,-10);
 line([-425,-178,425,-178],13,C[1]);
 for(const x of[-140,-50,50,140])oval(x,-108,15,15,...metal,0,5);});}
function aAirplane(o,t){const C=P(o,'white'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*20)*(o.moving?2:0));
 poly([[-578,-338],[-475,-478],[-368,-458],[-348,-335]],C[1],C[0]);
 poly([[-628,-318],[-515,-292],[-540,-252],[-632,-272]],C[1],C[0]);
 const p=new Path2D();p.moveTo(-615,-332);p.quadraticCurveTo(-200,-432,370,-408);p.quadraticCurveTo(648,-385,650,-322);p.quadraticCurveTo(642,-268,365,-243);p.quadraticCurveTo(-200,-218,-615,-332);p.closePath();cel(p,C[0],C[1],14,-12);
 line([-430,-292,540,-292],14,C[1]);
 for(let i=0;i<6;i++)oval(-60+i*64,-338,20,15,'#bfe6fa','#8cc6e6',0,5);
 oval(438,-348,54,27,'#bfe6fa','#8cc6e6',0,6);
 poly([[55,-252],[335,-268],[262,-66],[18,-50]],C[1],C[0]);
 line([120,-238,120,-72],11);line([470,-262,470,-64],10);
 oval(120,-48,44,44,'#35363f','#22232b');oval(120,-48,22,22,...metal,0,4);
 oval(470,-42,36,36,'#35363f','#22232b');oval(470,-42,18,18,...metal,0,4);
 at(652,-322,o.moving?(t||0)*22:.5,()=>{box(-11,-155,22,310,10,'#39405a','#232635',2,-2,6);});oval(652,-322,27,27,'#e4302f','#b3242c');
 c.restore();}
function aHelicopter(o,t){const C=P(o,'orange'),c=ctx();c.save();c.translate(0,Math.sin((t||0)*9)*(o.moving?4:1.5));
 poly([[-150,-365],[-585,-398],[-585,-342],[-160,-302]],C[1],C[0]);
 poly([[-592,-400],[-532,-478],[-502,-338]],C[1],C[0]);
 at(-562,-408,o.moving?(t||0)*24:.6,()=>box(-7,-72,14,144,7,'#39405a','#232635',2,-2,6));
 oval(60,-322,242,148,C[0],C[1]);
 poly([[150,-408],[278,-342],[256,-248],[118,-262]],'#bfe6fa','#8cc6e6',6,-6,7);
 box(-135,-412,150,192,20,C[2],C[0],4,-4,5);
 line([-190,-302,285,-302],15,C[1]);
 box(-32,-492,64,58,9,'#39405a','#232635',3,-3,6);
 at(0,-502,Math.sin((t||0)*15)*.07,()=>box(-465,-9,930,17,8,'#2b2c38','#14161f',2,-2,6));oval(0,-502,23,17,...metal,0,5);
 line([-85,-232,-125,-152],11);line([185,-242,225,-152],11);line([-190,-148,315,-148],14);line([315,-148,358,-182],12);
 oval(-565,-368,13,13,'#e4302f','#b3242c',0,4);
 c.restore();}
function aBalloon(o,t){const C=P(o,'purple'),c=ctx();at(0,Math.sin((t||0)*1.2)*10,Math.sin((t||0)*.8)*.02,()=>{
 const p=new Path2D();p.moveTo(0,-765);p.bezierCurveTo(245,-765,305,-565,252,-402);p.bezierCurveTo(218,-292,122,-242,60,-226);p.lineTo(-60,-226);p.bezierCurveTo(-122,-242,-218,-292,-252,-402);p.bezierCurveTo(-305,-565,-245,-765,0,-765);p.closePath();
 cel(p,C[0],C[1],14,-12);
 c.save();c.clip(p);c.globalAlpha=.5;c.fillStyle=C[1];for(const x of[-210,-95,60])c.fillRect(x,-782,58,575);c.globalAlpha=1;oval(-115,-565,58,155,'rgba(255,255,255,.28)','rgba(255,255,255,.28)',.15,0);c.restore();
 oval(0,-756,56,20,C[1],C[0],0,6);
 const fl=10+Math.sin((t||0)*18)*7;poly([[-15,-208],[0,-248-fl],[15,-208]],'#f28a2e','#e4502f');
 box(-26,-212,52,28,7,'#39405a','#232635',3,-3,6);
 line([-56,-226,-82,-154],7);line([56,-226,82,-154],7);line([-20,-226,-30,-154],6);line([20,-226,30,-154],6);
 box(-98,-154,196,144,14,...wood);
 line([-98,-106,98,-106],7,woodD[0]);line([-98,-60,98,-60],7,woodD[0]);
 oval(-118,-120,25,37,'#8a5a36','#65402a');oval(118,-120,25,37,'#8a5a36','#65402a');});}
Object.assign(PROPS,{
 taxi:(o,t)=>aCar(o,t,{taxi:1,def:'yellow'}),
 policeCar:(o,t)=>aCar(o,t,{police:1,def:'navy'}),
 sportsCar:(o,t)=>aCar(o,t,{sport:1,def:'red'}),
 convertible:(o,t)=>aCar(o,t,{conv:1,def:'teal'}),
 pickupTruck:aPickup,
 ambulance:(o,t)=>aVan(o,t,{def:'white',stripe:'#e4302f',stripeD:'#b3242c',cross:1}),
 fireTruck:aFire,
 deliveryTruck:(o,t)=>aVan(o,t,{def:'yellow',stripe:'#2b8f8c',stripeD:'#1f6c6b'}),
 motorcycle:aMotorcycle,
 trainEngine:aTrain,
 tram:aTram,
 rowboat:aRowboat,
 sailboat:aSailboat,
 airplane:aAirplane,
 helicopter:aHelicopter,
 hotAirBalloon:aBalloon,
});
// ===== SCENES100 END (vehicles) =====
export{txt};
