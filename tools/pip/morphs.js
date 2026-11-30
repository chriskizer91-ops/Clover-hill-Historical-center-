// frames of each gate transformation. usage: node pipwork/morphs.js <outdir> [which=abc] [page]
const puppeteer=require('puppeteer-core');
(async()=>{
 const [outdir,which='abc',page='index.html']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.addStyleTag({content:'#bubble,#zone,#tri,#hud,#jump,#help{display:none!important}'});
 await pg.tap('#play');const sleep=ms=>new Promise(r=>setTimeout(r,ms));await sleep(800);await pg.evaluate(()=>window.__clover.hold(true));
 const G=await pg.evaluate(()=>window.__clover.GATES);
 const until=t=>pg.evaluate(t=>{const C=window.__clover;let g=0;while(C.info().mt!==null&&C.info().mt<t&&g++<400)C.step(1)},t);
 const run=async(tag,z0,z,y,times)=>{await pg.evaluate((z0,y)=>{const C=window.__clover,P=C.P;P.x=0;P.z=z0;P.y=y;P.vx=P.vz=P.vy=0;C.setYaw(0);C.setPitch(.36);C.step(60)},z0,y);
   await pg.evaluate((z,y)=>{const C=window.__clover,P=C.P;P.x=0;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(0);C.setPitch(.36);C.step(1)},z,y);
   for(const [i,t] of times.entries()){await until(t);const sp=await pg.evaluate(()=>{const C=window.__clover,D=C.dbg,P=C.P;D.render();const v=new D.THREE.Vector3(P.x,P.y+.75,P.z).project(D.camera);return [(v.x+1)/2*412,(1-v.y)/2*915]});await sleep(700);
   await pg.screenshot({path:`${outdir}/${tag}${i}.png`,clip:{x:Math.max(0,sp[0]-95),y:Math.max(0,sp[1]-125),width:190,height:230}})}
   await pg.evaluate(()=>window.__clover.step(200));{const sp=await pg.evaluate(()=>{const C=window.__clover,D=C.dbg,P=C.P;D.render();const v=new D.THREE.Vector3(P.x,P.y+.75,P.z).project(D.camera);return [(v.x+1)/2*412,(1-v.y)/2*915]});await sleep(700);await pg.screenshot({path:`${outdir}/${tag}9.png`,clip:{x:Math.max(0,sp[0]-95),y:Math.max(0,sp[1]-125),width:190,height:230}})}console.log(tag,JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{zone:i.zone,mt:i.mt,fox:i.fox,bub:i.bub,q:i.q}})))};
 if(which.includes('a'))await run('a',G[0]+3,G[0]-.6,0,[.3,.6,.9,1.3,1.8,2.3,2.8,3.2]);
 if(which.includes('b'))await run('b',G[1]+3,G[1]-.6,0,[.3,.7,1.0,1.3,1.6,1.9,2.3]);
 if(which.includes('c'))await run('c',G[2]+2.5,G[2]-.7,7.4,[.3,.7,1.0,1.3,1.6,1.9,2.3]);
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).slice(0,15).join('\n')||'no errors');await b.close();
})();
