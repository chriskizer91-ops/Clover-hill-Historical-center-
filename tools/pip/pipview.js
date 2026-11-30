// usage: node pipwork/pipview.js <outdir> <prefix> '<json views>' [page]
// views: [{zone:1..3 (0-based zone index), x,z, ang (camera angle around Pip, 0 = in front), dist, h (camera height above feet), look (look-at height), pose:'idle'|'run'|'jump', w,h}]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,prefix,viewsJ,page='index.html']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri,#hud,#jump,#help{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));await pg.evaluate(()=>window.__clover.hold(true));
 const views=JSON.parse(viewsJ);let cur=-1;
 for(const [i,v] of views.entries()){
  const info=await pg.evaluate((v,cur)=>{const C=window.__clover,P=C.P,D=C.dbg;
   // walk through the gates in order so each transformation finishes
   const zs=[8,-70,C.Z3-20,C.ZO4-200];
   let z=C.st().zone;while(z<v.zone){z++;P.x=0;P.z=[0,C.GATES[0]-2,C.GATES[1]-2,C.GATES[2]-2][z];P.y=[0,0,0,7.4][z];const g=D.groundAt(P.x,P.z,P.y+3,6)[0];if(isFinite(g))P.y=g;P.vx=P.vy=P.vz=0;for(let k=0;k<160;k++)C.step(1)}
   P.x=v.x;P.z=v.z;let g=D.groundAt(v.x,v.z,(v.y0??40),60)[0];P.y=isFinite(g)?g:0;P.f=v.f||0;
   const pose=v.pose||'idle';
   for(let k=0;k<(v.n||30);k++){P.x=v.x;P.z=v.z;P.y=isFinite(g)?g:0;P.vx=pose==='run'?Math.sin(P.f)*6:0;P.vz=pose==='run'?Math.cos(P.f)*6:0;P.vy=pose==='jump'?3:0;P.ground=pose!=='jump';if(pose==='jump')P.y+=.6;P.f=v.f||0;C.setYaw((v.f||0)+(v.ang||0));C.step(1);P.f=v.f||0}
   if(v.anim!=null){P.anim=v.anim}
   C.step(0);
   const cam=D.camera,a=(v.f||0)+(v.ang||0),d=v.dist||3;cam.position.set(P.x+Math.sin(a)*d,P.y+(v.h??.9),P.z+Math.cos(a)*d);cam.lookAt(P.x,P.y+(v.look??.65),P.z);cam.updateMatrixWorld();
   D.render();return {zone:C.st().zone,style:C.st().style,y:P.y,tris:C.info().tris,fox:C.info().fox}},v,cur);
  await new Promise(r=>setTimeout(r,v.wait||1200));
  await pg.evaluate(v=>{const C=window.__clover,P=C.P,D=C.dbg;const cam=D.camera,a=(v.f||0)+(v.ang||0),d=v.dist||3;cam.position.set(P.x+Math.sin(a)*d,P.y+(v.h??.9),P.z+Math.cos(a)*d);cam.lookAt(P.x,P.y+(v.look??.65),P.z);cam.updateMatrixWorld();D.render()},v);
  await pg.screenshot({path:`${outdir}/${prefix}${v.name||i}.png`});console.log(v.name||i,JSON.stringify(info));
 }
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
