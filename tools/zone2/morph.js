// frames of the three transformations in portrait. usage: node morph.js <outdir> [which=abc]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,which='abc']=process.argv.slice(2),ZO=-50;
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble{display:none!important}'});
 await pg.tap('#play');const sleep=ms=>new Promise(r=>setTimeout(r,ms));await sleep(800);await pg.evaluate(()=>window.__clover.hold(true));
 const tp=(z,y)=>pg.evaluate((z,y)=>{const C=window.__clover,P=C.P;P.x=0;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(0);C.setPitch(.36);C.step(1)},z,y);
 const until=t=>pg.evaluate(t=>{const C=window.__clover;let g=0;while(C.info().mt!==null&&C.info().mt<t&&g++<400)C.step(1)},t);
 const run=async(tag,z0,z,y,times)=>{await pg.evaluate((z0,y)=>{const C=window.__clover;C.P.x=0;C.P.z=z0;C.P.y=y;C.step(40)},z0,y);await tp(z,y);for(const [i,t] of times.entries()){await until(t);await sleep(900);await pg.screenshot({path:`${outdir}/${tag}${i}.png`})}
   await pg.evaluate(()=>window.__clover.step(200));await sleep(900);await pg.screenshot({path:`${outdir}/${tag}9.png`});console.log(tag,JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{zone:i.zone,mt:i.mt}})))};
 if(which.includes('a'))await run('a',-57,-61.5,0,[.3,.9,1.3,1.8,2.3,2.9]);
 if(which.includes('b'))await run('b',ZO-108,ZO-111.6,0,[.3,.8,1.2,1.6,2.0]);
 if(which.includes('c'))await run('c',ZO-172,ZO-175.2,7.4,[.3,.8,1.2,1.6,2.0]);
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
