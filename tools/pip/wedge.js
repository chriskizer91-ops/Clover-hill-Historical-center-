// the spot from his screenshot: fall off the tallest pillar toward the cliff, camera behind Pip toward the cliff
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for(const [page,tag] of[['v6.html','before'],['index.html','after']]){const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
  await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
  await pg.addStyleTag({content:'#zone,#tri{display:none!important}'});await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
  const r=await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);for(const [z,y] of[[C.GATES[0]-2,0],[C.GATES[1]-2,0]]){P.x=0;P.z=z;P.y=y;P.vx=P.vy=P.vz=0;C.step(140)}
   const key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));
   // stand on pillar 5 (the tallest), run off its back toward the cliff
   const px=-4,pz=C.ZO4-139.2;P.x=px;P.z=pz-1.1;P.y=6;P.vx=P.vy=P.vz=0;C.setYaw(0);C.step(30);
   key('KeyW',1);for(let k=0;k<45;k++){C.setYaw(0);C.step(1)}key('KeyW',0);
   // now try to walk out each way for 2 seconds
   const s=[P.x,P.z];key('KeyA',1);for(let k=0;k<60;k++){C.setYaw(0);C.step(1)}key('KeyA',0);const moved=Math.hypot(P.x-s[0],P.z-s[1]);
   key('KeyD',1);for(let k=0;k<30;k++){C.setYaw(0);C.step(1)}key('KeyD',0);C.setYaw(Math.PI);C.step(40);
   return {at:[P.x,P.y,P.z].map(v=>+v.toFixed(2)),movedSideways:+moved.toFixed(2),cam:D.camera.position.toArray().map(v=>+v.toFixed(2))}});
  await pg.evaluate(()=>window.__clover.dbg.render());await new Promise(r=>setTimeout(r,800));
  const buf=await pg.screenshot({path:`final_pip/pillar_${tag}.png`});console.log(tag,JSON.stringify(r));await pg.close()}
 await b.close()})();
