const puppeteer=require('puppeteer-core');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:915,height:412,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>window.__clover.gov(false));await pg.addStyleTag({content:'#bubble{display:none!important}'});
 await pg.tap('#play');await new Promise(r=>setTimeout(r,800));
 const go=async(x,y,z,yaw,name)=>{await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P;P.x=x;P.y=y;P.z=z;C.setYaw(yaw);C.step(120)},x,y,z,yaw);await new Promise(r=>setTimeout(r,3500));await pg.screenshot({path:`it/${name}.png`});
   console.log(name,JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{zone:i.zone,w:i.w,h:i.h,tris:i.tris,calls:i.calls}})))};
 await go(0,.3,-76,.5,'l2');
 // rotate to portrait while inside the PS1 zone: the picture must re-size itself
 await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});await new Promise(r=>setTimeout(r,1500));
 console.log('after rotate',JSON.stringify(await pg.evaluate(()=>{const i=window.__clover.info();return{w:i.w,h:i.h}})));
 await pg.setViewport({width:915,height:412,isMobile:true,hasTouch:true,deviceScaleFactor:2.625});await new Promise(r=>setTimeout(r,1000));
 await go(0,7.2,-150,0,'l3');await go(2,22,-204,.1,'l4');
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')&&!e.includes('fonts')).join(' | ')||'no errors');await b.close();
})();
