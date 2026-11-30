const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const errs=[];
// start card, portrait phone
let pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});await new Promise(r=>setTimeout(r,1500));await pg.screenshot({path:'work2/a/start.png'});
console.log(await pg.evaluate(()=>document.querySelector('.card p').textContent+' | '+document.querySelector('#coinN').textContent));await pg.close();
// landscape desktop, zone 2
pg=await b.newPage();await pg.setViewport({width:1280,height:720,deviceScaleFactor:1});pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});await pg.evaluate(()=>window.__clover.gov(false));await pg.addStyleTag({content:'#bubble{display:none!important}'});
await pg.click('#play');await new Promise(r=>setTimeout(r,800));
for(const [x,y,z,yaw,n] of [[0,0,-64.5,0,'land_vista'],[30,-4.9,-96.4,.2,'land_lake']]){await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;C.setYaw(yaw);C.step(100);C.setYaw(yaw);C.step(20)},x,y,z,yaw);await new Promise(r=>setTimeout(r,2500));await pg.screenshot({path:`work2/a/${n}.png`});console.log(n,await pg.evaluate(()=>{const i=window.__clover.info();return i.tris+'t/'+i.calls+'c '+i.w+'x'+i.h}))}
console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await b.close()})();
