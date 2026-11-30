// portrait capture of the three transformations. usage: node pmorph.js <outdir> [dpr]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,dpr='1.75']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});await pg.evaluate(()=>window.__clover.gov&&window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble{display:none!important}'});
 await pg.tap('#play');const sleep=ms=>new Promise(r=>setTimeout(r,ms));await sleep(800);await pg.evaluate(()=>window.__clover.hold(true));
 const tp=(z,y)=>pg.evaluate((z,y)=>{const C=window.__clover,P=C.P;P.x=0;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(0);C.step(1)},z,y);
 const until=async(t)=>{await pg.evaluate(t=>{const C=window.__clover;let g=0;while(C.info().mt!==null&&C.info().mt<t&&g++<400)C.step(1)},t)};
 const run=async(tag,z,y,times)=>{await tp(z,y);for(const [i,t] of times.entries()){await until(t);await sleep(700);await pg.screenshot({path:`${outdir}/${tag}${i}.png`})}
   await pg.evaluate(()=>window.__clover.step(200));await sleep(900);await pg.screenshot({path:`${outdir}/${tag}9.png`})};
 await pg.evaluate(()=>{const C=window.__clover;C.P.z=-58;C.step(30)});
 await run('a',-61.5,0,[.2,.8,1.25,1.7,2.2,2.8]);
 await run('b',-111.6,0,[.3,.8,1.2,1.6,2.0]);
 await run('c',-175.2,7.4,[.3,.8,1.2,1.6,2.0]);
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
