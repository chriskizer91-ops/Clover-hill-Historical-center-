const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:1000,height:640});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.text())});
 await pg.goto('http://localhost:8765/index.html');await new Promise(r=>setTimeout(r,4000));
 await pg.screenshot({path:'s0.png'});
 await pg.click('#play');await new Promise(r=>setTimeout(r,1500));
 await pg.screenshot({path:'s1.png'});
 const spots=JSON.parse(process.argv[2]||'[]');
 for(const [i,[x,y,z,yaw]] of spots.entries()){
  await pg.evaluate((x,y,z,yaw)=>{const P=window.__clover.P;P.x=x;P.y=y;P.z=z;P.vx=P.vz=P.vy=0;window.__clover.setYaw(yaw)},x,y,z,yaw);
  await new Promise(r=>setTimeout(r,2500));await pg.screenshot({path:`p${i}.png`});
 }
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i).slice(0,15).join('\n')||'no errors');await b.close();
})();
