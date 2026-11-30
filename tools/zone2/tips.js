// bubble order at the zone 2 porch, and leftover tips being dropped when the zone changes
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
const seq=await pg.evaluate(()=>{const C=window.__clover,P=C.P,out=[];let last=null;const watch=n=>{for(let k=0;k<n;k++){C.step(1);const b=C.info().bub;if(b!==last){if(b)out.push(b.slice(0,60));last=b}}};
  P.z=-58;P.x=0;P.y=0;C.step(20);const Q=C.dbg.CALL;  // clear zone-1 chatter
  for(let k=0;k<900;k++)C.step(1);
  out.push('--- walk through gate 1 and stand on the porch');P.z=-61.5;watch(1700);
  out.push('--- step into the grotto, then leave zone 2 before its tip can show');
  P.x=-39.5;P.z=-101;P.y=-5;watch(3);out.push('queue now: '+C.info().q.length+' waiting, showing: '+(C.info().bub||'').slice(0,40));
  P.x=0;P.z=-150;P.y=-3;watch(3);out.push('after touching the pass: '+C.info().q.length+' waiting');
  P.x=0;P.z=-161.6;P.y=0;watch(2);out.push('just inside zone 3: queue '+JSON.stringify(C.info().q.map(t=>t.slice(0,34)))+' showing: '+(C.info().bub||'nothing').slice(0,40));watch(900);
  out.push('pass tip (never shown) re-armed for a later visit: '+!Q.find(c=>c.z===-150).done);return out});
console.log(seq.join('\n'));console.log(errs.join('|')||'no errors');await b.close()})();
