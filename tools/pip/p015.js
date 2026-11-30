const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,400));
 console.log(await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);for(const [z,y] of[[C.GATES[0]-2,0],[C.GATES[1]-2,0]]){P.x=0;P.z=z;P.y=y;P.vx=P.vy=P.vz=0;C.step(140)}
  const key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));const out=[];
  const px=0,pz=C.ZO4-126,ph=1.2,a=15*Math.PI/8;P.x=px+Math.sin(a)*1.1;P.z=pz+Math.cos(a)*1.1;P.y=ph;P.vx=P.vy=P.vz=0;C.setYaw(a+Math.PI);C.step(20);
  const walk=(an,n)=>{key('KeyW',1);for(let k=0;k<n;k++){C.setYaw(an+Math.PI);C.step(1);const c=D.camera.position;const d=Math.hypot(c.x-px,c.z-pz);if(d<1.7&&c.y<1.3)out.push(k+' cam '+[c.x,c.y,c.z].map(v=>v.toFixed(2))+' d '+d.toFixed(2)+' P '+[P.x,P.y,P.z].map(v=>v.toFixed(2))+' '+JSON.stringify(D.CAMDBG))}key('KeyW',0);C.step(3)};
  walk(a,90);for(const bb of[a+Math.PI,a+Math.PI/2,a-Math.PI/2])walk(bb,40);return out.join('\n')}));await b.close()})();
