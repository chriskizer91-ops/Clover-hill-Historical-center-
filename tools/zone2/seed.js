const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
await pg.goto('http://localhost:8765/'+(process.argv[2]||'seedprobe.html'));await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
console.log(JSON.stringify(await pg.evaluate(()=>[window.__seeds,window.__seeds3,window.__seeds4])));await b.close()})();
