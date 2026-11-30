const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const pg=await b.newPage();await pg.setViewport({width:900,height:600});
 await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,4000));
 await pg.click('#play');await new Promise(r=>setTimeout(r,800));
 const tp=(z,y)=>pg.evaluate((z,y)=>{const P=window.__clover.P;P.x=0;P.y=y;P.z=z;P.vx=P.vz=P.vy=0},z,y);
 const yaw=v=>pg.evaluate(v=>window.__clover.setYaw(v),v);
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 await tp(-62,0);await sleep(16000);await yaw(0.3);await sleep(1500);await pg.screenshot({path:'f1.png'});
 await b.close();process.exit(0);
 await tp(-175.2,7.4);await sleep(12000);await yaw(Math.PI);await sleep(2500);await pg.screenshot({path:'f3.png'});
 await b.close();
})();
