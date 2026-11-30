// same views of zones 3 and 4 in the old build and the new one (new = 50 further along)
const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const [f,off,dir] of [['base.html',0,'work2/z34b'],['index.html',-50,'work2/z34a']]){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const spots=[[0,0,-118,0,.36,'z3_start'],[0,7.2,-146,0,.36,'z3_terrace'],[-2,7.2,-158,1.2,.3,'z3_pines'],[0,7.4,-178,0,.36,'z4_start'],[8,null,-190,.5,.36,'z4_path'],[-4,null,-204,1.9,.36,'z4_pond'],[2,null,-207,.1,.3,'z4_star']];
 for(const [x,y,z,yaw,pitch,name] of spots){
  const st=await pg.evaluate((x,y,z,yaw,pitch)=>{const C=window.__clover,P=C.P;P.x=x;P.z=z;if(y===null){let g=-1e9;for(const s of C.info().solids)if(s.t==='h'&&x>=s.x0&&x<=s.x1&&z>=s.z0&&z<=s.z1&&!s.wall)g=1;P.y=30;C.step(60)}else P.y=y;P.vx=P.vz=P.vy=0;C.setYaw(yaw);C.setPitch(pitch);C.step(120);C.setYaw(yaw);C.step(20);const i=C.info();return{zone:i.zone,y:+P.y.toFixed(2),fox:i.fox,hdr:i.hdr}},x,y,z+off,yaw,pitch);
  await new Promise(r=>setTimeout(r,2600));const t=await pg.evaluate(()=>{const i=window.__clover.info();return i.tris+'t/'+i.calls+'c'});
  await pg.screenshot({path:`${dir}/${name}.png`});console.log(f,name,JSON.stringify(st),t)}
 console.log(f,errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await pg.close()}
 await b.close();
})();
