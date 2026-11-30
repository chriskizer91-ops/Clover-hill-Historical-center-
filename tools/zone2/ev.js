// evaluate an expression in the page after boot: node ev.js '<js returning value>' [page]
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
pg.on('pageerror',e=>console.log('PAGEERROR '+e.message));
await pg.goto('http://localhost:8765/'+(process.argv[3]||'index.html'));await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
console.log(JSON.stringify(await pg.evaluate(new Function('return (async()=>{const C=window.__clover,D=C.dbg,z2=C.z2();'+process.argv[2]+'})()'))));await b.close()})();
