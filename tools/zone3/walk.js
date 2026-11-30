// Drive Pip with the real controls (W + camera direction + Space) along a route. usage: node work3/walk.js <routefile.json> [shotdir]
// route file: {start:[x,y,z], legs:[[x,z,{j,t,r}],...]}  — z given directly
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const R=JSON.parse(fs.readFileSync(process.argv[2])),shotdir=process.argv[3];
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+(R.page||'index.html'));await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
 const out=await pg.evaluate((R)=>{const C=window.__clover,P=C.P,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),log=[];
  P.x=R.start[0];P.y=R.start[1];P.z=R.start[2];P.vx=P.vy=P.vz=0;C.step(R.settle||200);
  for(const [x,z,o={}] of R.legs){let n=0,last=[P.x,P.z],still=0,jumped=false,ok=false,splash=0;const max=o.t||330,rad=o.r||.45;
   if(o.w==='bounce'){let g=0;while(g++<200&&!(P.vy>14))C.step(1)}   // like a player who holds the stick from the moment of the bounce
   key('KeyW',1);
   while(n++<max){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<rad&&(P.ground||o.air)){ok=true;break}C.setYaw(Math.atan2(-dx,-dz));
    if(o.j&&!jumped&&P.ground&&(!o.jd||d<o.jd)){key('Space',1);key('Space',0);jumped=true}
    const px=P.x,pz=P.z;C.step(1);if(Math.hypot(P.x-px,P.z-pz)>3)splash++;
    const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground&&!o.nj){if(++still>5){key('Space',1);key('Space',0);still=0}}else still=0}
   key('KeyW',0);for(let k=0;k<4;k++)C.step(1);const i=C.info();
   log.push({n:o.n||'',to:[x,z],at:[+P.x.toFixed(2),+P.y.toFixed(2),+P.z.toFixed(2)],steps:n,ok,splash,got:i.got,zone:i.zone})}
  const i=C.info();return{log,got:i.got,n:i.nCoins,missed:C.dbg.COINS.filter(c=>!c.got&&c.z<R.zmax&&c.z>R.zmin).map(c=>[+c.x.toFixed(1),+c.y.toFixed(2),+(C.Z3-c.z).toFixed(1)]),en:C.dbg.EN.filter(e=>e.alive).length}},R);
 let bad=0;for(const l of out.log){const f=!l.ok||l.splash;if(f)bad++;if(f||process.argv[4]==='v')console.log((f?'PROBLEM ':'ok      ')+JSON.stringify(l))}
 console.log(`legs ${out.log.length}, problems ${bad}, coins ${out.got}/${out.n}, zone-3 coins missed ${out.missed.length}: ${JSON.stringify(out.missed)} (as x,y,steps-north)`);
 if(shotdir){await pg.evaluate(()=>window.__clover.hold(false));await new Promise(r=>setTimeout(r,1500));await pg.screenshot({path:shotdir+'/walk_end.png'})}
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await b.close()})();
