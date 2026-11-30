// odd cases: no off-screen picture (?nohdr), no cel finishing (?nocel), plain 8-bit (?ldr), landscape phone, desktop, a shrunken picture from the frame-time governor, walking back and forth through the gates
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const cases=[['index.html',412,915,1.75,'portrait'],['index.html?nohdr',412,915,1.75,'nohdr'],['index.html?nocel',412,915,1.75,'nocel'],['index.html?ldr&nomsaa',412,915,1.75,'ldr_nomsaa'],['index.html',915,412,1.75,'landscape'],['index.html',1280,720,1,'desktop']];
 for(const [url,w,h,dpr,tag] of cases){const pg=await b.newPage();await pg.setViewport({width:w,height:h,isMobile:tag!=='desktop',hasTouch:tag!=='desktop',deviceScaleFactor:dpr});
  const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
  await pg.goto('http://localhost:8765/'+url);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
  await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'});
  if(tag==='desktop')await pg.click('#play');else await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
  const st=await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);const at=(x,y,z,yaw,n=60)=>{for(let k=0;k<n;k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.setPitch(.3);C.step(1)}};
   at(17,-.35,C.Z3-20,-1.32);D.render();const i=C.info();return{zone:i.zone+1,hdr:i.hdr,buf:i.w+'x'+i.h,buildMs:C.z3().buildMs,tris:i.tris,calls:i.calls}});
  await new Promise(r=>setTimeout(r,1500));await pg.screenshot({path:`work3/tmp/rb_${tag}.png`});
  let extra='';
  if(tag==='portrait'){
   // the governor's smaller picture
   const g=await pg.evaluate(()=>{const C=window.__clover,D=C.dbg;C.info().qz[2]=.61;window.dispatchEvent(new Event('resize'));C.step(2);D.render();const i=C.info();return i.w+'x'+i.h+' pr '+i.pr.toFixed(2)});
   await new Promise(r=>setTimeout(r,800));await pg.screenshot({path:'work3/tmp/rb_governed.png'});extra+=' | governed picture '+g;
   await pg.evaluate(()=>{const C=window.__clover;C.info().qz[2]=1;window.dispatchEvent(new Event('resize'))});
   // back and forth through both gates with the real controls
   const seq=await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),out=[];
    const go=(x,z,t=260)=>{let n=0;key('KeyW',1);while(n++<t){const dx=x-P.x,dz=z-P.z;if(Math.hypot(dx,dz)<.5&&P.ground)break;C.setYaw(Math.atan2(-dx,-dz));C.step(1)}key('KeyW',0);C.step(4);const s=C.st();out.push('zone '+(s.zone+1)+' style '+s.style+' Z2grp '+D.Z[1].visible+' Z3grp '+D.Z[2].visible+' Z4grp '+D.Z[3].visible)};
    P.x=0;P.y=0;P.z=C.Z3-6;P.vx=P.vy=P.vz=0;C.step(30);go(0,C.Z3+5);C.step(120);go(0,C.Z3-6);C.step(120);
    P.x=0;P.y=7.2;P.z=C.GATES[2]+5;C.step(30);go(0,C.GATES[2]-5);C.step(120);go(0,C.GATES[2]+5);C.step(120);go(0,C.GATES[2]-5);C.step(120);return out});
   extra+=' | gates: '+seq.join(' -> ')}
  console.log(tag.padEnd(11),JSON.stringify(st),extra,'|',errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await pg.close()}
 await b.close()})();
