// walk zone 4 with the real controls: node work4/walk.js '<json legs [[x,v,{opts}],...]>' [startX,startV]  -> log per leg
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const legs=JSON.parse(process.argv[2].startsWith('@')?fs.readFileSync(process.argv[2].slice(1),'utf8'):process.argv[2]),start=JSON.parse(process.argv[3]||'[0,-4]'),shots=process.argv[4];
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text().slice(0,300))});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:240000});await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
 const log=await pg.evaluate((legs,start)=>{const C=window.__clover,P=C.P,D=C.dbg,G4=C.GATES[2],key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),out=[];
  P.x=start[0];P.z=G4-start[1];P.y=D.groundAt(P.x,P.z,60,0)[0];C.step(30);
  for(const [x,v,o={}] of legs){const z=G4-v;let n=0,last=[P.x,P.z],still=0,jumped=false,ok=false,resp=0,side=0,sd=0,nt=0;const max=o.t||400,rad=o.r||.5;
   if(o.w==='bounce'){let g=0;while(g++<200&&!(P.vy>14))C.step(1)}
   key('KeyW',1);while(n++<max){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<rad&&P.ground){ok=true;break}if(side>0)side--;C.setYaw(Math.atan2(-dx,-dz)+(side>0?sd:0));
    if(o.j&&!jumped&&P.ground&&(!o.jd||d<o.jd)){key('Space',1);key('Space',0);jumped=true}
    const px=P.x,pz=P.z;C.step(1);if(Math.hypot(P.x-px,P.z-pz)>3)resp++;const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground){if(++still>5){still=0;if(o.j||o.w){key('Space',1);key('Space',0)}else{nt++;sd=[1.1,-1.1,1.8,-1.8,2.6][nt%5];side=18+nt*3}}}else still=0}
   key('KeyW',0);for(let k=0;k<4;k++)C.step(1);const i=C.info();out.push({to:[x,v],at:[+P.x.toFixed(1),+P.y.toFixed(1),+(G4-P.z).toFixed(1)],n,ok,resp,got:i.got,zone:i.zone+1,unst:D.UNST.n})}
  return{out,missed:D.COINS.filter(c=>!c.got&&c.z<G4).map(c=>[+c.x.toFixed(1),+c.y.toFixed(1),+(G4-c.z).toFixed(1)]),n4:D.COINS.filter(c=>c.z<G4).length,ended:C.info().ended}},legs,start);
 const bad=log.out.filter(l=>!l.ok||l.resp);console.log('legs',log.out.length,'bad',bad.length,'zone4 coins',log.n4,'missed',log.missed.length,'ended',log.ended,'last',JSON.stringify(log.out[log.out.length-1]));
 for(const l of bad.slice(0,7))console.log('  BAD',JSON.stringify([l.to,l.at,l.n,l.resp,l.got]));console.log('missed',JSON.stringify(log.missed).slice(0,900));console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await b.close()})();
