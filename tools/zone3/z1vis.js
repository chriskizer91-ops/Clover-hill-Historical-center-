// in zone 1, is anything of zones 3/4 visible at all? Render with and without them and count differing pixels.
const puppeteer=require('puppeteer-core');
(async()=>{const page=process.argv[2]||'v5.html';
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const out=await pg.evaluate(()=>{const C=window.__clover,P=C.P,D=C.dbg,gl=D.renderer.getContext(),res=[];C.hold(true);
  const grab=()=>{D.render();const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight,px=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,px);return px};
  for(const [x,y,z,yaw,pitch] of[[0,0,8,0,.36],[0,0,8,0,.12],[0,0,-25,0,.2],[0,0,-55,0,.12],[10,0,-10,.3,.12],[-15,0,-40,-.4,.12],[0,6,-45,0,.12],[18,0,-58,0,.12]]){
   for(let k=0;k<40;k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.setPitch(pitch);C.step(1)}
   D.Z[2].visible=D.Z[3].visible=true;const a=grab(),t1=C.info().tris;D.Z[2].visible=D.Z[3].visible=false;const b2=grab(),t2=C.info().tris;D.Z[2].visible=D.Z[3].visible=true;
   let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b2[i])+Math.abs(a[i+1]-b2[i+1])+Math.abs(a[i+2]-b2[i+2])>6)n++;res.push({at:[x,y,z,yaw,pitch],diffPixels:n,trisWith:t1,trisWithout:t2})}
  return res});
 for(const r of out)console.log(page,JSON.stringify(r));await b.close()})();
