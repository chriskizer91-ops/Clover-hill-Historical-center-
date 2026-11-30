// dump one of the generated pictures (IMG[name]) to a PNG: node dump.js name out.png
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
pg.on('pageerror',e=>console.log('PAGEERROR '+e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
for(let i=2;i<process.argv.length;i+=2){const u=await pg.evaluate(n=>window.__clover.dbg.IMG[n].toDataURL('image/png'),process.argv[i]);fs.writeFileSync(process.argv[i+1],Buffer.from(u.split(',')[1],'base64'))}
await b.close()})();
