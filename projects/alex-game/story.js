// Crypluv — The Game Was Never Just a Game. Storyboard APPROVED by user (draft); framing revised after real board frames.
// Times are provisional from the supplied script. After voice-over analysis,
// replace `length` and every `t` with exact times from voice.json.
import{oval,line}from'/engine/rig.js';
export const props={ // crypluv's hood, up over his head like the reference: drawn just behind him (same depth, listed first)
 hood:o=>{oval(0,-642,182,198,'#e4302f','#b3242c');oval(-118,-520,52,86,'#e4302f','#b3242c',.25);oval(118,-520,52,86,'#e4302f','#b3242c',-.25);},
 hoodback:o=>{oval(0,-642,182,198,'#e4302f','#b3242c');line([0,-812,0,-478],7,'#b3242c');}}; // back view: solid hood covering the head (front:true prop)
const HD=(at,x={})=>({name:'hood',at,scale:1.02,shadow:false,...x});
const HDB=(at,x={})=>({name:'hoodback',at,scale:1.02,shadow:false,front:true,...x});
export const cast={
 crypluv:{base:'hero',top:'hoodie',topC:'red',pant:'black',shoe:'sneaker',hair:'short',hairC:['#6b3f22','#4c2b16'],scale:1.02}
};
export default{title:'THE GAME WAS NEVER JUST A GAME',aspect:'9:16',fps:25,length:49.633,season:'summer',shots:[
 {t:0.00,vo:"Ruko! Phir wahi stickman?",set:{name:'void',bg:['#1b1c26','#0f0f18']},cam:{on:'crypluv',size:'close',push:.12},props:[HD([0,.8])],actors:[{id:'crypluv',at:[0,.8],yaw:0,face:'shock',pose:'point'}],fx:[{name:'impact',x:.5,y:.42,t:.1,s:1}]},
 {t:1.95,vo:"Phir wahi aansu?",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'close'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'cry',pose:'facepalm'}]},
 {t:3.10,vo:"Aur end mein — Part Two ke liye follow karo?",set:{name:'void',bg:['#2b2c38','#171b2b']},cam:{on:[0,.85,0],h:1.9},props:[{name:'item',item:'phone',at:[0,0],y:.62,scale:3.2,anim:'float',rot:-.1}],fx:['sparkle']},
 {t:4.29,vo:"Bas. Aaj kahani factory se bahar niklegi.",set:'room.office',cam:{on:'crypluv',size:'medium',push:.15},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'smirk',pose:'pointup'}],sfx:['door-slam']},
 {t:5.99,vo:"Yeh hai Crypluv.",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'medium'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'smirk',pose:'idle'}]},
 {t:6.98,vo:"Use lagta tha woh game khelta hai.",sfx:['typing'],set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'close'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'flat',pose:'hold',hold:'phone'}]},
 {t:9.37,vo:"Raat ke do baje bhi... bas ek aur round.",sfx:['bed-clock'],set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'medium',span:2.0},props:[HD([0,.2]),{name:'item',item:'clock',fast:2,at:[.48,-.4],y:1.0,scale:1.15}],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'tired',pose:'think'}]},
 {t:10.83,vo:"Phir do symbols match hue.",set:{name:'void',bg:['#101828','#1f2a44']},cam:{on:[0,.9,0],h:2.2,span:2.2},props:[{name:'item',item:'ball',at:[-.45,0],y:1.05,scale:2.4,anim:'float'},{name:'item',item:'ball',at:[.45,0],y:1.05,scale:2.4,anim:'float'}],fx:['sparkle']},
 {t:13.23,vo:"Teesra... bas zara sa chook gaya.",set:{name:'void',bg:['#101828','#1f2a44']},cam:{on:[0,.9,0],h:2.2,span:2.6,yaw:-5},props:[{name:'item',item:'ball',at:[-.55,0],y:1.05,scale:2.2},{name:'item',item:'ball',at:[0,0],y:1.05,scale:2.2},{name:'item',item:'ball',at:[.55,0],y:1.05,scale:2.2,alpha:.4}]},
 {t:16.10,vo:"Itna paas!",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'close',push:.1},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'shock',pose:'cheeks',talk:true}]},
 {t:16.72,vo:"Lekin is baar Crypluv ne button nahi dabaya.",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'medium'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:-8,face:'think',pose:'hold',hold:'phone'}]},
 {t:17.60,vo:"Uske dimaag mein ek sawaal aaya...",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'close'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'curious',pose:'think'}]},
 {t:18.49,vo:"Agar har baar main bas ek kadam door hota hoon...",set:{name:'void',bg:['#24365a','#101828']},cam:{on:[0,.9,0],h:2.2,span:2.2},props:[HDB([-.45,.8]),{name:'sign',at:[.55,-.8],text:'1 STEP',scale:1.0}],actors:[{id:'crypluv',at:[-.45,.8],view:'back',yaw:180,face:'flat',pose:'idle'}]},
 {t:19.39,vo:"toh kya yeh sirf kismat hai?",set:{name:'void',bg:['#24365a','#101828']},cam:{on:'crypluv',size:'close'},props:[HD([0,.8])],actors:[{id:'crypluv',at:[0,.8],yaw:0,face:'curious',pose:'shrug'}]},
 {t:20.04,vo:"Ya is experience ke peeche koi design hai?",set:'room.office',cam:{on:'crypluv',size:'medium'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'think',pose:'hold',hold:'note'}]},
 {t:20.90,vo:"Crypluv ne screen ke peeche jhaankna shuru kiya.",set:'room.living',time:'night',cam:{on:[0,1.0,0],h:2.6,span:3.0,yaw:-8},props:[HD([-.55,.3]),{name:'tv',at:[.55,-1.1],on:true}],actors:[{id:'crypluv',at:[-.55,.3],yaw:-20,face:'curious',pose:'sneak'}]},
 {t:22.21,vo:"Har colour. Har sound. Har notification.",set:{name:'void',bg:['#171b2b','#2b2c38']},cam:{on:[0,.9,0],h:2.4,span:2.8},props:[{name:'item',item:'phone',at:[-.8,0],y:.8,scale:4.5,anim:'float'},{name:'item',item:'mic',at:[0,0],y:.75,scale:3.6,anim:'float'},{name:'item',item:'clock',fast:2,at:[.8,0],y:.8,scale:2.8,anim:'float'}],fx:['sparkle']},
 {t:26.86,vo:"Usne samjha — digital games sirf entertainment nahi hote.",set:'room.office',cam:{on:'crypluv',size:'medium',span:2.0},props:[HD([0,.2]),{name:'laptop',at:[.7,.1],y:.55,scale:1.5,text:'GAME?'}],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'happy',pose:'show'}]},
 {t:28.76,vo:"Unke peeche mathematics, psychology, technology aur business ka poora ecosystem hota hai.",set:{name:'void',bg:['#171b2b','#2c125c']},cam:{on:[0,.95,0],h:2.4,span:2.8},props:[HD([-.85,.3]),{name:'laptop',at:[-.05,-.2],y:.6,scale:2.4},{name:'item',item:'book',at:[.6,-.2],y:1.1,scale:2.6},{name:'item',item:'money',at:[.6,-.2],y:.45,scale:2.6}],actors:[{id:'crypluv',at:[-.85,.3],yaw:15,face:'smirk',pose:'point'}]},
 {t:32.01,vo:"Crypluv game ko samajhne aaya tha.",set:'room.bedroom',time:'night',cam:{on:'crypluv',size:'medium'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'flat',pose:'idle'}]},
 {t:32.88,vo:"Lekin jitna woh system ko samajhta gaya... utne naye sawaal saamne aate gaye.",set:'room.office',cam:{on:'crypluv',size:'close'},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'worried',pose:'think'}]},
 {t:36.17,vo:"Game ke rules kisne banaye?",set:{name:'void',bg:['#2c125c','#171b2b']},cam:{on:[0,.85,0],h:2.0,span:1.8},props:[{name:'sign',at:[0,0],text:'RULES?',scale:1.1}]},
 {t:38.57,vo:"Platform ka business kaise chalta hai?",set:'room.shop',cam:{on:'crypluv',size:'medium',span:2.0},props:[HD([0,.2]),{name:'item',item:'money',at:[.55,.1],y:.95,scale:1.7}],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'curious',pose:'show',hold:'money'}]},
 {t:40.02,vo:"Aur is industry mein asli opportunities kahan hain?",set:'room.office',cam:{on:'crypluv',size:'medium',span:2.2,push:.12},props:[HD([0,.2]),{name:'trophy',at:[.55,.1],y:.7,scale:1.35}],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'happy',pose:'pointup'}]},
 {t:41.70,vo:"Yahan hum sirf game nahi dekhenge.",set:'room.living',cam:{on:'crypluv',size:'medium',dx:.3},props:[HD([0,.2])],actors:[{id:'crypluv',at:[0,.2],yaw:0,face:'smirk',pose:'point'}]},
 {t:43.50,vo:"Hum uske peeche ki duniya investigate karenge.",set:'forest',cam:{on:'crypluv',size:'full',follow:true,span:3.0},props:[{name:'hood',path:[[0,-1.5,.5],[2.0,1.5,.5]],scale:1.02,shadow:false}],actors:[{id:'crypluv',path:[[0,-1.5,.5],[2.0,1.5,.5]],face:'curious'}]},
 {t:45.38,vo:"No recycled stories. No fake promises.",set:{name:'void',bg:['#101828','#0f0f18']},cam:{on:'crypluv',size:'medium'},props:[HD([0,.8])],actors:[{id:'crypluv',at:[0,.8],yaw:0,face:'smirk',pose:'show'}]},
 {t:47.76,vo:"Welcome to the other side of the screen.",set:{name:'void',bg:['#2c125c','#0f0f18']},cam:{on:[0,.9,0],h:2.4,to:{h:1.8}},props:[HDB([0,.9]),{name:'portal',at:[0,-1.0],scale:1.4}],actors:[{id:'crypluv',at:[0,.9],view:'back',yaw:180,face:'flat',pose:'idle'}],out:'fade'}],
thumbs:[
 {set:'room.bedroom',time:'night',cam:{on:[0,.9,0],h:3.4},props:[HD([0,.7]),{name:'item',item:'phone',at:[.5,.1],y:.7,scale:1.6}],actors:[{id:'crypluv',at:[0,.7],face:'shock',pose:'cheeks'}],text:['GAME','OR DESIGN?'],ty:.15,size:170,fx:'focus'},
 {set:{name:'void',bg:['#2c125c','#0f0f18']},cam:{on:[0,.9,0],h:3.2},props:[HDB([0,.9]),{name:'portal',at:[0,-1.0],scale:1.5}],actors:[{id:'crypluv',at:[0,.9],view:'back',yaw:180}],text:['OTHER SIDE','OF SCREEN'],ty:.15,size:160,fx:'sparkle'},
 {set:'room.office',cam:{on:[0,.9,0],h:3.4},props:[HD([0,.7]),{name:'item',item:'note',at:[.5,.1],y:.8,scale:1.2,text:'WHY?'}],actors:[{id:'crypluv',at:[0,.7],face:'curious',pose:'think'}],text:['NOT JUST','A GAME'],ty:.15,size:170,fx:'focus'}]};
