const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov(false));
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));
 for(const [x,y,z,yaw] of [[0,0,-64,0],[0,.3,-78,.5],[0,0,-100,0]]){
 await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;C.setYaw(yaw);C.step(150)},x,y,z,yaw);
 await new Promise(r=>setTimeout(r,1500));
 console.log(JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return[i.tris,i.calls,i.zone,i.cull,i.far]})))}
 await b.close();
})();
