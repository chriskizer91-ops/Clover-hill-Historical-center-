// can Pip really walk (and jump) to every hiding place? each one is approached with the real controls from a nearby open spot
const puppeteer=require('puppeteer-core');
const R={1:[[-13.6,-139.6],[-14.1,-142.9,{j:1}],[-15.4,-145.9,{j:1}],[-16.6,-148.8,{j:1}],[-16.6,-152.4,{j:1}]],2:[[-33,-101],[-41,-100.5],[-44.5,-99]],3:[[30,-96.6],[29.3,-100.7,{j:1}],[30.7,-103.5,{j:1}],[30.7,-106.9,{j:1}],[31.8,-108.4]],
 4:[[21.5,-82.7],[27.5,-82.8],[27.5,-81.2],[27.5,-79.5,{j:1}],[29.8,-79.5,{j:1}],[31,-80.8],[31,-82.8],[31,-85,{j:1}]],5:[[21.5,-82.7],[26.5,-82.8]],
 6:[[-29,-133.5],[-31.03,-134.8,{j:1}],[-33.82,-136.03,{j:1}],[-36.29,-134.24,{j:1}],[-35.97,-131.2,{j:1}]],7:[[-13.7,-64.3]],
 8:[[28.4,-122.6],[28.4,-125.6,{j:1}],[28.6,-129],[33.5,-131.9],[36,-131.9,{j:1}],[36,-134.9,{j:1}],[36.4,-137.8,{j:1}],[39,-137.8,{j:1}],[43,-131],[46.6,-129.3]],
 9:[[30,-96.9],[38,-97.3],[42.5,-98.6]],10:[[-20,-72],[-28.5,-74.5]],11:[[0,-104.5],[1.1,-110.6]],12:[[14,-139.5],[15,-142.3],[27,-142.3],[27.2,-146]]};
const START={1:[-8,-135],2:[-25,-101],3:[30,-92],4:[18,-82.7],5:[18,-82.7],6:[-26,-133.5],7:[-13.7,-62.5],8:[25,-120],9:[30,-90],10:[-15,-72],11:[0,-100],12:[8,-134]};
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
const res=await pg.evaluate((R,START)=>{const C=window.__clover,P=C.P,D=C.dbg,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),out=[];
 const go=(x,z,o={})=>{let n=0,last=[P.x,P.z],still=0,jumped=false;key('KeyW',1);while(n++<(o.t||260)){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<(o.r||.42)&&P.ground)break;C.setYaw(Math.atan2(-dx,-dz));if(o.j&&!jumped&&P.ground){key('Space',1);key('Space',0);jumped=true}C.step(1);
   const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground){if(++still>5){key('Space',1);key('Space',0);still=0}}else still=0}key('KeyW',0);for(let k=0;k<4;k++)C.step(1)};
 P.x=0;P.y=0;P.z=-63;C.step(140);
 C.HIDE_SPOTS.forEach((h,i)=>{const s=START[i+1];P.x=s[0];P.z=s[1];P.y=D.groundAt(s[0],s[1],50,0)[0];P.vx=P.vy=P.vz=0;C.step(20);for(const [x,z,o] of R[i+1])go(x,z,o);go(h.x,h.z,{j:[4,6,11].includes(i+1)?1:0,r:.5,t:200});
  const d=Math.hypot(P.x-h.x,P.z-h.z);out.push({n:i+1,reached:d<.6&&Math.abs(P.y-h.y)<.35,at:[+P.x.toFixed(2),+P.y.toFixed(2),+P.z.toFixed(2)],want:[h.x,h.y,h.z],note:h.note.slice(0,46)})});return out},R,START);
for(const r of res)console.log(r.reached?'OK  ':'FAIL',r.n,JSON.stringify(r.at),'want',JSON.stringify(r.want),r.note);
console.log(errs.join('|')||'no errors');await b.close()})();
