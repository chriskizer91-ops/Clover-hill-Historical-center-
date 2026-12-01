/* ---------------- sound ----------------
   Plain Web Audio. Every sound is a decoded buffer. Buses: music, ambience (zone beds and the sounds of things in the world),
   effects (with a quieter sub-bus for footsteps), all into one master, then a limiter so nothing clips.
   Nothing makes a sound until the Play tap. Files are fetched after the pictures have loaded, so the start screen never waits;
   zone 1's sounds come first, then the music, then each zone in order. */
const SFX=(()=>{
  const DIR='assets/sfx/',MUSIC='music_unhurried_exploration';
  const OGG=new Set(['amb_z1_meadow','amb_z2_creek','amb_z3_seaside','amb_z4_hilltop','spot_chimney','spot_thornbug','spot_torch','spot_waterfall','spot_waterfall_ps1','spot_windmill']);
  const EVS=['coin','jump','land','stomp','hit','splash'];
  // which footstep surfaces each zone has its own sound for (anything else uses that zone's grass step; zone 3 has no grass step, so sand)
  const STEPS=[['grass'],['grass','stone','wood'],['sand','wade'],['grass','stone','wade']],STEP_BASE=['grass','grass','sand','grass'];
  const zfiles=z=>{const n=z+1,a=EVS.map(e=>`z${n}_${e}`);if(n>=3)a.push(`z${n}_bounce`);for(const s of STEPS[z])for(let k=1;k<=3;k++)a.push(`z${n}_step_${s}_${k}`);return a};
  const ORDER=[...zfiles(0),'amb_z1_meadow','tip_bubble','spot_thornbug','gate_1_picture_to_voxels',MUSIC,
    ...zfiles(1),'amb_z2_creek','spot_waterfall_ps1','spot_torch','gate_2_voxels_to_triangles',
    ...zfiles(2),'amb_z3_seaside','spot_chimney','spot_lighthouse','gate_3_triangles_to_real',
    ...zfiles(3),'amb_z4_hilltop','spot_waterfall','spot_windmill','star_collect','level_clear'];
  const FILES=new Set(ORDER);
  // zone beds and zone spot loops are big once decoded, so they are kept decoded only in and next to their own zone
  const BIGZ={amb_z1_meadow:0,amb_z2_creek:1,amb_z3_seaside:2,amb_z4_hilltop:3,spot_waterfall_ps1:1,spot_torch:1,spot_chimney:2,spot_waterfall:3,spot_windmill:3};
  const AMB=['amb_z1_meadow','amb_z2_creek','amb_z3_seaside','amb_z4_hilltop'];
  /* ---- the mix ----
     Every file was already made at its own loudness by the sound work (effects about -14 to -19, tips -25, beds -28, spots -26),
     so each plays at its own level. Only the footsteps are turned down, to sit among the quietest things in the mix. */
  const STEP_GAIN=.4;   // -8 dB: footsteps about -34, under the tip bloop (-25) and the landing thump (-21)
  // Music: level 6 is as loud as the zone beds (the track is -20.4 LUFS, the beds -28), level 1 is a sixth of that,
  // and every step between is the same size: 20*log10(6)/5 = 3.11 dB.
  const MUS6=Math.pow(10,(-28-(-20.44))/20),MSTEP=20*Math.log10(6)/5;
  const MUSG=[0,1,2,3,4,5,6].map(n=>n?MUS6*Math.pow(10,-(6-n)*MSTEP/20):0);   // MUSG[0] is Off
  const LOOP_AT=129.92;   // the tune's last chord lands at 127.25 s and rings; one bar later (4 beats of 0.667 s) it starts again while the ring fades under it
  const XF=2.5;           // ambience crossfade at a gate, seconds
  const LIM={threshold:-4,knee:4,ratio:20,attack:.002,release:.2},MAKEUP=.834;   // the limiter adds its own automatic makeup gain (+1.58 dB, measured); this takes it back out, so quiet sounds pass at exactly their own level
  let ctx=null,N={},started=false,preloading=false,lvl=1;
  try{const s=localStorage.getItem('cloverHill.music');if(s==='off')lvl=0;else if(+s>=1&&+s<=6)lvl=+s}catch(e){}
  const RAW={},BUF={},PEND={},ERR=[],LOG=[],COUNT={},T0=performance.now();
  const lg=(ev,o={})=>{const e=Object.assign({ev,t:ctx?+ctx.currentTime.toFixed(3):null,ms:Math.round(performance.now()-T0),g:+elapsed.toFixed(2),z:zone+1},o);LOG.push(e);if(LOG.length>30000)LOG.splice(0,10000);if(o.file)COUNT[o.file]=(COUNT[o.file]||0)+1;return e};
  const canOgg=(()=>{try{return!!document.createElement('audio').canPlayType('audio/ogg; codecs="vorbis"')}catch(e){return false}})();
  /* ---- loading ---- */
  async function fetchOne(id,exts){for(const ext of exts){try{const r=await fetch(DIR+id+'.'+ext);if(!r.ok)throw new Error('HTTP '+r.status);
      RAW[id]={ab:await r.arrayBuffer(),ext,rest:exts.slice(exts.indexOf(ext)+1)};lg('fetched',{id,ext,kb:Math.round(RAW[id].ab.byteLength/1024)});want(id);return}catch(e){ERR.push(id+'.'+ext+' '+e.message)}}}
  function preload(){if(preloading)return;preloading=true;let i=0;const next=()=>{if(i>=ORDER.length)return;const id=ORDER[i++];fetchOne(id,OGG.has(id)&&canOgg?['ogg','mp3']:['mp3']).then(next)};for(let k=0;k<3;k++)next()}
  const near=id=>!(id in BIGZ)||Math.abs(BIGZ[id]-zone)<=1;
  function want(id){if(!ctx||BUF[id]||PEND[id]||!RAW[id]||!near(id))return;const R=RAW[id],keep=id in BIGZ;PEND[id]=1;
    ctx.decodeAudioData(keep?R.ab.slice(0):R.ab).then(b=>{delete PEND[id];BUF[id]=b;if(!keep)delete RAW[id];ready(id)},
      e=>{delete PEND[id];ERR.push('decode '+id+'.'+R.ext);delete RAW[id];if(R.rest.length)fetchOne(id,R.rest)})}
  const WQ=[];   // a one-shot asked for in the moment its sound is still being decoded (the first tip, right on the Play tap) plays as soon as it is ready
  function ready(id){for(let i=WQ.length-1;i>=0;i--){const q=WQ[i];if(q.id!==id)continue;WQ.splice(i,1);if(performance.now()-q.at<900)play(id,q.o)}if(id===MUSIC)musicStart();if(AMB[zone]===id&&ambWant===zone)ambTo(zone,1.5)}
  function tidy(){for(const id in BIGZ)if(BUF[id]&&!near(id)&&!busy(id))delete BUF[id];for(const id in RAW)want(id)}
  /* ---- the graph ---- */
  function graph(){const c=ctx;
    N.master=c.createGain();N.lim=c.createDynamicsCompressor();for(const k in LIM)N.lim[k].value=LIM[k];N.post=c.createGain();N.post.gain.value=MAKEUP;
    N.master.connect(N.lim);N.lim.connect(N.post);N.post.connect(c.destination);
    N.music=c.createGain();N.music.gain.value=MUSG[lvl];N.duck=c.createGain();N.mfade=c.createGain();N.mfade.connect(N.duck);N.duck.connect(N.music);N.music.connect(N.master);
    N.amb=c.createGain();N.amb.connect(N.master);
    N.sfx=c.createGain();N.sfx.connect(N.master);N.steps=c.createGain();N.steps.gain.value=STEP_GAIN;N.steps.connect(N.sfx)}
  const ramp=(p,v,tc=.05)=>{const t=ctx.currentTime;p.cancelScheduledValues(t);p.setValueAtTime(p.value,t);p.setTargetAtTime(v,t,tc)};
  const VO=new Set();let PAN=!!(window.StereoPannerNode);
  function play(id,{bus='sfx',gain=1,rate=1,pan=0,loop=false,offset=0,ev=null,extra=null}={}){
    if(!ctx)return null;const b=BUF[id];if(!b){const soon=!loop&&(PEND[id]||RAW[id]);if(soon)WQ.push({id,o:arguments[1],at:performance.now()});lg(ev||id,{file:id,miss:1,queued:!!soon});return null}
    const s=ctx.createBufferSource();s.buffer=b;s.loop=loop;s.playbackRate.value=rate;const g=ctx.createGain();g.gain.value=gain;s.connect(g);let p=null;
    if(PAN){p=ctx.createStereoPanner();p.pan.value=pan;g.connect(p);p.connect(N[bus])}else g.connect(N[bus]);
    const v={id,s,g,p,t:ctx.currentTime,loop};s.start(ctx.currentTime,offset%b.duration);VO.add(v);s.onended=()=>{VO.delete(v);try{g.disconnect();p&&p.disconnect()}catch(e){}};
    if(!loop&&VO.size>40){let o=null;for(const q of VO)if(!q.loop&&(!o||q.t<o.t))o=q;if(o)stop(o,.03)}
    lg(ev||id,Object.assign({file:id,bus,gain:+gain.toFixed(3),rate:+rate.toFixed(3),pan:+(+pan).toFixed(2),loop},extra||{}));return v}
  function stop(v,f=.05){if(!v||v.dead)return;v.dead=true;const t=ctx.currentTime;try{v.g.gain.cancelScheduledValues(t);v.g.gain.setValueAtTime(v.g.gain.value,t);v.g.gain.linearRampToValueAtTime(0,t+f);v.s.stop(t+f+.02)}catch(e){}}
  const busy=id=>{for(const v of VO)if(v.id===id&&!v.dead)return true;return false};
  /* ---- music: one track, looped by scheduling each pass on the audio clock ---- */
  const MU={on:false,next:0,n:0};
  function musicStart(){if(!ctx||MU.on||!BUF[MUSIC]||!started)return;MU.on=true;MU.next=ctx.currentTime+.08;const f=N.mfade.gain,t=ctx.currentTime;f.setValueAtTime(0,t);f.linearRampToValueAtTime(1,t+2.5);lg('music-start',{level:lvl,gain:MUSG[lvl]});pump()}
  function pump(){if(!MU.on)return;while(MU.next<ctx.currentTime+6){const s=ctx.createBufferSource();s.buffer=BUF[MUSIC];s.connect(N.mfade);s.start(MU.next);
    lg('music-pass',{file:MUSIC,bus:'music',at:+MU.next.toFixed(3),pass:++MU.n,len:+BUF[MUSIC].duration.toFixed(3)});s.onended=()=>{try{s.disconnect()}catch(e){}};MU.next+=LOOP_AT}}
  function setLevel(n,flash=true){lvl=n;try{localStorage.setItem('cloverHill.music',n?String(n):'off')}catch(e){}if(ctx)ramp(N.music.gain,MUSG[n],.06);lg('music-level',{level:n,gain:+MUSG[n].toFixed(5),db:n?+(20*Math.log10(MUSG[n])).toFixed(2):null});ui(flash)}
  const cycle=()=>setLevel(lvl===6?0:lvl===0?1:lvl+1);
  function duck(db,hold,back=2){if(!ctx)return;const p=N.duck.gain,t=ctx.currentTime,v=Math.pow(10,db/20);p.cancelScheduledValues(t);p.setValueAtTime(p.value,t);p.linearRampToValueAtTime(v,t+.3);p.setValueAtTime(v,t+hold);p.linearRampToValueAtTime(1,t+hold+back)}
  /* ---- ambience: one bed per zone, crossfaded at the gates (equal-power: four short ramps along a quarter sine) ---- */
  let amb=null,ambWant=0;
  const fadeTo=(p,to,d)=>{const t=ctx.currentTime,v=p.value;p.cancelScheduledValues(t);p.setValueAtTime(v,t);for(const k of[.25,.5,.75,1]){const s=Math.sin(k*PI/2);p.linearRampToValueAtTime(to>v?v+(to-v)*s:to+(v-to)*Math.cos(k*PI/2),t+d*k)}};
  function ambTo(z,d=XF){if(!ctx)return;ambWant=z;if(amb&&amb.z===z&&!amb.v.dead)return;
    if(amb){const o=amb;fadeTo(o.v.g.gain,0,d);o.v.dead=true;o.v.s.stop(ctx.currentTime+d+.1);lg('amb-out',{file:o.v.id,over:d});amb=null}
    const id=AMB[z];if(!BUF[id]){want(id);lg('amb-wait',{file:id});return}
    const v=play(id,{bus:'amb',gain:0,loop:true,ev:'amb-in',extra:{over:d}});if(!v)return;fadeTo(v.g.gain,1,d);amb={z,v}}
  /* ---- things in the world that make a sound: placed in 3D, panned to the camera's left/right, quieter with distance from Pip ---- */
  const SPOT=[];
  function spots(){if(SPOT.length)return;const s=(id,z,p,ref,max,o={})=>SPOT.push(Object.assign({id,z,p,ref,max,v:null,off:0},o));
    s('spot_waterfall_ps1',1,[-17.5,-2,-150.2],4,32);                                  // zone 2: the waterfall into the plunge pool
    s('spot_torch',1,[-39.2,-3.1,-97.2],1.6,10);s('spot_torch',1,[-42.6,-3.1,-105.3],1.6,10);   // zone 2: the two grotto torches
    s('spot_chimney',2,[-31.3,5.2,zv(66.7)],2.5,16);                                    // zone 3: the hut chimney
    s('spot_waterfall',3,[-46,12,G4-102.3],6,55);                                       // zone 4: the waterfall and its spray
    s('spot_windmill',3,[L4.S.x,L4.HS+8,G4-L4.S.v],5,40)}                              // zone 4: the windmill's sails
  const _r=new THREE.Vector3();
  const fall=(d,ref,max)=>(d<=ref?1:ref/d)*(1-smooth((d-max*.6)/(max*.4)));
  const panOf=(x,y,z,d,ref)=>{const dx=x-camera.position.x,dy=y-camera.position.y,dz=z-camera.position.z,l=Math.hypot(dx,dy,dz)||1;return clamp((dx*_r.x+dy*_r.y+dz*_r.z)/l,-1,1)*.75*Math.min(1,d/ref)};
  function place(o,x,y,z,bus,tc){const d=Math.hypot(x-P.x,y-(P.y+.6),z-P.z),g=o.z===zone&&!o.gone?fall(d,o.ref,o.max)*(o.g||1):0;
    if(g>.001&&!o.v&&BUF[o.id]){o.v=play(o.id,{bus,gain:0,loop:true,offset:o.off||Math.random()*20,ev:'spot-on',extra:{d:+d.toFixed(1)}});o.idle=0}
    if(!o.v)return;ramp(o.v.g.gain,g,tc);if(o.v.p)ramp(o.v.p.pan,panOf(x,y,z,d,o.ref),.08);o.gain=g;o.d=d;
    if(g<=.001){o.idle+=3*DT;if(o.idle>2){stop(o.v,.1);lg('spot-off',{file:o.id});o.v=null}}else o.idle=0}
  const BUGV=new Map(),HORN={t:6};
  let tk=0;
  function world(){tk++;if(tk%3)return;spots();_r.set(1,0,0).applyQuaternion(camera.quaternion);
    for(const o of SPOT)place(o,o.p[0],o.p[1],o.p[2],'amb',.15);
    // Thornbugs chitter only while alive and close (the nearest two within 8 m)
    const near=[];EN.forEach((e,i)=>{if(!e.alive||zoneOf(e.a.z)!==zone)return;const d=Math.hypot(e.x-P.x,e.y-P.y,e.z-P.z);if(d<9)near.push([d,i])});near.sort((a,b)=>a[0]-b[0]);const keep=new Set(near.slice(0,2).map(q=>q[1]));
    for(const i of keep)if(!BUGV.has(i))BUGV.set(i,{id:'spot_thornbug',z:zone,ref:1.5,max:8,v:null,off:i*1.7});
    for(const [i,o] of BUGV){const e=EN[i];o.gone=!e.alive||!keep.has(i);o.z=zone;place(o,e.x,e.y+.4,e.z,'sfx',e.alive?.1:.03);if(o.gone&&!o.v)BUGV.delete(i)}
    // zone 3: the lighthouse foghorn, now and then, while Pip is in earshot
    if(zone===2&&z3&&z3.lamp){const p=z3.lamp.getWorldPosition(_v),d=Math.hypot(p.x-P.x,p.y-P.y,p.z-P.z);HORN.t-=3*DT;
      if(d<85&&HORN.t<=0&&BUF.spot_lighthouse){HORN.t=22+Math.random()*12;play('spot_lighthouse',{bus:'amb',gain:fall(d,20,85),pan:panOf(p.x,p.y,p.z,d,20),ev:'foghorn',extra:{d:+d.toFixed(1)}})}}else HORN.t=Math.min(HORN.t,6)}
  const _v=new THREE.Vector3();let DT=.033;
  /* ---- footsteps: one on each footfall of Pip's run, chosen by what he is standing on ---- */
  const dSeg=(x,z,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz),0,1);return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t)};
  function surface(){const x=P.x,z=P.z,pad=groundAt(x,z,P.y+.1,.3)[1];
    if(zone===0)return Math.abs(x)<1.7&&z<10.5&&z>-61?'dirt':'grass';
    if(zone===1){if(pad&&pad.t!=='h'){if(pad.t==='box'&&pad.x0>=-1.7&&pad.x1<=1.7&&pad.z0>=-122&&pad.z1<=-105)return'wood';   // the bridge
        if(pad.t==='box'&&pad.x0<=-22&&pad.x1>=-13&&pad.z1<=-130)return'wood';return'stone'}                                   // the fallen log; every other block is stone or rock
      const k=z2?z2.kind(x,z):-1;if(k===T.CAVE||k===T.ALC||k===T.CRAG)return'stone';if(x>23.5&&x<31.5&&z<-79&&z>-86.5)return'stone';   // grotto, crags, the hut's flagstones
      if(k===T.RAMP||k===T.PASS)return'dirt';for(let i=1;i<PATH2.length;i++)if(dSeg(x,z,PATH2[i-1],PATH2[i])<1.5)return'dirt';return'grass'}
    if(zone===2){if(P.y<WL3-.04)return'wade';if(pad&&pad.g===1)return'grass';if(pad&&pad.t==='h'&&pad.x1-pad.x0>60)return'sand';return pad&&pad.t==='poly'?'stone':'wood'}
    {const v=G4-z,wl=water4(x,v);if(wl>-90&&wl>P.y+.02)return'wade';if(pad&&pad.bounce)return'grass';
      if(pad&&pad.t!=='h')return'stone';                                                                                     // ruin columns and walls, rock stairs, boulders
      if(pad&&pad.x1-pad.x0<60)return Math.hypot(x-Z4.bridge.x,v-Z4.bridge.v)<6?'stone':'wood';                              // the stone footbridge; the fallen logs
      if(Math.hypot(x-L4.ruins.x,v-L4.ruins.v)<6.3||Math.hypot(x-L4.S.x,v-L4.S.v+1.5)<8.3)return'stone';return'grass'}}       // ruin paving, the windmill's plaza
  const ST={ph:null,last:0,n:0,landT:0,air:0};
  function steps(dt){const spd=Math.hypot(P.vx,P.vz);ST.landT-=dt;
    if(!playing||ended||morph||locked>0||!P.ground||spd<=.8||P.knock>0){ST.ph=null;return}
    const ph=zone<=1?Math.floor(P.anim*.75):Math.floor((P.anim*2.25-PI/2)/PI);   // flat and voxel Pip: each runA frame; modelled Pip: each time a leg reaches the end of its swing
    if(ST.ph===null){ST.ph=ph;return}if(ph===ST.ph)return;ST.ph=ph;if(ST.landT>0)return;
    const s=surface(),f=STEPS[zone].includes(s)?s:STEP_BASE[zone];let n=1+Math.floor(Math.random()*3);if(n===ST.n)n=n%3+1;ST.n=n;
    play(`z${zone+1}_step_${f}_${n}`,{bus:'steps',gain:.85+Math.random()*.3,rate:1+(Math.random()*2-1)*.04,ev:'step',extra:{surf:s}})}
  /* ---- the gates: each change-over sound is started so its big moment lands with Pip's ---- */
  const GDEL=[0,.25,.4,.6],GID=[null,'gate_1_picture_to_voxels','gate_2_voxels_to_triangles','gate_3_triangles_to_real'];let gm=null,gFired=false;
  function gates(){if(morph&&morph!==gm){gm=morph;gFired=false}if(morph&&!gFired&&morph.t>=GDEL[morph.to]){gFired=true;play(GID[morph.to],{ev:'gate',extra:{gate:morph.to,mt:+morph.t.toFixed(2)}})}}
  /* ---- events from the game ---- */
  const CV=[];let lastCoin=-9;
  function ev(name,o={}){if(!ctx||!started)return;try{const z=zone+1;
    if(name==='coin'){const t=ctx.currentTime;for(let i=CV.length-1;i>=0;i--)if(CV[i].dead||t-CV[i].t>1.8)CV.splice(i,1);const fast=t-lastCoin<.3;lastCoin=t;
      // coins grabbed one after another: the last ring is cut short (40 ms fade) and the new one is a little softer, so a run of coins is a bright chain, never a pile-up
      while(CV.length>=(fast?1:2))stop(CV.shift(),fast?.04:.06);const v=play(`z${z}_coin`,{gain:fast?.8:1,ev:'coin',extra:{fast}});if(v)CV.push(v);return}
    if(name==='land'){const vy=o.vy||0;if(vy>-5.5)return;ST.landT=.14;play(`z${z}_land`,{gain:clamp((-vy-3)/7,.45,1),ev:'land',extra:{vy:+vy.toFixed(1)}});return}
    if(name==='tip')return play('tip_bubble',{gain:.85,ev:'tip'});
    if(name==='star'){duck(-9,6.5,2.5);return play('star_collect',{ev:'star'})}
    if(name==='clear')return play('level_clear',{ev:'clear'});
    const id=`z${z}_${name}`;if(!FILES.has(id))return lg(name,{none:1});play(id,{gain:o.gain||1,ev:name})}catch(e){ERR.push('ev '+name+' '+e.message)}}
  function tick(dt){if(!ctx||!started)return;DT=dt;try{steps(dt);gates();world();if(zone!==ambWant||(!amb&&BUF[AMB[zone]])){ambTo(zone);tidy()}pump()}catch(e){if(ERR.length<50)ERR.push('tick '+e.message)}}
  /* ---- the Play tap starts it all; a locked screen or hidden tab pauses it ---- */
  function unlock(){if(ctx){if(ctx.state!=='running')ctx.resume();return}const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
    try{ctx=new AC({latencyHint:'interactive'})}catch(e){try{ctx=new AC()}catch(e2){return}}graph();started=true;ctx.resume();lg('start',{state:ctx.state,rate:ctx.sampleRate});
    preload();for(const id in RAW)want(id);ambTo(zone,1.5);musicStart();
    setInterval(()=>{try{pump()}catch(e){}},1000)}   // the next pass is queued on the audio clock even if the game's frame loop is busy
  const wake=()=>{if(ctx&&started&&!document.hidden&&ctx.state!=='running')ctx.resume().then(()=>lg('wake',{state:ctx.state}),()=>{})};
  document.addEventListener('visibilitychange',()=>{if(!ctx)return;if(document.hidden){ctx.suspend();lg('suspend',{why:'hidden'})}else if(started){ctx.resume();lg('resume',{why:'visible'})}});
  addEventListener('pagehide',()=>{if(ctx){ctx.suspend();lg('suspend',{why:'pagehide'})}});addEventListener('pageshow',()=>{if(ctx&&started&&!document.hidden)ctx.resume()});
  addEventListener('pointerdown',wake,true);addEventListener('keydown',wake,true);
  /* ---- the music button: one round button next to ?; each tap goes 1, 2 ... 6, Off, 1 ---- */
  let flashT=null;
  function ui(flash){const b=$('#musBtn');if(!b)return;b.classList.toggle('off',!lvl);[...b.querySelectorAll('#musDots i')].forEach((d,i)=>d.classList.toggle('on',i<lvl));
    b.setAttribute('aria-label',lvl?`Music volume ${lvl} of 6. Tap to change`:'Music off. Tap to turn it on');
    if(flash){$('#musN').textContent=lvl?lvl:'Off';b.classList.add('flash');clearTimeout(flashT);flashT=setTimeout(()=>b.classList.remove('flash'),900)}}
  function init(){const b=$('#musBtn');ui(false);b.addEventListener('click',()=>{cycle();b.blur();cv.focus()});
    addEventListener('keydown',e=>{if(e.code==='KeyM'&&!e.repeat)cycle()});$('#play').addEventListener('click',unlock)}
  /* ---- test hook: window.__clover.audio ---- */
  const api={log:LOG,counts:COUNT,errors:ERR,MUSG,STEP_GAIN,LOOP_AT,MAKEUP,LIM,ORDER,surface,cycle,setLevel,ev,
    level:()=>lvl,ctx:()=>ctx,buf:id=>BUF[id],tap:n=>N.post.connect(n),spotPan:id=>{for(const v of VO)if(v.id===id&&v.p&&!v.dead)return+v.p.pan.value.toFixed(2);return null},
    state:()=>({ctx:ctx&&ctx.state,rate:ctx&&ctx.sampleRate,time:ctx&&ctx.currentTime,level:lvl,ogg:canOgg,
      bus:ctx&&{master:N.master.gain.value,music:N.music.gain.value,musicFade:N.mfade.gain.value,duck:N.duck.gain.value,amb:N.amb.gain.value,sfx:N.sfx.gain.value,steps:N.steps.gain.value,post:N.post.gain.value},
      amb:amb&&{file:amb.v.id,gain:amb.v.g.gain.value},voices:[...VO].filter(v=>!v.dead).map(v=>[v.id,+v.g.gain.value.toFixed(3)]),fetched:ORDER.filter(id=>RAW[id]||BUF[id]).length,decoded:Object.keys(BUF),pending:Object.keys(PEND),
      spots:SPOT.map(o=>[o.id,o.v?1:0,+(o.gain||0).toFixed(3),+(o.d||0).toFixed(1)]),bugs:[...BUGV].map(([i,o])=>[i,o.v?1:0,+(o.gain||0).toFixed(3)]),music:{on:MU.on,next:MU.next,passes:MU.n},errors:ERR.length}),
    // the same graph on an OfflineAudioContext, for measuring the mix: items are [time, file, bus, gain, rate, loop]
    render:async(dur,items,o={})=>{const sr=ctx?ctx.sampleRate:48000,c=new OfflineAudioContext(2,Math.ceil(dur*sr),sr),K={};
      K.master=c.createGain();K.lim=c.createDynamicsCompressor();for(const k in LIM)K.lim[k].value=LIM[k];K.post=c.createGain();K.post.gain.value=MAKEUP;
      if(o.raw)K.master.connect(c.destination);else{K.master.connect(K.lim);K.lim.connect(K.post);K.post.connect(c.destination)}
      K.music=c.createGain();K.music.gain.value=o.music===undefined?MUSG[lvl]:MUSG[o.music];K.amb=c.createGain();K.sfx=c.createGain();K.steps=c.createGain();K.steps.gain.value=STEP_GAIN;
      K.steps.connect(K.sfx);for(const k of['music','amb','sfx'])if(!o.solo||o.solo===k||(o.solo==='steps'&&k==='sfx'))K[k].connect(K.master);
      for(const [t,id,bus,g,r,loop,off] of items){if(o.solo==='steps'&&bus!=='steps')continue;const b=id instanceof AudioBuffer?id:BUF[id];if(!b)continue;const s=c.createBufferSource();s.buffer=b;s.loop=!!loop;s.playbackRate.value=r||1;
        const gg=c.createGain();gg.gain.value=g;s.connect(gg);gg.connect(K[bus]);s.start(t,off||0)}
      const out=await c.startRendering();return[out.getChannelData(0),out.getChannelData(1)]}};
  return{ev,tick,init,pre:preload,api}
})();
