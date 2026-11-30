const puppeteer=require('puppeteer-core');
(async()=>{const page=process.argv[2]||'v5.html',tag=process.argv[3]||'v5';
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri,#pic{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 for(const [i,[x,y,z,yaw,pitch]] of [[18,0,-58,0,.12],[0,0,8,0,.12],[0,6,-45,0,.12],[-15,0,-40,-.4,.12]].entries()){
  await pg.evaluate((x,y,z,yaw,pitch)=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);for(let k=0;k<40;k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.setPitch(pitch);C.step(1)}},x,y,z,yaw,pitch);
  for(const hide of[0,1]){await pg.evaluate((hide)=>{const D=window.__clover.dbg;D.Z[2].visible=D.Z[3].visible=!hide;D.render()},hide);
   await new Promise(r=>setTimeout(r,300));await pg.screenshot({path:`work3/tmp/z1_${tag}_${i}_${hide?'hidden':'shown'}.png`})}}
 await b.close()})();
