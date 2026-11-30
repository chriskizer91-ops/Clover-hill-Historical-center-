const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const f of ['base.html','index.html']){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov&&window.__clover.gov(false));
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));
 const spots={z1:[[0,0,-10,0],[0,0,-40,0]],z2:[[0,0,-64,0],[0,.3,-78,.5],[0,0,-100,0]],z3:[[0,0,-116,0],[0,7.2,-146,0],[0,7.2,-160,3.1]],z4:[[0,7.4,-178,0],[8,22,-190,.5],[-4,22,-204,1.9],[2,22,-204,.1]]};
 for(const k in spots){const r=[];for(const [x,y,z,yaw] of spots[k]){await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(yaw);C.step(120)},x,y,z,yaw);await new Promise(r=>setTimeout(r,2500));
   r.push(await pg.evaluate(()=>{const i=window.__clover.info();return i.tris+' tris/'+i.calls+' calls'}))}
   console.log(f,k,r.join('  |  '),k==='z2'?JSON.stringify(await pg.evaluate(()=>{const c=document.querySelector('#c');return[c.width,c.height]})):'')}
 console.log(f,'zone totals',JSON.stringify(await pg.evaluate(()=>window.__clover.info().zoneTris)),'console:',errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'clean');
 await pg.close()}
 await b.close();
})();
