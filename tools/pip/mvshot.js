const puppeteer=require('puppeteer-core');
(async()=>{const [out,url='mv.html',w='1600',h='620']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:+w,height:+h});const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await pg.goto('http://localhost:8765/'+url);await pg.waitForFunction(()=>document.title==='done',{timeout:300000});await new Promise(r=>setTimeout(r,300));await pg.screenshot({path:out});console.log(errs.join('\n')||'ok');await b.close()})();
