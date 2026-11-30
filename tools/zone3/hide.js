// can Pip really walk (and jump) to every zone 3 hiding place? each one is approached with the real controls from a nearby open spot
const puppeteer=require('puppeteer-core');
const Z3=-161,zv=v=>Z3-v,LH=[42,31.2],gal=a=>[LH[0]+Math.sin(a)*2.6,zv(LH[1])+Math.cos(a)*2.6];
const R={13:{s:[34.2,31],r:[[37.4,zv(31.6),{j:1}],[38.3,zv(33.5),{j:1,t:150}],[40.1,zv(32.4),{t:200,w:'bounce'}],gal(3.4),gal(2.5),gal(1.75)]},
 14:{s:[37.4,31.6],r:[[39.6,zv(35.2)],[43.5,zv(35.5)]]},
 15:{s:[-27.5,61.9],r:[[-28.5,zv(61.9),{j:1}],[-30.9,zv(61.9),{j:1}],[-31,zv(63.2)],[-32.6,zv(65.5)],[-32.6,zv(67.75)]]},
 16:{s:[-33,61],r:[[-37.4,zv(62)]]},
 17:{s:[-16.2,37.2],r:[[-16.4,zv(40.3),{j:1}],[-18.9,zv(43.1),{j:1}],[-22.2,zv(45.6),{j:1}],[-21.6,zv(48)]]},
 18:{s:[29.5,63.5],r:[[33.2,zv(62.6),{j:1,jd:2.8}],[35.9,zv(63.1),{j:1}],[37.6,zv(63.6),{j:1,t:150}]],last:{t:220,w:'bounce'}},
 19:{s:[20,8],r:[[22,zv(7)]]},
 20:{s:[-20,25],r:[[-23.6,zv(25.6)],[-24.9,zv(24.4)]]},
 21:{s:[17,33],r:[],last:{j:1}},
 22:{s:[40,80],r:[]},
 23:{s:[-34,84],r:[[-37.6,zv(76.2)],[-40.2,zv(71.8),{j:1}]]},
 24:{s:[-30,88],r:[[-36,zv(97.4)],[-40,zv(96.6)]]}};
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
const res=await pg.evaluate((R,Z3)=>{const C=window.__clover,P=C.P,D=C.dbg,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),out=[];
 const go=(x,z,o={})=>{let n=0,last=[P.x,P.z],still=0,jumped=false;if(o.w==='bounce'){let g=0;while(g++<200&&!(P.vy>14))C.step(1)}key('KeyW',1);while(n++<(o.t||260)){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<(o.r||.42)&&P.ground)break;C.setYaw(Math.atan2(-dx,-dz));if(o.j&&!jumped&&P.ground&&(!o.jd||d<o.jd)){key('Space',1);key('Space',0);jumped=true}C.step(1);
   const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground){if(++still>5){key('Space',1);key('Space',0);still=0}}else still=0}key('KeyW',0);for(let k=0;k<4;k++)C.step(1)};
 P.x=0;P.y=0;P.z=Z3-2;C.step(140);
 C.HIDE_SPOTS.forEach((h,i)=>{const q=R[i+1];if(!q)return;const sx=q.s[0],sz=Z3-q.s[1];P.x=sx;P.z=sz;P.y=D.groundAt(sx,sz,50,0)[0];P.vx=P.vy=P.vz=0;C.step(30);for(const [x,z,o] of q.r)go(x,z,o);go(h.x,h.z,Object.assign({r:.5,t:220},q.last||{}));
  const d=Math.hypot(P.x-h.x,P.z-h.z);out.push({n:i+1,reached:d<.6&&Math.abs(P.y-h.y)<.35,at:[+P.x.toFixed(2),+P.y.toFixed(2),+P.z.toFixed(2)],want:[h.x,h.y,h.z],note:h.note.slice(0,60)})});return out},R,Z3);
for(const r of res)console.log(r.reached?'OK  ':'FAIL',r.n,JSON.stringify(r.at),'want',JSON.stringify(r.want),r.note);
console.log(errs.join('|')||'no errors');await b.close()})();
