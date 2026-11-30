// usage: node bugwork/bugview.js <outdir> <prefix> '<json views>'
// views: [{zone:0..3, en:index into EN, f:facing, ang:camera angle round the bug (0 = in front), dist, h, look, pip:[side offset metres], name, w}]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,prefix,viewsJ,page='index.html']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:180000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri,#hud,#jump,#help,#stick{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,600));await pg.evaluate(()=>window.__clover.hold(true));
 const views=JSON.parse(viewsJ);
 for(const [i,v] of views.entries()){
  const info=await pg.evaluate(v=>{const C=window.__clover,P=C.P,D=C.dbg;
   let z=C.st().zone;while(z<v.zone){z++;P.x=0;P.z=[0,C.GATES[0]-2,C.GATES[1]-2,C.GATES[2]-2][z];P.y=[0,0,0,7.4][z];const g=D.groundAt(P.x,P.z,P.y+3,6)[0];if(isFinite(g))P.y=g;P.vx=P.vy=P.vz=0;for(let k=0;k<160;k++)C.step(1)}
   const e=D.EN[v.en];if(v.at){e.x=v.at[0];e.z=v.at[1]}e.a={x:e.x,z:e.z};e.b={x:e.x,z:e.z};e.f=e.yaw=v.f||0;
   const f=e.f,rx=Math.cos(f),rz=-Math.sin(f);   // the bug's right-hand side
   const off=v.pip||[1.0,0];P.x=e.x+rx*off[0]+Math.sin(f)*off[1];P.z=e.z+rz*off[0]+Math.cos(f)*off[1];let g=D.groundAt(P.x,P.z,e.y+3,6)[0];P.y=isFinite(g)?g:e.y;P.f=f;P.inv=0;
   for(let k=0;k<(v.n||25);k++){P.vx=P.vz=P.vy=0;P.ground=true;P.y=isFinite(g)?g:e.y;P.f=f;C.setYaw(f+(v.ang||0));C.step(1);P.f=f;e.f=e.yaw=f}
   if(v.t!=null){e.t=v.t;C.step(1)}else C.step(0);
   if(v.solo&&!window.__solo){window.__solo=1;const keep=new Set([e.m&&e.m.root,...D.FOX.map(f=>f&&f.root)].filter(Boolean));const sc=D.scene;
     sc.children.forEach(o=>{if(o.isLight||keep.has(o))return;if(D.Z.includes(o)){o.children.forEach(c=>{if(!keep.has(c))c.visible=false});return}o.visible=false});sc.background=new D.THREE.Color(0x8a9a8a)}
   const cam=D.camera,a=f+(v.ang||0),d=v.dist||2.6,cx=(e.x+P.x)/2*(v.mid??1)+e.x*(1-(v.mid??1)),cz=(e.z+P.z)/2*(v.mid??1)+e.z*(1-(v.mid??1));
   cam.position.set(cx+Math.sin(a)*d,e.y+(v.h??.8),cz+Math.cos(a)*d);cam.lookAt(cx,e.y+(v.look??.45),cz);cam.updateMatrixWorld();window.__cam=[cx,cz,a,d,e.y,v.h??.8,v.look??.45];
   D.render();return {zone:C.st().zone,style:C.st().style,kind:e.m?e.m.kind:0,tris:C.info().tris,bug:e.m?e.m.tris:2,ey:e.y}},v);
  await new Promise(r=>setTimeout(r,v.wait||1500));
  await pg.evaluate(()=>{const C=window.__clover,D=C.dbg,[cx,cz,a,d,y,h,l]=window.__cam,cam=D.camera;cam.position.set(cx+Math.sin(a)*d,y+h,cz+Math.cos(a)*d);cam.lookAt(cx,y+l,cz);cam.updateMatrixWorld();D.render()});
  await pg.screenshot({path:`${outdir}/${prefix}${v.name||i}.png`});console.log(v.name||i,JSON.stringify(info));
 }
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
