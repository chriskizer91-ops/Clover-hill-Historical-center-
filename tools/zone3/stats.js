// triangles and draw calls actually drawn per frame: several places, looking 8 ways from each. node work3/stats.js <page> '<json [[x,y,z],...]>' [dpr]
const puppeteer=require('puppeteer-core');
(async()=>{const [page,spotsJ,dpr='1']=process.argv.slice(2),spots=JSON.parse(spotsJ);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:+dpr});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});
 await pg.evaluate(()=>window.__clover.gov(false));await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const all=[];
 for(const [x,y,z,name] of spots){const row=await pg.evaluate((x,y,z)=>{const C=window.__clover,P=C.P,D=C.dbg,out=[];C.hold(true);for(let k=0;k<8;k++){for(let n=0;n<26;n++){P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;C.setYaw(k*Math.PI/4);C.setPitch(.36);C.step(1)}D.render();const i=C.info();out.push([i.tris,i.calls,i.zone])}return out},x,y,z);
  all.push(...row);console.log(page,(name||[x,y,z].join(',')).padEnd(22),'tris',String(Math.min(...row.map(r=>r[0]))).padStart(7),'-',String(Math.max(...row.map(r=>r[0]))).padStart(7),' calls',Math.min(...row.map(r=>r[1])),'-',Math.max(...row.map(r=>r[1])),' zone',row[0][2]+1)}
 const t=all.map(r=>r[0]),c=all.map(r=>r[1]),avg=a=>Math.round(a.reduce((s,v)=>s+v,0)/a.length);
 console.log(page,'over',all.length,'views: triangles min',Math.min(...t),'avg',avg(t),'max',Math.max(...t),'| draw calls min',Math.min(...c),'avg',avg(c),'max',Math.max(...c),'| console:',errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'clean');
 await b.close()})();
