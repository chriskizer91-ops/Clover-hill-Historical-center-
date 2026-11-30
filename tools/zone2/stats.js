// triangles and draw calls actually drawn per frame in zone 2: several places, looking 8 ways from each
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const [f,spots] of [['base.html',[[0,0,-64],[0,.3,-78],[0,0,-100],[12,0,-68],[-10,0,-104]]],['index.html',[[0,0,-64.5],[0,-5,-90],[0,-4.7,-109],[0,-5,-128],[27,-5,-93],[-30,-5,-126],[-41,-5,-101],[42,1,-133],[0,-2,-152],[-12,-5,-139],[30,-4.65,-107]]]]){
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov(false));await pg.tap('#play');await new Promise(r=>setTimeout(r,600));
 const all=[];
 for(const [x,y,z] of spots){const row=[];for(let k=0;k<8;k++){await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(yaw);C.step(40);C.setYaw(yaw);C.step(3)},x,y,z,k*Math.PI/4);await new Promise(r=>setTimeout(r,700));
   const i=await pg.evaluate(()=>{const i=window.__clover.info();return[i.tris,i.calls,i.w,i.h,i.zone]});row.push(i);all.push(i)}
  console.log(f,[x,y,z].join(','),'tris',Math.min(...row.map(r=>r[0])),'-',Math.max(...row.map(r=>r[0])),'calls',Math.min(...row.map(r=>r[1])),'-',Math.max(...row.map(r=>r[1])),'zone',row[0][4]+1)}
 const t=all.map(r=>r[0]),c=all.map(r=>r[1]),avg=a=>Math.round(a.reduce((s,v)=>s+v,0)/a.length);
 console.log(f,'ZONE 2 per frame over',all.length,'views: triangles min',Math.min(...t),'avg',avg(t),'max',Math.max(...t),'| draw calls min',Math.min(...c),'avg',avg(c),'max',Math.max(...c),'| picture',all[0][2]+'x'+all[0][3],'| total in zone',JSON.stringify(await pg.evaluate(()=>window.__clover.info().zoneTris)),'| console:',errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'clean');
 await pg.close()}
await b.close()})();
