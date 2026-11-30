// top-down picture of zone 3 rendered by the game itself: node work3/map.js out.png [size]
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
pg.on('pageerror',e=>console.log('PAGEERROR '+e.message));
await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});
const S=+(process.argv[3]||1400);
const r=await pg.evaluate((S)=>{const C=window.__clover,D=C.dbg,T=D.THREE;C.hold(true);D.setZone(2);C.step(2);
  D.scene.fog.near=1e5;D.scene.fog.far=1e6;C.CEL.fogN.value=1e5;C.CEL.fogF.value=1e6;
  D.Z[0].visible=D.Z[1].visible=D.Z[3].visible=false;for(const c of D.CULL)c.m.visible=true;for(const g of C.z3().grass)g.visible=true;
  D.scene.traverse(o=>{if(o.isMesh&&o.parent===D.scene)o.visible=false});
  const H=60,cz=C.Z3-55,cam=new T.OrthographicCamera(-H,H,H,-H,1,400);cam.position.set(0,150,cz);cam.up.set(0,0,-1);cam.lookAt(0,0,cz);cam.updateMatrixWorld();
  const rt=new T.WebGLRenderTarget(S,S);rt.texture.encoding=T.sRGBEncoding;D.renderer.setRenderTarget(rt);D.renderer.setClearColor(0x1c1c22);D.renderer.clear();D.renderer.render(D.scene,cam);
  const px=new Uint8Array(S*S*4);D.renderer.readRenderTargetPixels(rt,0,0,S,S,px);D.renderer.setRenderTarget(null);
  const c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),im=g.createImageData(S,S);for(let y=0;y<S;y++)im.data.set(px.subarray((S-1-y)*S*4,(S-y)*S*4),y*S*4);for(let i=3;i<im.data.length;i+=4)im.data[i]=255;g.putImageData(im,0,0);
  const info=C.info();
  return{url:c.toDataURL('image/png'),coins:info.coins,en:info.en,call:info.call,hide:C.HIDE_SPOTS,Z3:C.Z3,H,cz,gates:C.GATES}},S);
fs.writeFileSync(process.argv[2],Buffer.from(r.url.split(',')[1],'base64'));delete r.url;fs.writeFileSync(process.argv[2].replace('.png','.json'),JSON.stringify(r));
await b.close()})();
