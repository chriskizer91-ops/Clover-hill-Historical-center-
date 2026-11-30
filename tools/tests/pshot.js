// usage: node pshot.js <outdir> '<json spots [[x,y,z,yaw,pitch?],...]>' [url] [dpr] [waitms]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,spotsJ,url='http://localhost:8765/index.html',dpr='1.75',waitms='3500',hud='1']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 pg.on('requestfailed',r=>errs.push('REQFAIL '+r.url()));
 await pg.goto(url);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});await pg.evaluate(()=>window.__clover.gov&&window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble{display:none!important}'+(hud==='0'?'#hud{display:none!important}':'')});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,1200));
 const spots=JSON.parse(spotsJ||'[]');
 for(const [i,[x,y,z,yaw,pitch]] of spots.entries()){
  await pg.evaluate((x,y,z,yaw,pitch)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(yaw);if(pitch!=null&&C.setPitch)C.setPitch(pitch);if(C.step)C.step(120)},x,y,z,yaw,pitch);
  await new Promise(r=>setTimeout(r,+waitms));await pg.screenshot({path:`${outdir}/s${i}.png`});
 }
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i).slice(0,15).join('\n')||'no errors');await b.close();
})();
