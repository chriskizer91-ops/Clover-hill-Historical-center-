// fall off every pillar in 16 directions with the real controls, then try to walk away; and walk into every pillar/cliff gap.
// checks: Pip can move afterwards, the camera is never inside a solid, and the screen isn't black (sampled screenshots)
const puppeteer=require('puppeteer-core');
(async()=>{const [page='index.html',shots='4']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri{display:none!important}'});await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);
  // through the gates in order
  for(const [z,y] of[[C.GATES[0]-2,0],[C.GATES[1]-2,0]]){P.x=0;P.z=z;P.y=y;P.vx=P.vy=P.vz=0;C.step(140)}
  const key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));
  const inPoly=(p,x,z)=>{let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const a=p[i],b=p[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c};const camIn=()=>{const c=D.camera.position;for(const s of D.solids){if(s.t==='h'){if(c.x>=s.x0&&c.x<=s.x1&&c.z>=s.z0&&c.z<=s.z1&&c.y<s.fn(c.x,c.z))return 'h';continue}
     if(c.y>s.top||c.y<s.bottom)continue;if(s.t==='box'&&c.x>=s.x0&&c.x<=s.x1&&c.z>=s.z0&&c.z<=s.z1)return 'box';if(s.t==='cyl'&&Math.hypot(c.x-s.x,c.z-s.z)<s.r+.08)return 'cyl r'+s.r+' top'+s.top+' d'+Math.hypot(c.x-s.x,c.z-s.z).toFixed(2);if(s.t==='poly'&&c.x>=s.x0&&c.x<=s.x1&&c.z>=s.z0&&c.z<=s.z1&&inPoly(s.p,c.x,c.z))return 'poly top'+s.top}
     return D.solidAt3(c.x,c.y,c.z)?'L3':''};
  window.__t={key,camIn,walk(ang,n){const out={inSolid:0,max:0};key('KeyW',1);for(let k=0;k<n;k++){C.setYaw(ang+Math.PI);C.step(1);const w=camIn();if(w){out.inSolid++;out.what=w}}key('KeyW',0);C.step(3);return out}}});
 const PIL=await pg.evaluate(()=>{const ZO4=window.__clover.ZO4;return [[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]].map(([x,z,h])=>[x,z+ZO4,h])});
 let fails=0,cams=0,n=0,shotN=0;const res=[];
 for(const [pi,[px,pz,ph]] of PIL.entries()){for(let k=0;k<16;k++){const a=k*Math.PI/8;
   const r=await pg.evaluate((px,pz,ph,a)=>{const C=window.__clover,P=C.P,T=window.__t;P.x=px+Math.sin(a)*1.1;P.z=pz+Math.cos(a)*1.1;P.y=ph;P.vx=P.vy=P.vz=0;P.f=a;C.setYaw(a+Math.PI);C.step(20);
     const w1=T.walk(a,90);   // run off the edge and keep going
     const at1=[P.x,P.y,P.z];let moved=0,cam=w1.inSolid,what=w1.what||'';
     for(const b of[a+Math.PI,a+Math.PI/2,a-Math.PI/2]){const s=[P.x,P.z];const w=T.walk(b,40);if(w.inSolid&&!window.__dd)window.__dd=JSON.stringify(C.dbg.CAMDBG)+' cam '+C.dbg.camera.position.toArray().map(v=>v.toFixed(2))+' P '+[P.x,P.y,P.z].map(v=>v.toFixed(2));cam+=w.inSolid;if(w.what)what=w.what;moved=Math.max(moved,Math.hypot(P.x-s[0],P.z-s[1]))}
     return {at:at1.map(v=>+v.toFixed(2)),moved:+moved.toFixed(2),cam,what,zone:C.st().zone,unst:0}},px,pz,ph,a);
   n++;if(r.moved<.5)fails++;if(r.cam)cams++;res.push([pi,k,r]);
   if(r.moved<.5||r.cam)console.log('pillar',pi,'dir',k,JSON.stringify(r));
   if(shotN<+shots&&(k%4===0&&pi>=3)){await pg.evaluate(()=>window.__clover.dbg.render());await new Promise(r=>setTimeout(r,300));const buf=await pg.screenshot({path:`pipwork/shots/pil_${pi}_${k}.png`});shotN++}}}
 console.log(await pg.evaluate(()=>window.__dd));console.log(`falls: ${n}, stuck (could not walk .5 away): ${fails}, camera-inside-solid frames in ${cams} runs`);
 // gaps between each pillar and its neighbours / the terrace cliff: walk into them from several sides
 let gapFails=0,gapCams=0,gn=0;
 for(const [pi,[px,pz,ph]] of PIL.entries())for(let k=0;k<12;k++){const a=k*Math.PI/6;
   const r=await pg.evaluate((px,pz,a)=>{const C=window.__clover,P=C.P,T=window.__t,D=C.dbg;let x=px+Math.sin(a)*3.2,z=pz+Math.cos(a)*3.2;const g=D.groundAt(x,z,0.5,1)[0];P.x=x;P.z=z;P.y=isFinite(g)?g:0;P.vx=P.vy=P.vz=0;C.step(10);
     if(D.blocked(P.x,P.z,P.y))return {skip:1};const w=T.walk(a+Math.PI,70);let moved=0;let cam=w.inSolid;for(const b of[a,a+Math.PI/2,a-Math.PI/2]){const s=[P.x,P.z];const w2=T.walk(b,35);cam+=w2.inSolid;moved=Math.max(moved,Math.hypot(P.x-s[0],P.z-s[1]))}
     return {moved:+moved.toFixed(2),cam,y:+P.y.toFixed(2)}},px,pz,a);
   if(r.skip)continue;gn++;if(r.moved<.5)gapFails++;if(r.cam)gapCams++;if(r.moved<.5||r.cam)console.log('gap',pi,k,JSON.stringify(r))}
 console.log(`gap walks: ${gn}, stuck: ${gapFails}, camera-inside runs: ${gapCams}`);
 // the 2->3 gateway teleport from the report
 const gw=await pg.evaluate(()=>{const C=window.__clover,P=C.P,T=window.__t;P.x=0;P.y=.3;P.z=-165;P.vx=P.vy=P.vz=0;C.setYaw(0);C.step(60);return {cam:T.camIn(),cpos:C.dbg.camera.position.toArray().map(v=>+v.toFixed(2)),zone:C.st().zone}});
 await pg.evaluate(()=>window.__clover.dbg.render());await new Promise(r=>setTimeout(r,500));await pg.screenshot({path:'pipwork/shots/gateway23.png'});console.log('gateway (0,.3,-165):',JSON.stringify(gw));
 console.log(errs.slice(0,8).join('\n')||'console clean');await b.close()})();
