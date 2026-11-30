const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov(false));
 await pg.tap('#play');const sleep=ms=>new Promise(r=>setTimeout(r,ms));await sleep(500);
 // walk the gates in order so every transformation runs, collect every coin by teleporting onto it
 for(const [z,y] of [[-61.5,0],[-111.6,0],[-175.2,7.4]]){await pg.evaluate((z,y)=>{const C=window.__clover,P=C.P;P.x=0;P.y=y;P.z=z;C.step(150)},z,y);await sleep(300)}
 const n=await pg.evaluate(()=>{const C=window.__clover,P=C.P,cs=C.info().coins;for(const c of cs){P.x=c[0];P.y=c[1]-.6;P.z=c[2];P.vy=0;C.step(1)}return document.querySelector('#coinN').textContent});
 console.log('coins after sweep:',n);
 await pg.evaluate(()=>{const C=window.__clover,P=C.P;P.x=4.5;P.y=22;P.z=-212;P.vy=0;C.step(90)});
 await sleep(3500);await pg.screenshot({path:'it/end.png'});
 console.log(await pg.evaluate(()=>({endShown:!document.querySelector('#end').classList.contains('hide'),stats:document.querySelector('#endStats').textContent,pip:document.querySelector('#pipLine').textContent,table:document.querySelector('#sumT').innerText.replace(/\n/g,' | ')})));
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'no errors');await b.close();
})();
