// what is being drawn from a spot: node work3/tri.js x y z yaw [page]
const puppeteer=require('puppeteer-core');
(async()=>{const [x,y,z,yaw,page='index.html']=process.argv.slice(2);
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:90000});await pg.evaluate(()=>window.__clover.gov(false));
 await pg.tap('#play');await new Promise(r=>setTimeout(r,500));
 const out=await pg.evaluate((x,y,z,yaw)=>{const C=window.__clover,P=C.P,D=C.dbg,T=D.THREE;C.hold(true);for(let k=0;k<60;k++){P.x=x;P.y=y;P.z=z;P.vx=P.vy=P.vz=0;C.setYaw(yaw);C.step(1)}D.render();
  const fr=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(D.camera.projectionMatrix,D.camera.matrixWorldInverse)),rows=[];
  const vis=o=>{for(let q=o;q;q=q.parent)if(!q.visible)return false;return true};
  D.scene.traverse(o=>{if(!o.isMesh||!vis(o))return;const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();if(o.frustumCulled&&!fr.intersectsSphere(g.boundingSphere.clone().applyMatrix4(o.matrixWorld)))return;
    let n=(g.index?g.index.count:g.attributes.position.count)/3;if(g.drawRange.count!==Infinity)n=Math.min(n,g.drawRange.count/3);if(o.isInstancedMesh)n*=o.count;
    let zi=-1;for(let q=o;q;q=q.parent){const k=D.Z.indexOf(q);if(k>=0)zi=k}
    const m=Array.isArray(o.material)?o.material[0]:o.material,nm=(m.map&&m.map.image&&Object.keys(D.IMG).find(k=>D.IMG[k]===m.map.image))||m.type;rows.push([Math.round(n),'Z'+(zi+1),nm+(o.isInstancedMesh?' x'+o.count:'')])});
  rows.sort((a,b)=>b[0]-a[0]);const tot={};for(const r of rows)tot[r[1]]=(tot[r[1]]||0)+r[0];
  return{info:C.info().tris+'t/'+C.info().calls+'c',n:rows.length,tot,top:rows.slice(0,34).map(r=>r.join(' ')).join('\n')}},+x,+y,+z,+yaw);
 console.log(out.info,'meshes',out.n,JSON.stringify(out.tot));console.log(out.top);console.log(errs.join('\n')||'no errors');await b.close()})();
