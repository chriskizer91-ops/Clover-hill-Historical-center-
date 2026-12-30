// Every shot of the film. How long each one lasts comes from the voice (../timing.py), so nothing here is in seconds except waits and jumps.
// note: the small words on the picture. place: the name of a region, when we enter it. Every number in them was read out of the game's code, see ../FACTS.md.
// Coordinates are the game's own: x sideways, y up, the level runs towards smaller z. H(v) is a spot v steps up the hilltop valley.
const H=v=>-271-v;
// the same portrait of Pip in every age: camera in front of him, a little to his left
const portrait=(x,y,z)=>({orbit:{c:[x,y,z],deg:[16,24],r:[2.7,2.55],h:.95,look:.72},fov:36});
// the pines stand still, as if painted on boards, so that we can walk round to their edge
const FROZEN='(C)=>{const e=[0,-9];C.pines().forEach(o=>{o.frozen=true;o.m.rotation.y=o.f0=Math.atan2(e[0]-o.m.position.x,e[1]-o.m.position.z)})}';
// one after another they turn to face us again, and then keep facing us
const SWIVEL='(C,u,P,D,t)=>{const c=D.camera.position;C.pines().forEach((o,i)=>{const p=o.m.position,w=Math.atan2(c.x-p.x,c.z-p.z);let x=(t-.7-.12*i)/1.1;x=x<0?0:x>1?1:x*x*(3-2*x);const d=Math.atan2(Math.sin(w-o.f0),Math.cos(w-o.f0));o.m.rotation.y=o.f0+d*x})}';
// Pip changes from the body of one age to the next, a moment after the shot begins
const MORPH=(a,b,at=.45)=>`(C,u,P,D,t)=>{if(!window.MO&&t>=${at}){window.MO=1;C.setYaw(0);C.morphTo(${a},${b})}}`;
module.exports=[
 // opening
 {id:'open',secs:9,note:null,pip:{at:[0,-2],face:180,walk:[[0,-40]],wait:.4},cam:[{t:0,eye:[-10,8,20],to:[1,3.4,-30]},{t:1,eye:[-1.2,2.1,4],to:[0,3.4,-40]}],fov:48},
 {id:'pip1',secs:3,note:["2 triangles"],pip:{at:[0,-6],face:0},...portrait(0,0,-6)},
 {id:'pip2',secs:1.2,note:["7,282 cubes"],pip:{at:[0,-90],face:0},...portrait(0,-5,-90)},
 {id:'pip3',secs:1.2,note:["2,894 triangles"],pip:{at:[-1.2,-178],face:0},...portrait(-1.2,0,-178)},
 {id:'pip4',secs:1.2,note:["92,993 triangles"],pip:{at:[6,H(113)],face:0},...portrait(6,35.27,H(113))},
 // billboard meadow
 {id:'paper',secs:8,note:["Billboard", "one flat painting, 2 triangles"],place:["Billboard Meadow", "flat pictures, the nineties"],pip:{at:[0,-13],face:180,hide:1},before:FROZEN,cam:[{t:0,eye:[0,2.4,-9],to:[0,3,-30]},{t:.36,eye:[1.6,2.6,-13],to:[0,3,-31]},{t:.62,eye:[10.6,3,-15.5],to:[1,3,-28]},{t:.82,eye:[13,3,-22],to:[-1.5,3,-27.5]},{t:1,eye:[13.5,3,-27.5],to:[-3,3,-27.5]}],fov:52},
 {id:'turn',secs:4.4,note:["Always facing you", "Super Mario 64 drew its trees this way, 1996"],pip:{at:[0,-13],face:180,hide:1},before:FROZEN,each:SWIVEL,cam:[{t:0,eye:[13.5,3,-27.5],to:[-3,3,-27.5]},{t:1,eye:[12,3.4,-36],to:[-3,2.8,-26]}],fov:52},
 {id:'mill1',secs:5,note:["Tower: 5 paintings, 8 sides", "Doom kept its monsters in 8 views, 1993"],pip:{at:[2.6,-39],face:0,hide:1},orbit:{c:[0,4.6,-47],deg:[-12,-172],r:11.5,h:.4,look:.4},fov:54},
 {id:'run1',secs:5.5,note:["Flipbook", "2 drawings, about 10 swaps a second"],pip:{at:[0,1.4],face:180,walk:[[0,-44]]},follow:{off:[3.3,.85,-.35],look:[0,.68,-.35]},fov:40,warm:20},
 {id:'gate1',secs:5.5,note:null,place:["PS1 Creek", "the PlayStation years"],pip:{at:[0,-64],face:0,style:0},each:MORPH(0,1),cam:[{t:0,eye:[1.5,1.4,-60.9],to:[0,.72,-64]},{t:.3,eye:[3.3,1.1,-62.7],to:[0,.7,-64]},{t:.45,eye:[3.5,.95,-64],to:[0,.68,-64]},{t:1,eye:[1.7,1.2,-61],to:[0,.72,-64]}],fov:40},
 // PS1 creek
 {id:'creek',secs:5.4,note:["PlayStation style", "big square pixels, 32,768 colours"],pip:{at:[0,-64],face:180,walk:[[0,-90]]},cam:[{t:0,eye:[-3,4.2,-61.8],to:[1,-2,-110]},{t:1,eye:[.6,2.4,-69],to:[0,-3,-120]}],fov:52},
 {id:'planks',secs:6.6,note:["Wobble and warp", "corners snap to whole pixels, planks bend"],pip:{at:[0,-101.5],face:180,walk:[[0,-110.8]],wait:.6},cam:[{t:0,eye:[1.2,-3.3,-103],to:[-.2,-4.5,-110]},{t:.5,eye:[3.9,-3.1,-103.4],to:[0,-4.4,-110]},{t:1,eye:[1.8,-3.3,-103.2],to:[0,-4.4,-111]}],fov:52},
 {id:'cave',secs:7,note:["Baked light", "worked out once, before you play"],pip:{at:[-35,-101.4],face:-90,walk:[[-42.4,-101.6]],wait:.8},cam:[{t:0,eye:[-30.5,-2.7,-101],to:[-44,-3.2,-101]},{t:1,eye:[-37.2,-3.1,-100.6],to:[-45.5,-3.5,-102.2]}],fov:56},
 {id:'vox',secs:3,note:["Carved from 5 pictures", "Clover Hill’s idea, not PlayStation’s"],pip:{at:[.4,-92],face:0},orbit:{c:[.4,-5,-92],deg:[34,-26],r:[2.4,2.1],h:.85,look:.7},fov:40},
 {id:'run2',secs:2.5,note:["Still a flipbook", "Pip has no bones yet"],pip:{at:[1.2,-79],face:180,walk:[[1.4,-100]]},follow:{off:[3.3,.85,-.35],look:[0,.68,-.35]},fov:40,warm:20},
 // cel-shaded seaside
 {id:'gate2',secs:3.4,note:null,place:["Cel-Shaded Seaside", "the cartoon years"],pip:{at:[0,-164.4],face:0,style:1},each:MORPH(1,2),cam:[{t:0,eye:[1.6,1.25,-161.5],to:[0,.75,-164.4]},{t:1,eye:[2.5,1.15,-162.4],to:[0,.78,-164.4]}],fov:42},
 {id:'sea',secs:2.8,note:["Games that draw", "The Wind Waker, 2002"],pip:{at:[24,-186],face:90,hide:1},cam:[{t:0,eye:[21,2.2,-186],to:[42,4.6,-192.2]},{t:1,eye:[23.5,2.6,-184.4],to:[42,4.8,-192.2]}],fov:46},
 {id:'steps',secs:3,note:["Cel shading", "3 shades, no smooth fade"],pip:{at:[1,-216.5],face:200,hide:1},cam:[{t:0,eye:[-3.4,2.9,-217],to:[1.2,2.7,-231]},{t:1,eye:[-1.4,2.8,-218.2],to:[1.4,2.7,-231]}],fov:44},
 {id:'ink',secs:6,note:["Inverted hull", "only the rim of the black copy shows"],pip:{at:[-1.4,-180],face:12},orbit:{c:[-1.05,0,-180],deg:[4,20],r:[3.1,2.9],h:.9,look:.72},fov:38,
  before:`(C,D,P,T)=>{const m=[];D.FOX[2].root.traverse(o=>{if(o.isSkinnedMesh)m.push(o)});window.INK=m[1];const off=new T.Matrix4();INK.onBeforeRender=()=>{INK.bindMatrixInverse.copy(INK.matrixWorld).invert();if(window.INKX)INK.bindMatrixInverse.multiply(off.makeTranslation(window.INKX,0,0))};window.INKX=0}`,
  each:'(C,u)=>{const e=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};window.INKX=1.15*(e((u-.22)/.24)-e((u-.8)/.17))}'},
 {id:'foam',secs:8,note:["The whole sea is 2 triangles"],pip:{at:[0,-203.5],face:180,hide:1},cam:[{t:0,eye:[5,5.4,-204.5],to:[.6,-.8,-211.5]},{t:.55,eye:[7.5,3.6,-206.5],to:[2,-.8,-213]},{t:1,eye:[8,.7,-208],to:[20,-.3,-214]}],fov:50},
 {id:'flowers',secs:3.3,note:["24 bones", "Okami grew flowers in footsteps too, 2006"],pip:{at:[1,-171.5],face:130,walk:[[10.5,-180],[6,-191.5],[9,-202.8]]},follow:{off:[[1.7,1.35,3.4],[2.4,1.15,2.6]],look:[-.15,.1,.5]},fov:48,warm:20},
 // real 3D hilltop
 {id:'gate3',secs:3.3,note:null,place:["Real 3D Hilltop", "how games are drawn today"],pip:{at:[.6,-275],face:0,style:2},each:MORPH(2,3,.15),cam:[{t:0,eye:[2,8.5,-272.1],to:[.6,7.9,-275]},{t:1,eye:[2.9,8.4,-273.2],to:[.6,7.95,-275]}],fov:42},
 {id:'grass',secs:4.3,note:["2,896,446 blades", "only a share is drawn at once"],pip:{at:[4,H(16)],face:180,walk:[[4,H(40)]]},cam:[{t:0,eye:[8.6,8.3,-284],to:[7,9.4,-310]},{t:1,eye:[8,10.6,-301],to:[9,20,-386]}],fov:52},
 {id:'mill4',secs:5,note:["Sculpted: 7,841,296 triangles", "in the game: 11,416"],pip:{at:[6,H(110)],face:0,hide:1},cam:[{t:0,eye:[2,40,-371],to:[10,41.4,-388]},{t:1,eye:[17,40.4,-373],to:[10,41.4,-388]}],fov:50},
 {id:'stones',secs:4,note:["Normal map", "the cracks are a picture"],pip:{at:[6,H(112)],face:0,hide:1},cam:[{t:0,eye:[5.5,37.3,-380],to:[8.9,37.4,-386.2]},{t:1,eye:[4,37.8,-382.2],to:[8.4,37.8,-387]}],fov:44},
 {id:'fur',secs:3,note:["7 layers of fur", "30,000 triangles beneath"],pip:{at:[6,H(113)],face:0},orbit:{c:[6,35.27,H(113)],deg:[30,-28],r:[1.75,1.6],h:1.08,look:.86},fov:38},
 {id:'run4',secs:2.5,note:["Live shadows", "drawn again for every picture"],pip:{at:[2.4,H(22)],face:180,walk:[[3.2,H(44)]]},follow:{off:[2.9,1.2,-.35],look:[0,.72,-.35]},fov:42,warm:20},
 {id:'woods',secs:3,note:["Level of detail", "every leaf near, pictures far"],pip:{at:[24,H(140)],face:180,hide:1},cam:[{t:0,eye:[12,44,-391],to:[28,31,-444]},{t:1,eye:[17,42.5,-404],to:[31,30.5,-444.6]}],fov:46},
 {id:'far',secs:4.6,note:["Impostor", "8 pictures of a tree, 2 triangles"],pip:{at:[30,H(144)],face:180,hide:1},orbit:{c:[33.1,30,-444.6],deg:[-75,60],r:10,h:.6,look:.2},fov:50},
 {id:'end',secs:12,note:null,pip:{at:[4,H(99)],face:180,walk:[[8,H(108)]],wait:1},cam:[{t:0,eye:[6.5,37.2,-372],to:[9,39.5,-388]},{t:1,eye:[-4,42,-352],to:[10,41,-388]}],fov:52},
];
