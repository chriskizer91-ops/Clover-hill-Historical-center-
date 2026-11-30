// walk a little with the real controls, then freeze and photograph. node work3/act.js <outdir> <scenes.json> [page] [dpr] [hud]
// scene: {name, at:[x,y|null,z], yaw, pitch, walk:[[x,z,{j,t}],...], cam:[yaw,pitch], settle:n, eval:'js run in page before the photo', keep:1 (do not freeze)}
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const [outdir,file,page='index.html',dpr='1.75',hud='1']=process.argv.slice(2),scenes=JSON.parse(fs.readFileSync(file));
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:(hud==='2'?'':'#bubble,#zone,#tri{display:none!important}')+(hud==='0'?'#hud{display:none!important}':'')});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,700));
 for(const sc of scenes){
  const info=await pg.evaluate((sc)=>{const C=window.__clover,P=C.P,D=C.dbg,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));C.hold(true);
   let [x,y,z]=sc.at;if(y===null){const g=D.groundAt(x,z,50,0)[0];y=isFinite(g)?g:0}
   for(let k=0;k<(sc.settle||70);k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(sc.yaw||0);C.setPitch(sc.pitch==null?.36:sc.pitch);C.step(1)}
   for(const [wx,wz,o={}] of (sc.walk||[])){let n=0,jumped=false;key('KeyW',1);while(n++<(o.t||240)){const dx=wx-P.x,dz=wz-P.z,d=Math.hypot(dx,dz);if(d<(o.r||.45)&&(P.ground||o.air))break;C.setYaw(Math.atan2(-dx,-dz));if(o.j&&!jumped&&P.ground){key('Space',1);key('Space',0);jumped=true}C.step(1)}if(!o.go)key('KeyW',0)}
   if(sc.cam){C.setYaw(sc.cam[0]);C.setPitch(sc.cam[1]);for(let k=0;k<(sc.camSteps||14);k++){C.setYaw(sc.cam[0]);C.step(1)}}
   key('KeyW',0);if(sc.eval)eval(sc.eval);if(sc.keep)C.hold(false);D.render();const n=C.info();return'zone '+(n.zone+1)+' at '+[P.x,P.y,P.z].map(v=>v.toFixed(1))+' '+n.tris+'t/'+n.calls+'c'},sc);
  await new Promise(r=>setTimeout(r,sc.wait||1200));await pg.screenshot({path:`${outdir}/${sc.name}.png`});console.log(sc.name,info)}
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,12).join('\n')||'no errors');await b.close()})();
