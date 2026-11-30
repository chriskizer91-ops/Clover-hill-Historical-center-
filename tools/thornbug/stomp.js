// usage: node bugwork/stomp.js <outdir> <prefix> <zone> <en> <x> <z> [frames e.g. 0,3,6,10,16,24,34]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,prefix,zone,en,x,z,frs='0,2,4,7,11,16,24,36']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:180000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri,#hud,#jump,#help,#stick{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));await pg.evaluate(()=>window.__clover.hold(true));
 const r=await pg.evaluate((zone,en,x,z)=>{const C=window.__clover,P=C.P,D=C.dbg;
   let zz=C.st().zone;while(zz<zone){zz++;P.x=0;P.z=[0,C.GATES[0]-2,C.GATES[1]-2,C.GATES[2]-2][zz];P.y=[0,0,0,7.4][zz];const g=D.groundAt(P.x,P.z,P.y+3,6)[0];if(isFinite(g))P.y=g;P.vx=P.vy=P.vz=0;for(let k=0;k<160;k++)C.step(1)}
   const e=D.EN[en];e.x=x;e.z=z;e.a={x,z};e.b={x,z};e.f=e.yaw=0.5;P.x=x+3;P.z=z+3;for(let k=0;k<10;k++)C.step(1);
   P.x=e.x;P.z=e.z;P.y=e.y+.8;P.vy=-3;P.ground=false;P.inv=0;C.setYaw(.6);C.step(1);
   window.__cam=[e.x,e.y,e.z];return {alive:e.alive,y:e.y,kind:e.m?e.m.kind:0}},+zone,+en,+x,+z);
 console.log(JSON.stringify(r));
 let at=0;for(const f of frs.split(',').map(Number)){
  const info=await pg.evaluate(n=>{const C=window.__clover,D=C.dbg;for(let k=0;k<n;k++)C.step(1);const [x,y,z]=window.__cam,cam=D.camera;cam.position.set(x+Math.sin(.6)*2.4,y+1.1,z+Math.cos(.6)*2.4);cam.lookAt(x,y+.35,z);cam.updateMatrixWorld();D.render();
    return {fx:D.BUG.fx.length,dying:D.BUG.dying.length,tris:C.info().tris}},f-at);at=f;
  await new Promise(r=>setTimeout(r,700));
  await pg.evaluate(()=>{const D=window.__clover.dbg,[x,y,z]=window.__cam,cam=D.camera;cam.position.set(x+Math.sin(.6)*2.4,y+1.1,z+Math.cos(.6)*2.4);cam.lookAt(x,y+.35,z);cam.updateMatrixWorld();D.render()});
  await pg.screenshot({path:`${outdir}/${prefix}${f}.png`});console.log(f,JSON.stringify(info))}
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
