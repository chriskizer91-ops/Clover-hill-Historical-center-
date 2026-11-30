// top-down picture of zone 4 drawn by the game itself + the data for the overlay: node work4/map4.js out.png [size]
const puppeteer=require('puppeteer-core'),fs=require('fs');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});pg.on('pageerror',e=>console.log('PAGEERROR '+e.message));
await pg.goto('http://localhost:8765/index.html?nohdr');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:240000});await pg.tap('#play');const S=+(process.argv[3]||1500);
const r=await pg.evaluate((S)=>{const C=window.__clover,D=C.dbg,T=D.THREE,P=C.P,G4=C.GATES[2],Z=D.Z4;C.hold(true);for(let k=0;k<30;k++){P.x=0;P.z=G4-75;P.y=D.hv(0,75);C.step(1)}
  D.Z4U.fogP.value.x=0;D.scene.fog.near=1e5;D.scene.fog.far=1e6;for(const c of Z.cls)if(c.L&&c.L.length)c.L[c.L.length-1].d=1e4;
  const H=80,cz=G4-73,cam=new T.OrthographicCamera(-H,H,H,-H,1,600);cam.position.set(0,300,cz);cam.up.set(0,0,-1);cam.lookAt(0,0,cz);cam.updateMatrixWorld();
  Z.assign(cam,2,0);for(const c of Z.chunks){c.a.visible=true;c.b.visible=false}Z.imp.mesh.visible=false;Z.apron.visible=false;D.Z[0].visible=D.Z[1].visible=D.Z[2].visible=false;D.scene.traverse(o=>{if(o.isMesh&&o.parent===D.scene)o.visible=false});D.scene.children.forEach(o=>{if(o.isGroup&&D.Z.indexOf(o)<0)o.visible=false});
  Z.noShadow=true;const rt=new T.WebGLRenderTarget(S,S);rt.texture.encoding=T.sRGBEncoding;D.renderer.setRenderTarget(rt);D.renderer.setClearColor(0x1c1c22);D.renderer.clear();D.renderer.render(D.scene,cam);
  const px=new Uint8Array(S*S*4);D.renderer.readRenderTargetPixels(rt,0,0,S,S,px);D.renderer.setRenderTarget(null);
  const c=document.createElement('canvas');c.width=c.height=S;const g=c.getContext('2d'),im=g.createImageData(S,S);for(let y=0;y<S;y++)im.data.set(px.subarray((S-1-y)*S*4,(S-y)*S*4),y*S*4);for(let i=3;i<im.data.length;i+=4)im.data[i]=255;g.putImageData(im,0,0);
  const info=C.info(),L=D.L4,pp=a=>a.map(p=>[+p.x.toFixed(1),+p.y.toFixed(1)]);
  return{url:c.toDataURL('image/png'),coins:info.coins.filter(q=>q[2]<G4).map(q=>[q[0],G4-q[2]]),en:info.en.filter(e=>e[0].z<G4).map(e=>[[e[0].x,G4-e[0].z],[e[1].x,G4-e[1].z]]),call:info.call.filter(q=>q[1]<G4).map(q=>[q[0],G4-q[1],q[2]]),hide:C.HIDE_SPOTS.map((h,i)=>[i+1,h.x,G4-h.z,h.note]).filter(h=>h[2]>0),H,cv:73,path:pp(L.pathP),side:L.sideP.map(pp),star:[Z.star.x,G4-Z.star.z],nc:info.nCoins,held:Z.held}},S);
fs.writeFileSync(process.argv[2],Buffer.from(r.url.split(',')[1],'base64'));delete r.url;fs.writeFileSync(process.argv[2].replace('.png','.json'),JSON.stringify(r));console.log('coins',r.coins.length,'of',r.nc,'bugs',r.en.length,'hide',r.hide.length,'tips',r.call.length);await b.close()})();
