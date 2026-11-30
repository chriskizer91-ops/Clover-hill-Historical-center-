// the same views of zone 4 in the previous build and the new one (new = 46.5 further along)
const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const [f,off,dir] of [['v5.html',0,'work3/z4b'],['index.html',-46.5,'work3/z4a']]){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const spots=[[0,7.5,-228.5,0,.36,'z4_1_start'],[8,null,-240,.5,.36,'z4_2_path'],[-4,null,-254,1.9,.36,'z4_3_pond'],[2,null,-257,.1,.3,'z4_4_star'],[-9,null,-243,2.3,.2,'z4_5_reflect'],[14,null,-250,-1.2,.3,'z4_6_shadow'],[0,null,-236,3.14159,.3,'z4_7_lookback']];
 for(const [x,y,z,yaw,pitch,name] of spots){
  const st=await pg.evaluate((x,y,z,yaw,pitch)=>{const C=window.__clover,P=C.P;P.x=x;P.z=z;if(y===null){P.y=30;C.step(60)}else P.y=y;P.vx=P.vz=P.vy=0;C.setYaw(yaw);C.setPitch(pitch);C.step(120);C.setYaw(yaw);C.step(20);const i=C.info();return{zone:i.zone+1,y:+P.y.toFixed(2),hdr:i.hdr}},x,y,z+off,yaw,pitch);
  await new Promise(r=>setTimeout(r,2600));const t=await pg.evaluate(()=>{const i=window.__clover.info();return i.tris+'t/'+i.calls+'c'});
  await pg.screenshot({path:`${dir}/${name}.png`});console.log(f,name,JSON.stringify(st),t)}
 console.log(f,errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await pg.close()}
 await b.close();
})();
