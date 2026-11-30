// one frame from the middle of the 2->3 transformation, seen as the player sees it
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.tap('#play');await new Promise(r=>setTimeout(r,700));
 await pg.evaluate(()=>{const C=window.__clover,P=C.P,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));C.hold(true);P.x=0;P.y=0;P.z=C.Z3+5;P.vx=P.vy=P.vz=0;C.setYaw(0);C.setPitch(.36);C.step(260);
  key('KeyW',1);let n=0;while(n++<120&&C.info().mt===null){C.setYaw(0);C.step(1)}key('KeyW',0);let g=0;while(C.info().mt!==null&&C.info().mt<1.72&&g++<300)C.step(1);C.dbg.render()});
 await new Promise(r=>setTimeout(r,1200));await pg.screenshot({path:'final3/transform_2to3.png'});
 console.log(JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{zone:i.zone+1,morphTime:i.mt,at:[window.__clover.P.x,window.__clover.P.z]}})));await b.close()})();
