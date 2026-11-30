#!/usr/bin/env python3
# Builds index.html from index.v4.html (the backup taken before this pass) + work2/zone2.js + the patches below.
import re,sys
base=open('/home/claude/clover/index.v4.html').read()
z2=open('/home/claude/clover/work2/zone2.js').read()
s=base
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    assert n==cnt,('patch target count',n,a[:90])
    s=s.replace(a,b)
def between(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i)
    assert s.count(a)==1
    s=s[:i]+new+s[j:]

# ---------- HUD / cards: every coin count comes from COINS.length ----------
rep('<span id="coinN">0 / 40</span>','<span id="coinN">0</span>')
rep('Grab 40 coins and the star at the top.','Grab <span id="coinTot">the</span> coins and the star at the top.')
rep("$('#coinN').textContent=`${coinsGot} / 40`","$('#coinN').textContent=`${coinsGot} / ${COINS.length}`")
rep("`${coinsGot} of 40 coins · ","`${coinsGot} of ${COINS.length} coins · ")
rep("['PS1 Creek','Snapped corners, bending textures, fog',zoneTris[1]]","['PS1 Creek','Snapped corners, bending textures, painted light',zoneTris[1]]")
rep("'Zone 2, PS1 Creek. Real 3D now, but drawn the way the first PlayStation did it: chunky pixels and close fog.'",
    "'Zone 2, PS1 Creek. Real 3D now, drawn the way the first PlayStation did it: chunky pixels, wobbly corners, and every trick its best-looking games knew.'")

# ---------- PS1 material: baked corner colours, far-away texture fade, glow and see-through variants ----------
rep("fogN:{value:70},fogF:{value:360},t:{value:0}};","fogN:{value:70},fogF:{value:360},t:{value:0},lod:{value:new THREE.Vector2(32,56)},nolod:{value:new THREE.Vector2(1e5,1e6)}};\nconst LOD2=[32,56],HAZEN=34,HAZEF=420;")
between("const PSV=`","const ps1Mats=[];",r'''const PSV=`uniform vec2 uSnap;uniform vec3 uLight;uniform vec3 uAmb;uniform vec3 uSun;uniform vec2 uOff;uniform float uT;varying vec3 vUvW;varying vec3 vC;varying float vD;
#ifdef VC
attribute vec3 color;
#endif
#ifdef FLATA
attribute vec3 flatc;varying vec3 vFlat;
#endif
#include <clipping_planes_pars_vertex>
void main(){vec3 pos=position;
#ifdef WAVE
pos.y+=sin(pos.x*.8+uT*1.6)*cos(pos.z*.9+uT*1.2)*WAVE;
#endif
vec4 mv=modelViewMatrix*vec4(pos,1.0);vec4 mvPosition=mv;
#include <clipping_planes_vertex>
vec4 p=projectionMatrix*mv;vec2 nd=p.xy/p.w;nd=floor(nd*uSnap+0.5)/uSnap;p.xy=nd*p.w;gl_Position=p;
float aw=max(p.w,1.5);vUvW=vec3((uv+uOff)*aw,aw);   // textures bend (no perspective correction), except right under the camera where the real console would have cut the triangle up
#ifdef BAKED
vC=color;
#else
vec3 n=normalize(mat3(modelMatrix)*normal);vC=uAmb+uSun*max(dot(n,uLight),0.0);
#ifdef VC
vC*=color;
#endif
#endif
#ifdef SHIM
vC*=1.+SHIM*sin(pos.x*1.3+pos.z*.9+uT*2.1)*sin(pos.z*1.7-uT*1.3);
#endif
#ifdef FLATA
vFlat=flatc;
#endif
vD=-mv.z;}`;
// uLod: past these distances a texture melts into its own average colour (Spyro's far-away look); ADD: glow that only brightens
const PSF=`uniform sampler2D map;uniform vec3 uTint;uniform vec3 fogC;uniform float fogN;uniform float fogF;uniform vec2 uLod;uniform vec3 uFlat;varying vec3 vUvW;varying vec3 vC;varying float vD;
#ifdef FLATA
varying vec3 vFlat;
#endif
#include <clipping_planes_pars_fragment>
void main(){
#include <clipping_planes_fragment>
vec2 uv=vUvW.xy/vUvW.z;vec4 tx=texture2D(map,uv);float f=clamp((vD-fogN)/(fogF-fogN),0.0,1.0);
#ifdef ADD
gl_FragColor=vec4(tx.rgb*uTint*vC*(1.-f),1.0);
#else
if(tx.a<0.5)discard;float l=clamp((vD-uLod.x)/(uLod.y-uLod.x),0.0,1.0);
#ifdef FLATA
vec3 b=mix(tx.rgb,vFlat,l);
#else
vec3 b=mix(tx.rgb,uFlat,l);
#endif
gl_FragColor=vec4(mix(b*uTint*vC,fogC,f),ALPHA);
#endif
}`;
const AVG=new Map();
function avgCol(c){if(AVG.has(c))return AVG.get(c);const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let r=0,g=0,b=0,n=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>128){r+=d[i];g+=d[i+1];b+=d[i+2];n++}n=n||1;const v=[r/n/255,g/n/255,b/n/255];AVG.set(c,v);return v}
''')
between("function ps1(n,tint=[1,1,1],size=64,side=THREE.FrontSide,{vc=false,wave=0}={}){","// the last step of the PS1 picture",
r'''function ps1(n,tint=[1,1,1],size=64,side=THREE.FrontSide,{vc=false,wave=0,baked=false,flatA=false,add=false,alpha=1,lod=false,shim=0}={}){const defines={ALPHA:alpha.toFixed(2)};if(vc||baked)defines.VC=1;if(wave)defines.WAVE=wave.toFixed(3);
  if(baked)defines.BAKED=1;if(flatA)defines.FLATA=1;if(add)defines.ADD=1;if(shim)defines.SHIM=shim.toFixed(3);const map=tex(n,{nearest:true,small:size}),fl=avgCol(map.image);
  const m=new THREE.ShaderMaterial({side,defines,uniforms:{map:{value:map},uTint:{value:new THREE.Vector3(...tint)},uOff:{value:new THREE.Vector2()},uFlat:{value:new THREE.Vector3(fl[0],fl[1],fl[2])},uLod:lod?PSU.lod:PSU.nolod,uSnap:PSU.snap,uLight:PSU.light,uAmb:PSU.amb,uSun:PSU.sun,fogC:PSU.fogC,fogN:PSU.fogN,fogF:PSU.fogF,uT:PSU.t},vertexShader:PSV,fragmentShader:PSF});
  if(add){m.transparent=true;m.blending=THREE.AdditiveBlending;m.depthWrite=false}else if(alpha<1){m.transparent=true;m.depthWrite=false}m.userData.flat=fl;ps1Mats.push(m);return m}
''')

# ---------- world state: one offset moves zones 3 and 4 further along; per-zone side limits ----------
rep("const CHECK=[[0,0,8],[0,0,-64],[0,0,-114],[0,0,-178]];\nconst GATES=[-61,-111,-174.5];",
    "const CHECK=[[0,0,8],[0,0,-64],[0,0,ZO-114],[0,0,ZO-178]];\nconst GATES=[-61,ZO-111,ZO-174.5];\n// how far left and right Pip may go in each zone (zone 2's real edges are its cliffs and water; this is only the outer stop)\nconst BOUNDS=[[-21,21],[-47.2,47.2],[-21,21],[-38,38]],SAFE=[];let safeT=0;")
rep("const HC={x:0,z:-215},PD={x:-12,z:-199,r:5};","const HC={x:0,z:ZO-215},PD={x:-12,z:ZO-199,r:5};")
rep("sun.position.set(30,60,-190);sun.target.position.set(0,8,-212);","sun.position.set(30,60,ZO-190);sun.target.position.set(0,8,ZO-212);")

rep("const PI=Math.PI;","const PI=Math.PI;\n// Zone 2 grew from 50 to 100 long, so everything in zones 3 and 4 sits ZO further along. Change ZO and they all move together.\nconst ZO=-50;")
# ---------- zone 2 ----------
between("/* ---------------- Zone 2: PS1 Creek ---------------- */","/* ---------------- Zone 3: Cel-Shaded Pillars ---------------- */",z2+"\n")

# ---------- zone 3: same dice as before, moved by ZO ----------
rep("function buildZone3(){\n  const G=Z[2];","function buildZone3(){\n  const G=Z[2];seed=384510208;seed2=-214551714;   // the dice start where they always started here, so zones 3 and 4 come out exactly as before\n")
rep("G,0,-1,-126.25,.06);S(-22,22,-111,-141.5,0,-2);","G,0,-1,ZO-126.25,.06);S(-22,22,ZO-111,ZO-141.5,0,-2);")
rep("G,0,3.6,-158,.08);S(-22,22,-141.5,-174.5,7.2,0);","G,0,3.6,ZO-158,.08);S(-22,22,ZO-141.5,ZO-174.5,7.2,0);")
rep("const P=[[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]];","const P=[[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]].map(([x,z,h])=>[x,z+ZO,h]);")
rep("barkT,G,-6.5,8.2,-143.4,.05);","barkT,G,-6.5,8.2,ZO-143.4,.05);")
rep("0x333333,G,-6.5,9.3,-143.4,.05);","0x333333,G,-6.5,9.3,ZO-143.4,.05);")
rep("bb('flame_1',-6.5,9.45,-143.4,1.0,{soft:true,G})","bb('flame_1',-6.5,9.45,ZO-143.4,1.0,{soft:true,G})")
rep("const spots=[];const cx=0,cz=-158;","const spots=[];const cx=0,cz=ZO-158;")
rep("[[-4.5,-156],[4.5,-161]].forEach(([x,z])=>{toonMesh(stemG","[[-4.5,ZO-156],[4.5,ZO-161]].forEach(([x,z])=>{toonMesh(stemG")
rep("for(const [x,z] of[[0,-150.5],[-3,-163],[3,-155],[0,-166],[6,-152]])coin(x,8.1,z,G);","for(const [x,z] of[[0,-150.5],[-3,-163],[3,-155],[0,-166],[6,-152]])coin(x,8.1,z+ZO,G);")
rep("enemy(-5,-152,5,-152,G);","enemy(-5,ZO-152,5,ZO-152,G);")
rep("gate(-174.5,7.2,'REAL 3D · TODAY',G);","gate(GATES[2],7.2,'REAL 3D · TODAY',G);")
rep("callout(0,-125,3.5,'Those black outlines?","callout(0,ZO-125,3.5,'Those black outlines?")
rep("callout(-5,-142,4,'The torch flame","callout(-5,ZO-142,4,'The torch flame")
rep("callout(0,-158,5,()=>`These ${spots.length} trees","callout(0,ZO-158,5,()=>`These ${spots.length} trees")
# celDecor
rep("const gy=z=>z<-141.5?7.2:0,flat=","const gy=z=>z<ZO-141.5?7.2:0,flat=")
rep("[[-4.5,-156],[4.5,-161]].forEach(([x,z])=>sp.push([x-.45,7.2,z-.4,1.35,1.2]));","[[-4.5,ZO-156],[4.5,ZO-161]].forEach(([x,z])=>sp.push([x-.45,7.2,z-.4,1.35,1.2]));")
rep("sp.push([-6.9,7.2,-143.8,.5,.45]);","sp.push([-6.9,7.2,ZO-143.8,.5,.45]);")
rep("const x=R2(-20,20),z=R2(-173,-113),s2=R2(2.2,5.5),lt=rnd2()<.45;M.compose(V.set(x,gy(z)+.02,clamp(z,z<-141.5?-172:-139,z<-141.5?-144:-113.5))",
    "const x=R2(-20,20),z=R2(-173,-113)+ZO,s2=R2(2.2,5.5),lt=rnd2()<.45;M.compose(V.set(x,gy(z)+.02,clamp(z,ZO+(z<ZO-141.5?-172:-139),ZO+(z<ZO-141.5?-144:-113.5)))")
rep("const x=R2(-21,21),z=R2(-174,-112);if(Math.abs(x)<1.2&&z>-141.5||z<-141.2&&z>-142.2)continue;","const x=R2(-21,21),z=R2(-174,-112)+ZO;if(Math.abs(x)<1.2&&z>ZO-141.5||z<ZO-141.2&&z>ZO-142.2)continue;")
rep("G.add(cull(tu,'cel',-96));","G.add(cull(tu,'cel',ZO-96));")
rep("const cx=R2(-20,20),cz=R2(-173,-113);if(cz<-140.5&&cz>-143||","const cx=R2(-20,20),cz=R2(-173,-113)+ZO;if(cz<ZO-140.5&&cz>ZO-143||")
rep("G.add(cull(st,'cel',-96),cull(hd,'cel',-96))}","G.add(cull(st,'cel',ZO-96),cull(hd,'cel',ZO-96))}")
rep("const BOXES={pines:[-15,7,-172,15,15,-144],cel:[-22,0,-175,22,8.5,-111],hill:[-40,6,-250,40,26,-174]};","const BOXES={pines:[-15,7,ZO-172,15,15,ZO-144],cel:[-22,0,ZO-175,22,8.5,ZO-111],hill:[-40,6,ZO-250,40,26,ZO-174]};")

# ---------- zone 4 ----------
rep("solids.push({t:'h',x0:-40,x1:40,z0:-250,z1:-174.5,fn:hf});","solids.push({t:'h',x0:-40,x1:40,z0:ZO-250,z1:ZO-174.5,fn:hf});")
rep("[[0,-175],[5,-181],[10,-189],[11,-198],[7,-205],[2.5,-209.5]].map(([x,z])=>new THREE.Vector3(x,0,z))","[[0,-175],[5,-181],[10,-189],[11,-198],[7,-205],[2.5,-209.5]].map(([x,z])=>new THREE.Vector3(x,0,z+ZO))")
rep("const x=R(-30,30),z=R(-244,-180);if(nearPath(x,z)||Math.hypot(x,z+218)<7||Math.hypot(x-PD.x,z-PD.z)<8||Math.abs(x)<4&&z>-183)continue;",
    "const x=R(-30,30),z=R(-244,-180)+ZO;if(nearPath(x,z)||Math.hypot(x,z-ZO+218)<7||Math.hypot(x-PD.x,z-PD.z)<8||Math.abs(x)<4&&z>ZO-183)continue;")
rep("const wy=hf(0,-218);SC(0,-218,2.8,wy+12,wy-1);","const wy=hf(0,ZO-218);SC(0,ZO-218,2.8,wy+12,wy-1);")
rep("const RK=[[-16,-196],[-8,-205],[14,-214],[-18,-226],[20,-200]].map(([x,z])=>[x,z,R(.8,1.3),R(.5,.8),R(.8,1.2)]);","const RK=[[-16,-196],[-8,-205],[14,-214],[-18,-226],[20,-200]].map(([x,z])=>[x,z+ZO,R(.8,1.3),R(.5,.8),R(.8,1.2)]);")
rep("tg.rotateX(-PI/2);tg.translate(0,0,-212);","tg.rotateX(-PI/2);tg.translate(0,0,ZO-212);")
rep("const groundCol=(x,z)=>{const n1=vnoise(x/9+2,z/9),n2=vnoise(x/2.7+7,z/2.7)","const groundCol=(x,z)=>{z-=ZO;const n1=vnoise(x/9+2,z/9),n2=vnoise(x/2.7+7,z/2.7)")
rep("const dw=Math.hypot(x,z+218);","const dw=Math.hypot(x,z-ZO+218);")
rep("const W=new THREE.Group();W.position.set(0,wy,-218);","const W=new THREE.Group();W.position.set(0,wy,ZO-218);")
rep("[[-13.5,-197.5],[-10.2,-200.8],[-12.6,-201.6],[-9.6,-197.2],[-14.6,-200.2]].forEach(([x,z],i)=>{const l=new THREE.Mesh(lg,lm);l.position.set(x,pondL+.075,z);",
    "[[-13.5,-197.5],[-10.2,-200.8],[-12.6,-201.6],[-9.6,-197.2],[-14.6,-200.2]].forEach(([x,z],i)=>{const l=new THREE.Mesh(lg,lm);l.position.set(x,pondL+.075,z+ZO);")
rep("&&Math.hypot(x,z+218)>3&&Math.abs(x)<38&&z>-248&&z<-175.2;","&&Math.hypot(x,z-ZO+218)>3&&Math.abs(x)<38&&z>ZO-248&&z<ZO-175.2;")
rep("else{cx=R2(-36,36);cz=R2(-247,-176)}","else{cx=R2(-36,36);cz=R2(-247,-176)+ZO}")
rep("lush=vnoise(cx/4+1,cz/4+8)","lush=vnoise(cx/4+1,(cz-ZO)/4+8)")
rep("gm.count=k;gm.receiveShadow=true;G.add(cull(gm,'hill',-164))}","gm.count=k;gm.receiveShadow=true;G.add(cull(gm,'hill',ZO-164))}")
rep("else{cx=R2(-30,30);cz=R2(-244,-178)}","else{cx=R2(-30,30);cz=R2(-244,-178)+ZO}")
rep("G.add(cull(stems,'hill',-164),cull(heads,'hill',-164))}","G.add(cull(stems,'hill',ZO-164),cull(heads,'hill',ZO-164))}")
rep("star=bb('star',4.5,hf(4.5,-212)+1.8,-212,1.7,","star=bb('star',4.5,hf(4.5,ZO-212)+1.8,ZO-212,1.7,")
rep("callout(4.5,-212,1.4,'',winGame);","callout(4.5,ZO-212,1.4,'',winGame);")
rep("const m=z===3,c=z===2,d=m?SUN4:c?SUN3:SUN0,ctr=[0,8,-212],","const m=z===3,c=z===2,d=m?SUN4:c?SUN3:SUN0,ctr=[0,8,ZO-212],")
rep("function countZone(G){let t=0;G.traverse(o=>{if(o.isMesh)t+=","function countZone(G){let t=0;G.traverse(o=>{if(o.isMesh&&!o.userData.lod)t+=")

# ---------- collision: zone 2's ground has real cliff faces ----------
rep("function blocked(x,z,y){const r=.35;for(const s of solids){if(s.t==='h')continue;let inside;",
    "function blocked(x,z,y){const r=.35;for(const s of solids){if(s.t==='h'){if(s.wall&&x>=s.x0&&x<=s.x1&&z>=s.z0&&z<=s.z1){const q=.3,t=y+.55;if(s.fn(x,z)>t||s.fn(x+q,z)>t||s.fn(x-q,z)>t||s.fn(x,z+q)>t||s.fn(x,z-q)>t)return true}continue}let inside;")

# ---------- zone switching ----------
rep("const PSNEAR=15,PSFAR=50;","const HAZEC=new THREE.Color(HAZE2[0]/255,HAZE2[1]/255,HAZE2[2]/255),BG2=new THREE.Color();")
rep("  scene.fog.color.copy(lo?PSFOG:hi?FOG4:SKYFOG);scene.fog.near=lo?PSNEAR:hi?30:70;scene.fog.far=lo?PSFAR:hi?340:360;\n  scene.background=lo?PSFOG:null;skyG.visible=!lo;psSky.visible=lo;\n  camera.far=lo?PSFAR+1:1200;camera.updateProjectionMatrix();   // the PS1 simply stops drawing where the fog ends\n  PSU.fogN.value=lo?PSNEAR:70;PSU.fogF.value=lo?PSFAR:360;PSU.fogC.value.set(...(lo?[PSFOG.r,PSFOG.g,PSFOG.b]:[SKYFOG.r,SKYFOG.g,SKYFOG.b]));",
    "  scene.fog.color.copy(lo?HAZEC:hi?FOG4:SKYFOG);scene.fog.near=lo?HAZEN:hi?30:70;scene.fog.far=lo?HAZEF:hi?340:360;\n  BG2.copy(HAZEC);scene.background=lo?BG2:null;skyG.visible=!lo;psSky.visible=lo;\n  // in zone 2 the far world is PS1 stand-ins and a painting; the real zones 3 and 4 wait behind the misty pass\n  z2far.visible=lo;Z[2].visible=Z[3].visible=!lo;SKYU.mist.value=0;SAFE.length=0;\n  camera.far=lo?560:1200;camera.updateProjectionMatrix();\n  PSU.fogN.value=lo?HAZEN:70;PSU.fogF.value=lo?HAZEF:360;PSU.fogC.value.set(...(lo?[HAZEC.r,HAZEC.g,HAZEC.b]:[SKYFOG.r,SKYFOG.g,SKYFOG.b]));")

# ---------- main loop ----------
rep("    P.x=clamp(P.x,P.z<-174.5?-38:-21,P.z<-174.5?38:21);P.z=clamp(P.z,-247,11);","    {const b=BOUNDS[zoneOf(P.z)];P.x=clamp(P.x,b[0],b[1]);P.z=clamp(P.z,ZO-247,11)}")
rep("    if(zone===1&&P.y<-.85&&P.z<-73.5&&P.z>-92.5){fx(['splash_1','splash_2'],P.x,-.6,P.z,1.6,.5);respawn()}",
    "    // zone 2 water: a splash, then back to the last dry spot Pip stood on (not all the way to the gate)\n    if(zone===1){if(P.ground&&P.y>V2.WL+.25){safeT-=dt;if(safeT<=0){safeT=.25;SAFE.push([P.x,P.y,P.z]);if(SAFE.length>6)SAFE.shift()}}\n      if(P.y<V2.WL-.15){fx(['splash_1','splash_2'],P.x,V2.WL+.4,P.z,1.6,.5);const s=SAFE[0];if(s){P.x=s[0];P.y=s[1];P.z=s[2];P.vx=P.vz=P.vy=0;P.inv=1.2;SAFE.length=1}else respawn()}}")
rep("e.o.m.position.set(e.x,e.y,e.z);e.sh.position.set(e.x,e.y+.04,e.z);","e.o.m.position.set(e.x,e.y,e.z);e.sh.position.set(e.x,e.y+.04,e.z);e.sh.visible=e.o.m.parent.visible;")
rep("star.m.position.y=hf(4.5,-212)+1.8+Math.sin(elapsed*2)*.15;","star.m.position.y=hf(4.5,ZO-212)+1.8+Math.sin(elapsed*2)*.15;")
rep("  updateWater(dt);WIND.t.value=elapsed;updateSwirls(dt);","  updateZone2(dt);WIND.t.value=elapsed;updateSwirls(dt);")
rep("skyG.position.set(camera.position.x,0,camera.position.z);if(psSky)psSky.position.copy(camera.position);updateCull();","skyG.position.set(camera.position.x,0,camera.position.z);updateCull();")
# zone 2 camera: slide in rather than sit inside a cliff or outside a cave
rep("  const Y=yaw+cineOff,dist=cine?8.5:morph?5.4:7.5;",
    "  const Y=yaw+cineOff;let dist=cine?8.5:morph?5.4:7.5;\n  if(zone===1&&z2){const cp=Math.cos(pitch),sx=Math.sin(Y)*cp,sy=Math.sin(pitch),sz=Math.cos(Y)*cp;let free=dist;for(let t=1;t<=dist+.3;t+=.35)if(z2.solidAt(camT.x+sx*t,camT.y+sy*t,camT.z+sz*t)){free=Math.max(2.3,t-.6);break}\n    camD=free<camD?lerp(camD,free,Math.min(1,dt*16)):lerp(camD,free,Math.min(1,dt*3.5));dist=Math.min(dist,camD)}else camD=dist;")
rep("const camT=new THREE.Vector3(0,1,8);let last=performance.now()/1000,elapsed=0;","const camT=new THREE.Vector3(0,1,8);let last=performance.now()/1000,elapsed=0,camD=7.5;")

# ---------- boot ----------
rep("    const b=$('#play');b.disabled=false;b.focus();","    $('#coinN').textContent=`0 / ${COINS.length}`;$('#coinTot').textContent=COINS.length;\n    const b=$('#play');b.disabled=false;b.focus();")
rep("qz,pr:renderer.getPixelRatio()})};","qz,pr:renderer.getPixelRatio(),nCoins:COINS.length,got:coinsGot,chunks:CH2.map(c=>c.near?1:0).join(''),ended})\n      ,HIDE_SPOTS,z2:()=>z2,ZO,GATES,V2,dbg:{scene,renderer,camera,THREE,Z,CH2,render,groundAt,blocked,setZone,zoneOf,COINS,EN,CALL,LIGHTS2,IMG,PSU,solids}};")
open('/home/claude/clover/index.html','w').write(s)
print('built',len(s))
