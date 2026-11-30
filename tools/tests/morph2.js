const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await b.newPage();await pg.setViewport({width:900,height:600});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,4000));
 await pg.click('#play');await new Promise(r=>setTimeout(r,800));
 const tp=(z,y)=>pg.evaluate((z,y)=>{const P=window.__clover.P;P.x=0;P.y=y;P.z=z;P.vx=P.vz=P.vy=0},z,y);
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 await tp(-62,0);await sleep(16000);
 await tp(-111.6,0);for(let i=0;i<5;i++){await sleep(i?1600:500);await pg.screenshot({path:`b${i}.png`})}
 await sleep(8000);
 await tp(-175.2,7.4);for(let i=0;i<5;i++){await sleep(i?1800:500);await pg.screenshot({path:`c${i}.png`})}
 await sleep(6000);await pg.screenshot({path:'c5.png'});
 console.log(errs.filter(e=>!e.includes('404')).join('\n')||'no errors');await b.close();
})();
