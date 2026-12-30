// Runs inside the game's page. Gives every shot a clean start, moves Pip along his marks and flies the film camera.
// A shot: {id, secs, pip:{at:[x,z], face:deg, walk:[[x,z],...], wait, jump:[seconds], style, hide}, fov,
//   cam:[{t,eye,to,fov}] or orbit:{c,deg,r,h,look} or follow:{off,look}, warm, before(C,D,P,T), each(C,u,P,D,t)}
// t in cam is a share of the shot (0 to 1), so a shot can be stretched to fit what is said over it. A list [a,b] moves from a to b.
window.STAGE=(()=>{
  const C=__clover,D=C.dbg,P=C.P,T=D.THREE,FPS=30;
  const key=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));
  const ground=(x,z,from=60)=>{const g=D.groundAt(x,z,from,0)[0];return isFinite(g)?g:0};
  // the painted hills and mountains stand on open cylinders: their top edge picked up a hair of the bottom row
  D.scene.traverse(o=>{if(o.isMesh&&o.geometry.type==='CylinderGeometry'&&o.geometry.parameters.radiusTop>400&&o.material.map){o.material.map.wrapT=T.ClampToEdgeWrapping;o.material.map.needsUpdate=true}});
  let shot=null,t=0,wp=0,jumps=[],down=false;
  // smooth path through the camera's marks: ease in and out of the first and last, glide through the ones between
  const mix=(k,name,t)=>{if(k.length===1)return k[0][name];let i=0;while(i<k.length-2&&t>k[i+1].t)i++;const a=k[i],b=k[i+1],d=b.t-a.t,u=Math.max(0,Math.min(1,(t-a.t)/d));
    const val=q=>[].concat(q[name]),A=val(a),B=val(b),p=k[i-1],n=k[i+2],ma=p?val(b).map((v,j)=>(v-val(p)[j])/(b.t-p.t)*d):A.map(()=>0),mb=n?val(n).map((v,j)=>(v-A[j])/(n.t-a.t)*d):B.map(()=>0),u2=u*u,u3=u2*u;
    const r=A.map((v,j)=>(2*u3-3*u2+1)*v+(u3-2*u2+u)*ma[j]+(-2*u3+3*u2)*B[j]+(u3-u2)*mb[j]);return Array.isArray(a[name])?r:r[0]};
  const orbit=(o,t)=>{const u=Math.max(0,Math.min(1,t/shot.secs)),e=o.linear?u:u*u*(3-2*u),l=(a)=>Array.isArray(a)?a[0]+(a[1]-a[0])*e:a,a=l(o.deg)*Math.PI/180,r=l(o.r),h=l(o.h),c=typeof o.c==='function'?o.c(C):o.c;return{eye:[c[0]+Math.sin(a)*r,c[1]+h,c[2]+Math.cos(a)*r],to:[c[0],c[1]+(o.look||0),c[2]]}};
  const follow=(f,t)=>{const l=a=>Array.isArray(a[0])?a[0].map((v,i)=>v+(a[1][i]-v)*Math.min(1,t/shot.secs)):a,o=l(f.off),k=l(f.look||[0,.8,0]);return{eye:[P.x+o[0],(f.flat!=null?f.flat:P.y)+o[1],P.z+o[2]],to:[P.x+k[0],(f.flat!=null?f.flat:P.y)+k[1],P.z+k[2]]}};
  FILM.cam=cam=>{if(!shot)return;const s=shot,k=s.orbit?orbit(s.orbit,t):s.follow?follow(s.follow,t):{eye:mix(s.cam,'eye',t/s.secs),to:mix(s.cam,'to',t/s.secs)};
    cam.position.set(...k.eye);cam.up.set(0,1,0);cam.lookAt(...k.to);const f=s.cam&&s.cam[0].fov?mix(s.cam,'fov',t/s.secs):Array.isArray(s.fov)?s.fov[0]+(s.fov[1]-s.fov[0])*Math.min(1,t/s.secs):s.fov||50;
    if(cam.fov!==f){cam.fov=f;cam.updateProjectionMatrix()}cam.updateMatrixWorld()};
  function drive(){const w=shot.pip&&shot.pip.walk;let go=false;
    if(w&&wp<w.length&&t>=(shot.pip.wait||0)){const [x,z]=w[wp],dx=x-P.x,dz=z-P.z;if(Math.hypot(dx,dz)<.45)wp++;else{C.setYaw(Math.atan2(-dx,-dz));go=true}}
    if(go!==down){key('KeyW',go);down=go}
    while(jumps.length&&t>=jumps[0]){jumps.shift();key('Space',1);key('Space',0)}}
  return{
    begin(s){shot=s;t=0;wp=0;const p=s.pip||{};jumps=(p.jump||[]).slice();if(down){key('KeyW',0);down=false}
      C.pines().forEach(o=>o.frozen=false);window.INKX=0;window.MO=0;D.CALL.forEach(c=>{c.done=true});   /* no speech bubbles, no staged surprises of the game's own */
      const [x,z]=p.at||[0,s.z||8];P.x=x;P.z=z;P.y=p.y!=null?p.y:ground(x,z);P.vx=P.vy=P.vz=0;P.knock=0;P.inv=0;P.f=(p.face||0)*Math.PI/180;C.setYaw(P.f+Math.PI);C.setPitch(.3);
      const zi=D.zoneOf(z);D.setZone(zi);if(zi<3)D.Z[0].visible=true;C.setStyle(p.style!=null?p.style:zi);
      const n=s.warm!=null?s.warm:45;for(let i=0;i<n;i++){P.x=x;P.z=z;P.vx=P.vz=0;P.f=(p.face||0)*Math.PI/180;C.tick(1/FPS)}
      if(s.before)(new Function('return ('+s.before+')'))()(C,D,P,T);if(s.each&&!s._each)s._each=(new Function('return ('+s.each+')'))();
      for(let i=0;i<(s.settle!=null?s.settle:zi===3?5:0);i++){P.x=x;P.z=z;P.vx=P.vz=0;P.f=(p.face||0)*Math.PI/180;C.tick(1/FPS);D.render()}
      return{zone:C.info().zone,y:P.y}},
    // draw the picture at time t. Call with rising times
    frame(dt=1/FPS){drive();if(shot._each)shot._each(C,t/shot.secs,P,D,t);C.tick(dt);if(shot.pip&&shot.pip.hide){D.FOX.forEach(f=>f&&(f.root.visible=false))}D.render();t+=dt;return D.renderer.info.render.triangles},
    skip(secs){const n=Math.round(secs*FPS);for(let i=0;i<n;i++){drive();if(shot._each)shot._each(C,t/shot.secs,P,D,t);C.tick(1/FPS);t+=1/FPS}},
    get t(){return t},P,ground}})();
