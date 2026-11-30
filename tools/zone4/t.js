// zone 4 shots: node work4/t.js outdir '<json [[x,v,yaw,pitch,name],...]>' [query] [hud=0|1] [dpr]   (v = steps north of the zone 4 gate; y is found from the ground)
const puppeteer=require('puppeteer-core');
(async()=>{const [outdir,spotsJ,query='',hud='1',dpr='1.75']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 const t0=Date.now();await pg.goto('http://localhost:8765/index.html'+query);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:240000});console.log('load ms',Date.now()-t0,await pg.evaluate(()=>{const Z=window.__clover.dbg.Z4;return JSON.stringify({build:Z.buildMs,held:Z.held,blades:Z.blades,trees:Z.trees,kinds:Z.kinds,cells:Z.cells.length,mill:Z.millTris,sculpt:Z.sculpt})}));
 await pg.evaluate(()=>window.__clover.gov(false));await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'+(hud==='0'?'#hud{display:none!important}':'')});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));
 for(const [x,v,yaw,pitch,name,y] of JSON.parse(spotsJ)){
  const st=await pg.evaluate((x,v,yaw,pitch,yy)=>{const C=window.__clover,P=C.P,D=C.dbg,z=C.GATES[2]-v;C.hold(true);const g=yy!=null?yy:D.groundAt(x,z,D.hv(x,v)+9,0)[0];
   for(let k=0;k<70;k++){P.x=x;P.y=g;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.setPitch(pitch);C.step(1)}let i;for(let k=0;k<9;k++){P.x=x;P.z=z;C.step(1);D.render();i=C.info()}
   return{zone:i.zone+1,y:+P.y.toFixed(2),tris:i.tris,calls:i.calls,q:+D.Z4.q.toFixed(2),gs:D.Z4.gs,tl:+D.Z4.tl.toFixed(2),pred:Math.round(D.Z4.pred),sh:D.Z4.shT,rf:Math.round(D.Z4.rfT),corr:Math.round(D.Z4.corr),imp:D.Z4.imp.n}},x,v,yaw,pitch,y);
  await new Promise(r=>setTimeout(r,300));await pg.screenshot({path:`${outdir}/${name}.png`});console.log(name,JSON.stringify(st))}
 require('fs').writeFileSync('work4/tmp/errs.txt',errs.join('\n'));console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).map(e=>e.slice(0,300)).slice(0,8).join('\n')||'console clean');await b.close()})();
