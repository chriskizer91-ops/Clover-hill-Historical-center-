const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:180000});
 console.log(await pg.evaluate(()=>{const C=window.__clover,D=C.dbg;const out=[];let t=performance.now();
   // re-run the builders to time them
   const T=(n,f)=>{const t0=performance.now();f();out.push(n+' '+Math.round(performance.now()-t0)+'ms')};
   T('vox',()=>window.__mk.vox());T('tri',()=>window.__mk.tri());T('real',()=>window.__mk.real());return out.join('\n')}));await b.close()})();
