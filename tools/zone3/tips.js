// every zone 3 tip: stand at each tip's place and note which bubble comes up; then the three tips that wait for a moment rather than a place
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
const out=await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),seen=[],log=[];let last=null;
 const watch=n=>{for(let k=0;k<n;k++){C.step(1);const t=C.tip();if(t&&t!==last){seen.push(t);log.push('   "'+t+'"')}last=t}};
 const put=(x,z)=>{P.x=x;P.z=z;P.y=D.groundAt(x,z,50,0)[0];P.vx=P.vy=P.vz=0};
 put(0,C.Z3+1.5);C.step(5);log.push('walk in through the gate');key('KeyW',1);C.setYaw(0);watch(40);key('KeyW',0);watch(700);
 const calls=D.CALL.map((c,i)=>[c.x,c.z,c.r,i]).filter(c=>c[1]<C.Z3&&c[1]>C.GATES[2]);
 for(const [x,z,r] of calls){log.push('stand at tip place ('+x+', '+(C.Z3-z).toFixed(1)+' steps north), radius '+r);put(x,z);watch(520)}
 log.push('run across open grass (flowers), then turn to face the camera (face), then stand still (wind)');
 put(-20,C.Z3-70);key('KeyW',1);for(let k=0;k<110;k++){C.setYaw(Math.sin(k/30)*.5);C.step(1);const t=C.tip();if(t&&t!==last){seen.push(t);log.push('   "'+t+'"')}last=t}key('KeyW',0);watch(420);
 key('KeyS',1);C.setYaw(0);watch(60);key('KeyS',0);watch(520);watch(900);
 return{log,n:new Set(seen).size,lens:[...new Set(seen)].map(t=>t.length)}});
console.log(out.log.join('\n'));console.log('different bubbles seen:',out.n,'| lengths',out.lens.join(','));console.log(errs.join('|')||'no errors');await b.close()})();
