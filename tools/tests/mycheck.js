const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
const errs=[];pg.on('pageerror',e=>errs.push('PAGEERR '+e.message));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,9000));
const load=await pg.$eval('#load',e=>e.textContent);await pg.tap('#play');await new Promise(r=>setTimeout(r,3000));
await pg.evaluate(()=>{const P=window.__clover.P;P.x=0;P.z=-63;P.vx=P.vz=0});await new Promise(r=>setTimeout(r,20000));await pg.screenshot({path:'mycheck2a.png'});await pg.evaluate(()=>{const P=window.__clover.P;P.x=0;P.z=-165;P.y=0.3;P.vx=P.vz=0});await new Promise(r=>setTimeout(r,25000));
await pg.screenshot({path:'mycheck2.png'});console.log(load);console.log(errs.join('\n')||'no errors');await b.close()})();
