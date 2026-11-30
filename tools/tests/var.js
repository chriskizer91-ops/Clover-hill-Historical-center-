// zone-4 look under each fallback path + info
const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const q of ['','?nomsaa','?ldr','?nohdr']){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html'+q);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov(false));await pg.addStyleTag({content:'#bubble{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,800));
 await pg.evaluate(()=>{const C=window.__clover,P=C.P;P.x=2;P.y=22;P.z=-204;C.setYaw(.1);C.setPitch(.2);C.step(120)});
 await new Promise(r=>setTimeout(r,4500));await pg.screenshot({path:`it/v${q.replace('?','_')||'_full'}.png`});
 console.log(q||'full',JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{hdr:i.hdr,tris:i.tris,calls:i.calls,w:i.w,h:i.h}})),errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'no errors');
 await pg.close()}
 await b.close();
})();
