// usage: node work3/shot.js <outdir> '<json [[x,y|null,z,yaw,pitch?,name?,fl?],...]>' [page] [hud=1] [dpr=1.75] [waitms=2500] [w=412] [h=915]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,spotsJ,page='index.html',hud='1',dpr='1.75',waitms='2500',w='412',h='915']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:+w,height:+h,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});await pg.evaluate(()=>window.__clover.gov&&window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'+(hud==='0'?'#hud{display:none!important}':'')});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,900));
 const spots=JSON.parse(spotsJ||'[]');
 for(const [i,[x,y,z,yaw,pitch,name,fl]] of spots.entries()){
  const info=await pg.evaluate((x,y,z,yaw,pitch,fl)=>{const C=window.__clover,P=C.P;P.x=x;P.z=z;if(y===null){const g=C.dbg?C.dbg.groundAt(x,z,50,0)[0]:0;y=isFinite(g)?g:0}P.y=y;P.vx=P.vz=P.vy=0;C.setYaw(yaw);if(pitch!=null&&C.setPitch)C.setPitch(pitch);else C.setPitch(.36);
   C.hold(true);for(let k=0;k<(fl||100);k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.step(1)}C.hold(false);const n=C.info();return n.zone+' y='+P.y.toFixed(2)},x,y,z,yaw,pitch,fl||0);
  await new Promise(r=>setTimeout(r,+waitms));const st=await pg.evaluate(()=>{const n=window.__clover.info();return n.tris+'t/'+n.calls+'c'});
  await pg.screenshot({path:`${outdir}/${name||('s'+i)}.png`});console.log(name||i,info,st);
 }
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
