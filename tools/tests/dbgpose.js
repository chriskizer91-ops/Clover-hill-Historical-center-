const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();pg.on('pageerror',e=>console.log('ERR',e.message));await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:180000});
 await pg.evaluate(()=>document.querySelector('#play').click());
 console.log(await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg;C.hold(true);const out=[];
  for(const [z,y] of[[C.GATES[0]-2,0],[C.GATES[1]-2,0],[C.GATES[2]-2,7.4]]){P.x=0;P.z=z;P.y=y;P.vx=P.vy=P.vz=0;C.step(140)}
  P.x=2.5;P.z=-298;for(let k=0;k<30;k++){P.vx=0;P.vz=6;C.step(1);P.vz=6}
  const F=D.FOX[3];out.push('style '+C.st().style+' vis '+F.root.visible+' spd '+Math.hypot(P.vx,P.vz)+' legL '+F.body.skeleton.bones[11].rotation.x.toFixed(3)+' hips y '+F.body.skeleton.bones[1].position.y.toFixed(3));
  const F2=D.FOX[2];out.push('tri legL '+F2.body.skeleton.bones[11].rotation.x.toFixed(3));
  return out.join('\n')}));await b.close()})();
