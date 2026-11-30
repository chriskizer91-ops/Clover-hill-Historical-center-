// Full playthrough with no teleporting: Pip is driven with the real controls (W + camera direction + Space) along waypoints.
// Zones 1 and 2 use the zone 2 agent's routes (read from work2/play.js); zone 3 uses work3/route3_legs.json; zone 4 is the old route at its new place.
// usage: node work3/play.js [page] [stopAfter]   (saves shots into work3/play/)
const puppeteer=require('puppeteer-core'),fs=require('fs');
const src=fs.readFileSync(__dirname+'/../work2/play.js','utf8');
const pick=n=>{const i=src.indexOf('const '+n+'='),j=src.indexOf('];',i);return src.slice(i,j+2)};
const ZO=-50,F=-5,ZO4=ZO-46.5;let Z1,Z2;eval(pick('Z1').replace('const ','')+pick('Z2').replace('const ',''));
const Z3=JSON.parse(fs.readFileSync(__dirname+'/../work3/route3_legs.json')).concat([[0,ZO4-176.5,{t:400}]]);
const G4=ZO4-174.5,Z4=require(__dirname+'/route4.js').all.map(([x,v,o])=>[x,G4-v,Object.assign({av:1,t:400},o||{})]);
const TIPS=[];
(async()=>{
 const page=process.argv[2]||'index.html',stop=process.argv[3]||'';
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:300000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
 await pg.evaluate(()=>{window.__tips=[];
  window.__walk=(pts)=>{let lastB=null;const C=window.__clover,P=C.P,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),log=[];
   for(const [x,z,o={}] of pts){let n=0,last=[P.x,P.z],still=0,jumped=false,ok=false,splash=0,side=0,sd=0,nt=0;const max=o.t||330,rad=o.r||.42;
    if(o.w==='bounce'){let g=0;while(g++<200&&!(P.vy>14))C.step(1)}
    key('KeyW',1);
    while(n++<max){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<rad&&P.ground){ok=true;break}if(side>0)side--;C.setYaw(Math.atan2(-dx,-dz)+(side>0?sd:0));
     if(o.j&&!jumped&&P.ground&&(!o.jd||d<o.jd)){key('Space',1);key('Space',0);jumped=true}
     const px=P.x,pz=P.z;C.step(1);if(Math.hypot(P.x-px,P.z-pz)>3)splash++;{const b=C.tip();if(b&&b!==lastB)window.__tips.push(b);lastB=b}
     const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground){if(++still>5){still=0;if(!o.av||o.j||o.w){key('Space',1);key('Space',0)}else{nt++;sd=[1.1,-1.1,1.8,-1.8,2.6][nt%5];side=18+nt*3}}}else still=0}
    key('KeyW',0);for(let k=0;k<4;k++)C.step(1);
    log.push({to:[x,z],at:[+P.x.toFixed(2),+P.y.toFixed(2),+P.z.toFixed(2)],n,ok,splash,bounce:(max<270&&!ok&&P.vy!==0)||!!o.w||(o.av&&o.j&&max<=160),got:C.info().got,zone:C.info().zone,bub:C.info().bub,q:C.info().q.length})}
   return log}});
 fs.mkdirSync(__dirname+'/play',{recursive:true});
 const shot=async n=>{await pg.evaluate(()=>window.__clover.dbg.render());await new Promise(r=>setTimeout(r,1500));await pg.screenshot({path:__dirname+`/play/${n}.png`})};
 const run=async(name,pts)=>{const log=await pg.evaluate(p=>window.__walk(p),pts);const bad=log.filter(l=>(!l.ok&&!l.bounce)||l.splash);const last=log[log.length-1];
  console.log(`${name}: ${log.length} legs, coins ${last.got}, zone ${last.zone+1}, at ${last.at}`+(bad.length?`\n  PROBLEMS: `+bad.map(l=>JSON.stringify({to:l.to,at:l.at,n:l.n,splash:l.splash})).join('\n            '):''));for(const l of log)if(l.bub&&!TIPS.includes(l.bub))TIPS.push(l.bub);return log};
 await run('zone 1',Z1);await shot('z1_end');
 if(stop!=='1'){await run('zone 2',Z2);await shot('z2_end');
 if(stop!=='2'){await run('zone 3',Z3);await shot('z3_end');
 if(stop!=='3'){await run('zone 4',Z4);await pg.evaluate(()=>window.__clover.step(40));await pg.evaluate(()=>window.__clover.hold(false));await new Promise(r=>setTimeout(r,4500));await pg.screenshot({path:__dirname+'/play/end.png'});
 console.log(JSON.stringify(await pg.evaluate(()=>({endShown:!document.querySelector('#end').classList.contains('hide'),hud:document.querySelector('#coinN').textContent,stats:document.querySelector('#endStats').textContent,pip:document.querySelector('#pipLine').textContent,table:document.querySelector('#sumT').innerText.replace(/\n/g,' | ')}))))}}}
 const inf=await pg.evaluate(()=>{const C=window.__clover,i=C.info();return{got:i.got,n:i.nCoins,missed:C.dbg.COINS.filter(c=>!c.got).map(c=>[c.x,+c.y.toFixed(2),c.z]),tips:window.__tips}});
 console.log('coins',inf.got,'/',inf.n,'missed',JSON.stringify(inf.missed));console.log('unstick used',await pg.evaluate(()=>window.__clover.dbg.UNST.n),'times');console.log('every bubble shown, in order:\n - '+inf.tips.join('\n - '));
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await b.close();
})();
