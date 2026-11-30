const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const pg=await b.newPage();await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,5000));
console.log(await pg.evaluate(()=>window.__clover.FOX.slice(1).map(f=>f.tris)));await b.close()})();
