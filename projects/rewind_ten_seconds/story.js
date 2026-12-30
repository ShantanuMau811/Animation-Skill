// What If You Could Rewind 10 Seconds? - full-toolchain showcase film (63.78s, 9:16).
// Timings from voice.json (demo narration); captions ON, film bars ON.
// MG storyProps use shot-start offsets (prop painters receive GLOBAL film time).
import{oval,line,box,poly,at,ctx}from'/engine/rig.js';
export const props={
 spill:o=>{oval(0,0,150,20,'#6b3f22','#4c2b16');oval(-58,-4,52,11,'#7a4a28','#5a3319');oval(74,3,40,9,'#5d3a20','#3f2512');},
 stain:o=>{oval(26,-315,40,50,'#6b3f22','#4c2b16');oval(8,-268,15,24,'#7a4a28','#5a3319');oval(46,-262,12,18,'#5d3a20','#3f2512');oval(18,-352,14,13,'#7a4a28','#5a3319');},
 dropphone:o=>{box(-112,-40,224,80,30,'#2b2c38','#11131c');box(-94,-26,188,52,22,'#8fd0f4','#5fb0ea');line([-40,-12,-8,10,26,-6],4,'#160b2e');oval(78,0,9,9,'#160b2e','#160b2e',0,0);},
 handphone:o=>{at(82,-352,.18,()=>{box(-46,-88,92,176,18,'#2b2c38','#11131c');box(-34,-72,68,144,12,'#8fd0f4','#5fb0ea');oval(0,-58,10,10,'#fff','#dfe9f2',0,0);});},
 coldcup:o=>{oval(0,-2,98,15,'#c9c2b2','#a49c8a');box(-56,-96,112,92,16,'#e8e4da','#b9b2a4');oval(0,-94,47,13,'#3a2415','#241407');line([56,-70,74,-58,74,-34,56,-22],9,'#b9b2a4');box(-30,-44,60,10,4,'#8a8374','#6f695c');},
 crackedphone:o=>{box(-88,-238,176,338,30,'#2b2c38','#11131c');box(-70,-218,140,302,20,'#b9d2e6','#7d99b5');oval(0,-158,15,15,'#ffffff','#cfe4f7',0,0);line([0,-158,-58,-86],6,'#ffffff');line([0,-158,54,-92],6,'#ffffff');line([0,-158,-52,-212],5,'#eef7ff');line([0,-158,56,-208],5,'#eef7ff');line([0,-158,4,-66],6,'#ffffff');line([-30,-124,-52,-96],4,'#eef7ff');line([28,-122,48,-98],4,'#eef7ff');line([2,-110,-20,-78],4,'#eef7ff');},
 jokebubble:o=>{box(-98,-152,196,122,28,'#ffffff','#c3c9d4');poly([[-24,-32],[34,-32],[2,26]],'#ffffff','#c3c9d4');oval(-38,-94,11,11,'#2b2c38','#2b2c38',0,0);oval(0,-94,11,11,'#2b2c38','#2b2c38',0,0);oval(38,-94,11,11,'#2b2c38','#2b2c38',0,0);},
 rwk1:MG.storyProp(ctx,'kinetic',{y:.42,lines:[{text:'REWIND',size:.115,hi:['REWIND']},{text:'-10 SECONDS',size:.062}]},4.22),
 rwk2:MG.storyProp(ctx,'kinetic',{y:.42,lines:[{text:'REWIND',size:.115,hi:['REWIND']},{text:'-10 SECONDS',size:.062}]},9.34),
 rwk3:MG.storyProp(ctx,'kinetic',{y:.42,lines:[{text:'REWIND',size:.115,hi:['REWIND']},{text:'-10 SECONDS',size:.062}]},13.88),
 rwkfail:MG.storyProp(ctx,'kinetic',{y:.42,hiColor:'#ff6b5e',lines:[{text:'REWIND',size:.11},{text:'NOT WORKING',size:.078,hi:['WORKING']}]},37.35),
 remindk:MG.storyProp(ctx,'kinetic',{y:.42,lines:[{text:'NOT A SUPERPOWER',size:.052},{text:'A REMINDER',size:.088,hi:['REMINDER']}]},57.48),
 sparkleup:MG.storyProp(ctx,'particles',{mode:'rise',count:85,size:.008,seed:4},16.36),
 rewindcount:MG.storyProp(ctx,'counter',{label:'REWINDS USED',labelColor:'#7cffb2',from:0,to:24,tdur:1.25,color:'#ffd94a',y:.46,size:.16,sub:'AND COUNTING'},19.13),
 awkwardchart:MG.storyProp(ctx,'chart',{title:'AWKWARDNESS',data:[.95,.78,.58,.7,.38,.26,.14,.04],dur:2.7,color:'#39d98a',endLabel:'PERFECT',yLabels:['100','','50','','0']},20.82)
};
export default{title:'What If You Could Rewind 10 Seconds?',aspect:'9:16',fps:25,length:63.78,filmBars:.055,captions:{on:true},shots:[

 {t:0,vo:"What if you could rewind your life by ten seconds?",set:'yard',cam:{on:'boy',size:'medium',push:.06},actors:[{id:'boy',at:[0,.5],do:[[0,'show','curious',-10],[1.5,'show','shock',0]]}],props:[{name:'handphone',at:[0,.75],scale:.84,front:true,shadow:false}],fx:[{name:'sparkle',x:.5,y:.35,t:1.9,s:.7}]},
 {t:2.89,vo:"You drop your phone.",sfx:[{name:'glass-break',t:.62,gain:.5,dur:.7}],set:'road',cam:{on:'boy',size:'full',follow:true},actors:[{id:'boy',path:[[0,-1.2,1],[1.3,.9,1]],pose:'phone',hold:'phone',do:[[0,'phone','happy',15],[.6,'phone','shock',-10]]}],props:[{name:'dropphone',at:[.5,1.55],y:.04,scale:1.25,shadow:false}]},
 {t:4.22,vo:"Rewind.",sfx:[{name:'rewind-whoosh',t:0,gain:1}],in:'flash',set:{name:'void',bg:['#2c125c','#171b2b']},cam:{on:[0,.9,0],h:2.3},props:[{name:'rwk1',at:[0,0],shadow:false},{name:'sparkleup',at:[0,0],shadow:false}]},
 {t:5.18,vo:"Back in your hand.",in:'flash',set:'road',cam:{on:'boy',size:'medium',push:.08},actors:[{id:'boy',at:[.3,.8],pose:'show',face:'smile',yaw:-8}],props:[{name:'handphone',at:[.3,1.05],scale:.84,front:true,shadow:false}],fx:[{name:'sparkle',x:.55,y:.4,t:.2,s:.8}]},
 {t:6.91,vo:"You spill coffee on your favourite shirt.",sfx:[{name:'pour',t:1.05,gain:.7,dur:1.2}],set:'room.kitchen',cam:{on:'boy',size:'medium'},actors:[{id:'boy',at:[-.7,.3],pose:'hold',hold:'cup',do:[[0,'hold','calm',0],[1.25,'hold','shock',-8]]}],props:[{name:'table',at:[.35,.85],scale:1.1},{name:'spill',at:[.38,.95],y:.8,scale:.8},{name:'stain',at:[-.7,.55],scale:.84,front:true,shadow:false}]},
 {t:9.34,vo:"Rewind.",sfx:[{name:'rewind-whoosh',t:0,gain:1}],in:'flash',set:{name:'void',bg:['#0d2b2b','#061417']},cam:{on:[0,.9,0],h:2.3},props:[{name:'rwk2',at:[0,0],shadow:false}]},
 {t:10.43,vo:"Clean again.",in:'flash',set:'room.kitchen',cam:{on:'boy',size:'medium',push:.05},actors:[{id:'boy',at:[-.1,.35],pose:'show',hold:'cup',face:'smile',yaw:-6}],props:[{name:'table',at:[-.1,.85],scale:1.1}],fx:[{name:'sparkle',x:.5,y:.42,t:.25,s:.8}]},
 {t:11.36,vo:"You say the wrong thing to someone you love.",set:'room.living',cam:{on:[0,1,0],h:2.4,span:3.4},actors:[{id:'boy',at:[-.75,.3],yaw:25,do:[[0,'pointself','worried',20],[1.25,'shrug','worried',25]]},{id:'woman',at:[.8,.25],yaw:-25,face:'flat',pose:'cross'}]},
 {t:13.88,vo:"Rewind.",sfx:[{name:'rewind-whoosh',t:0,gain:1}],in:'flash',set:{name:'void',bg:['#2c125c','#171b2b']},cam:{on:[0,.9,0],h:2.3},props:[{name:'rwk3',at:[0,0],shadow:false}]},
 {t:15.25,vo:"Better words.",in:'flash',set:'room.living',cam:{on:[0,1,0],h:2.4,span:3.4},actors:[{id:'boy',at:[-.75,.3],yaw:22,pose:'show',face:'smile'},{id:'woman',at:[.8,.25],yaw:-22,pose:'wave',face:'happy'}],fx:[{name:'sparkle',x:.5,y:.38,t:.3,s:.7}]},
 {t:16.36,vo:"At first, it feels like a superpower.",set:'yard',cam:{on:'boy',size:'full',push:.06},actors:[{id:'boy',at:[0,.5],pose:'cheer',face:'laugh'}],props:[{name:'sparkleup',at:[0,0],shadow:false}],fx:['sparkle']},
 {t:19.13,vo:"Every mistake erased.",set:{name:'void',bg:['#123524','#071a10']},cam:{on:[0,.9,0],h:2.4},props:[{name:'rewindcount',at:[0,0],shadow:false}]},
 {t:20.82,vo:"Every awkward moment replayed until perfect.",set:{name:'void',bg:['#171b2b','#0b0d18']},cam:{on:[0,.9,0],h:2.6},props:[{name:'awkwardchart',at:[0,0],shadow:false}]},
 {t:24.29,vo:"But one morning, the rewind stops working.",sfx:[{name:'bed-clock',gain:.4}],set:'room.bedroom',cam:{on:'boy',size:'medium',push:.05},actors:[{id:'boy',at:[.25,.3],pose:'think',do:[[0,'think','worried',-15],[1.7,'think','shock',0]]}],props:[{name:'item',item:'clock',at:[-.1,-.4],y:1.05,scale:1.15}]},
 {t:27.76,vo:"Cold coffee.",set:'room.kitchen',cam:{on:[0,.85,0],h:1.5},props:[{name:'table',at:[0,.8],scale:1.2},{name:'coldcup',at:[0,.85],y:.8,scale:1.25}]},
 {t:29.3,vo:"Cracked phone.",sfx:[{name:'glass-break',t:.1,gain:.6,dur:.8}],set:{name:'void',bg:['#2b0d12','#0d0508']},cam:{on:[0,.9,0],h:2.2},props:[{name:'crackedphone',at:[0,0],y:.58,scale:1.9,shadow:false}],fx:[{name:'impact',x:.5,y:.42,t:.15,s:.8}]},
 {t:30.88,vo:"Wrong words.",set:'room.living',cam:{on:[0,1,0],h:2,span:3},actors:[{id:'boy',at:[-.7,.3],yaw:20,pose:'plead',face:'sad'},{id:'woman',at:[.85,.25],view:'back',yaw:165,face:'sad',pose:'cross'}]},
 {t:32.26,vo:"Now he has to live with all of it.",set:'yard',cam:{on:'boy',size:'full',follow:true},actors:[{id:'boy',path:[[0,-1.6,.8],[2.05,.9,.8]],pose:'think',face:'sad'}]},
 {t:34.42,vo:"The careless joke.",set:'room.living',cam:{on:'boy',size:'medium'},actors:[{id:'boy',at:[-.4,.35],yaw:18,pose:'point',face:'smirk'},{id:'woman',at:[.9,.3],yaw:-20,pose:'hips',face:'flat'}],props:[{name:'jokebubble',at:[-.45,.6],y:1.42,scale:1,front:true,shadow:false}]},
 {t:35.65,vo:"The long silence after.",sfx:[{name:'bed-clock',gain:.22}],set:'room.living',cam:{on:'boy',size:'close',push:.06,dx:-.12},actors:[{id:'boy',at:[-.3,.35],yaw:12,pose:'think',face:'worried'},{id:'woman',at:[.95,.3],yaw:-35,pose:'cross',face:'sad'}]},
 {t:37.35,vo:"He tries to rewind the whole day, again and again.",sfx:[{name:'rewind-whoosh',t:.1,gain:.8},{name:'rewind-whoosh',t:2.05,gain:.55}],set:{name:'void',bg:['#0d0d14','#05060e']},cam:{on:[0,.9,0],h:2.5},props:[{name:'rwkfail',at:[0,0],shadow:false}]},
 {t:41.23,vo:"But some seconds refuse to go back.",sfx:[{name:'bed-clock',gain:.35}],set:{name:'void',bg:['#171b2b','#0b0d18']},cam:{on:[0,.95,0],h:2.2,span:2.7,push:.08},actors:[{id:'boy',at:[-.35,.3],pose:'think',face:'sad'}],props:[{name:'item',item:'clock',fast:-3,at:[.62,.9],y:.8,scale:1.4}]},
 {t:43.21,vo:"That evening, his grandmother",sfx:[{name:'bed-fire',gain:.3},{name:'laugh-woman',t:.9,gain:.5,dur:2.4}],set:'room.kitchen',time:'sunset',cam:{on:[0,1,0],h:2.4,span:3.6},actors:[{id:'grandma',at:[-.8,.35],yaw:22,pose:'wave',face:'laugh'},{id:'boy',at:[.7,.3],yaw:-18,pose:'show',face:'smile'}]},
 {t:46.6,vo:"laughs at his worst joke ever.",set:'room.kitchen',time:'sunset',cam:{on:'grandma',size:'close',push:.1},actors:[{id:'grandma',at:[0,.4],pose:'cheer',face:'laugh',yaw:8}],props:[{name:'table',at:[0,.95],scale:1.1},{name:'item',item:'cup',at:[-.35,1],y:.78,scale:.8},{name:'item',item:'cup',at:[.35,1],y:.78,scale:.8}]},
 {t:50.2,vo:"He laughs, too.",set:'room.kitchen',time:'sunset',cam:{on:'boy',size:'close',push:.06},actors:[{id:'boy',at:[0,.4],pose:'cheer',face:'laugh'}],fx:[{name:'sparkle',x:.55,y:.35,t:.25,s:.8}]},
 {t:51.37,vo:"Not because it is perfect.",set:'room.kitchen',time:'sunset',cam:{on:[0,1,0],h:1.95,span:2.7},actors:[{id:'boy',at:[-.65,.35],yaw:20,pose:'show',face:'smile'},{id:'grandma',at:[.75,.35],yaw:-18,pose:'wave',face:'happy'}]},
 {t:53.17,vo:"Because it is real.",sfx:[{name:'life-chime',t:.15,gain:1.15,dur:1.5}],set:'room.kitchen',time:'sunset',cam:{on:[0,1,0],h:1.7,span:2.6,dx:-.15,to:{dx:.1}},actors:[{id:'boy',at:[-.6,.35],yaw:20,pose:'show',face:'happy'},{id:'grandma',at:[.7,.35],yaw:-18,pose:'wave',face:'laugh'}],fx:[{name:'sparkle',x:.5,y:.35,t:.3,s:1}]},
 {t:54.6,vo:"Maybe ten seconds is not a superpower at all.",set:'yard',time:'sunset',cam:{on:'boy',size:'full',push:.05},actors:[{id:'boy',at:[0,.6],pose:'idle',face:'calm'}]},
 {t:57.48,vo:"Maybe it is a reminder.",set:{name:'void',bg:['#2c125c','#171b2b']},cam:{on:[0,.9,0],h:2.4},props:[{name:'remindk',at:[0,0],shadow:false}]},
 {t:59.26,vo:"Some moments are not mistakes.",sfx:[{name:'bed-fire',gain:.3}],set:'room.kitchen',time:'night',cam:{on:[0,1,0],h:2.3,span:3.2},actors:[{id:'boy',at:[-.65,.35],yaw:20,pose:'show',face:'calm'},{id:'grandma',at:[.75,.35],yaw:-18,pose:'wave',face:'smile'}]},
 {t:61.26,vo:"They are life arriving exactly as it is.",sfx:[{name:'bed-birds',gain:.4}],out:'fade',set:'meadow',time:'sunset',cam:{on:'boy',size:'medium',push:.1},actors:[{id:'boy',at:[0,1.2],view:'back',yaw:180,pose:'idle',face:'calm'}]}],
thumbs:[
 {set:'yard',cam:{on:'boy',size:'close'},actors:[{id:'boy',at:[0,.5],pose:'phone',hold:'phone',face:'shock',scale:1.15}],text:['REWIND','10 SECONDS'],ty:.13,size:138,fx:'focus'},
 {set:{name:'void',bg:['#2c125c','#171b2b']},cam:{on:[0,.9,0],h:2.4},props:[{name:'item',item:'clock',at:[0,-.6],y:.7,scale:1.8}],actors:[{id:'boy',at:[0,.5],pose:'think',face:'curious',scale:1.1}],text:['WHAT IF','YOU COULD?'],ty:.13,size:138,fx:'focus'}]};
