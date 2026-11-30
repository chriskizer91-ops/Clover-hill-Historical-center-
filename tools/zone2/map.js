// top-down picture of zone 2 rendered by the game itself: node map.js out.png [size]
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
pg.on('pageerror',e=>console.log('PAGEERROR '+e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
const S=+(process.argv[3]||1400);
const r=await pg.evaluate((S)=>{const C=window.__clover,D=C.dbg,T=D.THREE,z2=C.z2();C.hold(true);
  D.PSU.fogN.value=1e5;D.PSU.fogF.value=1e6;D.PSU.lod.value.set(1e5,1e6);D.PSU.snap.value.set(4000,4000);D.scene.fog.near=1e5;D.scene.fog.far=1e6;
  for(const ch of D.CH2){ch.H.visible=true;ch.L.visible=false}D.Z[0].visible=D.Z[2].visible=D.Z[3].visible=false;
  D.scene.traverse(o=>{if(o.isMesh&&o.material&&o.material.map&&o.parent===D.scene)o.visible=false});
  const cam=new T.OrthographicCamera(-56,56,56,-56,1,300);cam.position.set(0,120,-111);cam.up.set(0,0,-1);cam.lookAt(0,0,-111);cam.updateMatrixWorld();
  const rt=new T.WebGLRenderTarget(S,S);rt.texture.encoding=T.sRGBEncoding;D.scene.background=new T.Color(0x1c1c22);D.renderer.setRenderTarget(rt);D.renderer.setClearColor(0x1c1c22);D.renderer.clear();D.renderer.render(D.scene,cam);
  const px=new Uint8Array(S*S*4);D.renderer.readRenderTargetPixels(rt,0,0,S,S,px);D.renderer.setRenderTarget(null);
  const c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),im=g.createImageData(S,S);for(let y=0;y<S;y++)im.data.set(px.subarray((S-1-y)*S*4,(S-y)*S*4),y*S*4);g.putImageData(im,0,0);
  const info=C.info();
  return{url:c.toDataURL('image/png'),coins:info.coins,en:info.en,call:info.call,hide:C.HIDE_SPOTS,lights:D.LIGHTS2.map(l=>[l.x,l.z,l.c]),TT:z2.TT,VX:z2.VX,VZ:z2.VZ}},S);
fs.writeFileSync(process.argv[2],Buffer.from(r.url.split(',')[1],'base64'));delete r.url;fs.writeFileSync(process.argv[2].replace('.png','.json'),JSON.stringify(r));
await b.close()})();
