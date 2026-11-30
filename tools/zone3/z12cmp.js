// zones 1 and 2 must look as they did: same views in the previous build and the new one
const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const [f,dir] of [['v5.html','work3/z12b'],['index.html','work3/z12a']]){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.addStyleTag({content:'#bubble,#zone,#tri,#pic{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const spots=[[0,0,6,0,.36,'z1_1_start'],[6,0,-30,.4,.3,'z1_2_mid'],[0,0,-55,0,.2,'z1_3_gate'],[0,0,-64.5,0,.3,'z2_1_porch'],[0,-5,-92,0,.25,'z2_2_meadow'],[0,-4.7,-128,0,.2,'z2_3_north'],[42,1,-133,-.5,.15,'z2_4_overlook'],[0,-2.5,-151,0,.3,'z2_5_pass'],[-30,-5,-120,.9,.2,'z2_6_west']];
 for(const [x,y,z,yaw,pitch,name] of spots){
  const st=await pg.evaluate((x,y,z,yaw,pitch)=>{const C=window.__clover,P=C.P;for(let k=0;k<110;k++){P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(yaw);C.setPitch(pitch);C.step(1)}const i=C.info();return{zone:i.zone+1,y:+P.y.toFixed(2)}},x,y,z,yaw,pitch);
  await pg.evaluate(()=>window.__clover.dbg.render());await new Promise(r=>setTimeout(r,1800));const t=await pg.evaluate(()=>{const i=window.__clover.info();return i.tris+'t/'+i.calls+'c'});
  await pg.screenshot({path:`${dir}/${name}.png`});console.log(f,name,JSON.stringify(st),t)}
 console.log(f,errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await pg.close()}
 await b.close();
})();
