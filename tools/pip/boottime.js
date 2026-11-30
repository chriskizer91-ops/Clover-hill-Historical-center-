const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const p of (process.argv[2]||'index.html,v6.html').split(',')){const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 await pg.evaluateOnNewDocument(()=>{window.__t0=performance.now()});
 await pg.goto('http://localhost:8765/'+p);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:180000});
 console.log(p,'ready after',await pg.evaluate(()=>Math.round(performance.now()-window.__t0)),'ms',await pg.evaluate(()=>document.querySelector('#load').textContent));await pg.close()}
 await b.close()})();
