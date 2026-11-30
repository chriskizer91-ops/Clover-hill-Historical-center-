// load the page, report console errors and a few facts
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message+'\n'+(e.stack||'').split('\n').slice(0,4).join('\n')));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
await pg.goto('http://localhost:8765/'+(process.argv[2]||'index.html'));
try{await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:40000})}catch(e){errs.push('TIMEOUT waiting for play')}
console.log(errs.filter((e,i,a)=>a.indexOf(e)===i).slice(0,12).join('\n')||'no errors');
console.log(await pg.evaluate(()=>{const C=window.__clover;if(!C)return'no hooks';const i=C.info();return JSON.stringify({zoneTris:i.zoneTris,coins:i.nCoins,en:i.en.length,solids:i.solids.length})}));
await b.close()})();
