const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>{window.__clover.gov(false);
   // wrap drawing to log big draws
   const gl=document.querySelector('#c').getContext('webgl2');window.__log=[];
   const de=gl.drawElements.bind(gl),da=gl.drawArrays.bind(gl),dei=gl.drawElementsInstanced.bind(gl),dai=gl.drawArraysInstanced.bind(gl);
   gl.drawElements=(m,c,t,o)=>{if(window.__on&&c>3000)window.__log.push(['E',c/3]);de(m,c,t,o)};gl.drawArrays=(m,f,c)=>{if(window.__on&&c>3000)window.__log.push(['A',c/3]);da(m,f,c)};
   gl.drawElementsInstanced=(m,c,t,o,n)=>{if(window.__on&&c*n>3000)window.__log.push(['EI',c/3,n]);dei(m,c,t,o,n)};gl.drawArraysInstanced=(m,f,c,n)=>{if(window.__on&&c*n>3000)window.__log.push(['AI',c/3,n]);dai(m,f,c,n)}});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));
 await pg.evaluate(()=>{const C=window.__clover,P=C.P;P.x=0;P.y=0;P.z=-64;C.setYaw(0);C.step(150);P.y=.3;P.z=-78;C.setYaw(.5);C.step(60)});
 await new Promise(r=>setTimeout(r,1500));
 await pg.evaluate(()=>{window.__log=[];window.__on=true});await new Promise(r=>setTimeout(r,120));
 const log=await pg.evaluate(()=>{window.__on=false;return window.__log.slice(0,40)});
 console.log(JSON.stringify(log),JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return[i.tris,i.calls,i.zone]})));
 await b.close();
})();
