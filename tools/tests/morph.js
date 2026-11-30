const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await b.newPage();await pg.setViewport({width:900,height:600});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,4000));
 await pg.click('#play');await new Promise(r=>setTimeout(r,800));
 const [z0,y0,tag]=process.argv.slice(2);
 await pg.evaluate((z,y)=>{const P=window.__clover.P;P.x=0;P.y=+y;P.z=+z;P.vx=P.vz=P.vy=0},z0,y0);
 for(let i=0;i<7;i++){await new Promise(r=>setTimeout(r,i==0?400:1300));await pg.screenshot({path:`${tag}${i}.png`})}
 console.log(errs.filter(e=>!e.includes('404')).join('\n')||'no errors');await b.close();
})();
