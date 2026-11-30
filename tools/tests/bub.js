const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});
 await pg.tap('#play');
 const st=async(label)=>console.log(label,JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{zone:i.zone,showing:i.bub&&i.bub.slice(0,46),queue:i.q.map(t=>t.slice(0,34)),dom:document.querySelector('#bubble').classList.contains('on')?document.querySelector('#bubble').textContent.slice(0,40):null}})));
 const ev=(f,...a)=>pg.evaluate(f,...a);
 await ev(()=>window.__clover.step(30));await st('start      ');
 // walk through three zone-1 callouts quickly, like a fast player
 await ev(()=>{const C=window.__clover;C.P.z=-23;C.step(2);C.P.z=-38;C.step(2);C.P.z=-47;C.P.x=5;C.step(2)});await st('zone1 tips ');
 await ev(()=>{const C=window.__clover;C.P.x=0;C.P.z=-61.5;C.step(2)});await st('enter zone2');
 await ev(()=>window.__clover.step(40));await st('+1.3s      ');
 await ev(()=>window.__clover.step(120));await st('+5.3s      ');
 await ev(()=>window.__clover.step(200));await st('+12s       ');
 // far-away callout inside the same zone gets skipped
 await ev(()=>{const C=window.__clover;C.P.z=-76;C.step(2);C.P.z=-95;C.step(2);C.P.z=-104;C.step(2);C.P.z=-66;C.step(2)});await st('z2 tips, walked back');
 await ev(()=>window.__clover.step(700));await st('+23s       ');
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join('\n')||'no errors');await b.close();
})();
