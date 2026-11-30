const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage();await pg.setViewport({width:390,height:800,isMobile:true,hasTouch:true,deviceScaleFactor:2});
await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,5000));await pg.screenshot({path:'m0.png'});
await pg.tap('#play');await new Promise(r=>setTimeout(r,2500));await pg.screenshot({path:'m1.png'});await b.close()})();
