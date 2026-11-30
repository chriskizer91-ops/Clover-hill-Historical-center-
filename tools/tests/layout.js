const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const out={};
for(const f of ['base.html','index.html']){const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000}).catch(e=>errs.push('timeout'));
 const i=await pg.evaluate(()=>{const i=window.__clover.info();return JSON.stringify({solids:i.solids.map(s=>({...s,fn:undefined})),coins:i.coins,en:i.en,call:i.call})}).catch(e=>'ERR '+e.message);
 out[f]=i;if(errs.length)console.log(f,errs.join('\n'));
 console.log(f,await pg.evaluate(()=>JSON.stringify({t:window.__clover.info().zoneTris,fox:window.__clover.info().fox})).catch(e=>e.message));await pg.close()}
const A=JSON.parse(out['base.html']),B=JSON.parse(out['index.html']);
for(const k of ['solids','coins','en','call']){const same=JSON.stringify(A[k])===JSON.stringify(B[k]);console.log(k,A[k].length,B[k].length,same?'IDENTICAL':'DIFFERENT');
 if(!same){for(let i=0;i<Math.max(A[k].length,B[k].length);i++)if(JSON.stringify(A[k][i])!==JSON.stringify(B[k][i])){console.log(' first diff at',i,JSON.stringify(A[k][i]),JSON.stringify(B[k][i]));break}}}
await b.close()})();
