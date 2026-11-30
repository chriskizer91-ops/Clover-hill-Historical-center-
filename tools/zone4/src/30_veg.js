// ---- model building: tubes for trunks and branches, two-triangle leaves, grass tufts, ferns
const GB4=()=>({p:[],n:[],u:[],c:[],w:[],ix:[]});
function geo4(B){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(B.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(B.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(B.u,2));g.setAttribute('color',new THREE.Float32BufferAttribute(B.c,3));g.setAttribute('wd',new THREE.Float32BufferAttribute(B.w,1));g.setIndex(B.ix);return g}
function tube4(B,pts,seg,uRep=2){const n=pts.length,T=new THREE.Vector3(),N=new THREE.Vector3(),Bn=new THREE.Vector3(),k0=B.p.length/3;let len=0;
  for(let i=0;i<n;i++){const a=pts[Math.max(0,i-1)],b=pts[Math.min(n-1,i+1)],p=pts[i];T.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize();if(i)len+=Math.hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1],p[2]-pts[i-1][2]);
    N.set(Math.abs(T.y)>.9?1:0,Math.abs(T.y)>.9?0:1,0).cross(T).normalize();Bn.crossVectors(T,N);
    for(let s=0;s<=seg;s++){const an=s/seg*PI*2,cx=Math.cos(an),sx=Math.sin(an),nx=N.x*cx+Bn.x*sx,ny=N.y*cx+Bn.y*sx,nz=N.z*cx+Bn.z*sx;B.p.push(p[0]+nx*p[3],p[1]+ny*p[3],p[2]+nz*p[3]);B.n.push(nx,ny,nz);B.u.push(s/seg*uRep,len/1.3);B.c.push(1,1,1);B.w.push(0)}
    if(i)for(let s=0;s<seg;s++){const a0=k0+(i-1)*(seg+1)+s,b0=a0+seg+1;B.ix.push(a0,a0+1,b0,a0+1,b0+1,b0)}}}
function leaf4(B,c,out,size,rg,tint,wide=.3){const a=new THREE.Vector3(rg()-.5,rg()-.8,rg()-.5).addScaledVector(out,.5).normalize(),s=new THREE.Vector3(rg()-.5,rg()-.5,rg()-.5).cross(a).normalize(),f=new THREE.Vector3().crossVectors(s,a),k=B.p.length/3,h=size*.5,w=size*wide,d=size*.07;
  B.p.push(c.x-a.x*h,c.y-a.y*h,c.z-a.z*h, c.x+s.x*w+f.x*d,c.y+s.y*w+f.y*d,c.z+s.z*w+f.z*d, c.x+a.x*h,c.y+a.y*h,c.z+a.z*h, c.x-s.x*w+f.x*d,c.y-s.y*w+f.y*d,c.z-s.z*w+f.z*d);
  const nx=out.x*.8+f.x*.3,ny=out.y*.8+f.y*.3+.15,nz=out.z*.8+f.z*.3,l=1/Math.hypot(nx,ny,nz),u0=rg()*.8,v0=rg()*.8,wd=.05+rg()*.95;
  for(let q=0;q<4;q++){B.n.push(nx*l,ny*l,nz*l);B.c.push(tint[0],tint[1],tint[2]);B.w.push(wd)}B.u.push(u0+.09,v0,u0+.18,v0+.09,u0+.09,v0+.18,u0,v0+.09);B.ix.push(k,k+1,k+2,k,k+2,k+3)}
// a leafy tree: trunk, branches, and clouds of leaves round the branch ends. lod 0 = every leaf, 1 = an eighth as many (bigger), 2 = lumps (only ever used to cast shadows)
function tree4(sp,lod){const rg=mkRng(sp.seed),bark=GB4(),lf=GB4(),seg=lod?5:10,V=new THREE.Vector3(),O=new THREE.Vector3(),blobs=[];
  const tr=[];for(let i=0;i<=(lod?3:8);i++){const t=i/(lod?3:8),y=t*sp.th;tr.push([Math.sin(t*2.2+sp.seed)*sp.bend*t,y,Math.cos(t*1.7+sp.seed)*sp.bend*t,sp.tr*(1-.55*t)+sp.tr*.9*Math.pow(1-t,6)])}
  tube4(bark,tr,seg,3);
  for(let b=0;b<sp.nb;b++){const t=sp.b0+(1-sp.b0)*(b+rg()*.6)/sp.nb,y=t*sp.th,an=b*2.4+rg()*.8,up=sp.up*(.6+rg()*.7)+(b===sp.nb-1?1.2:0),L=sp.bl*(.75+rg()*.5)*(1-.35*t),bx=Math.sin(t*2.2+sp.seed)*sp.bend*t,bz=Math.cos(t*1.7+sp.seed)*sp.bend*t,pts=[];
    for(let i=0;i<=(lod?2:5);i++){const s=i/(lod?2:5);pts.push([bx+Math.sin(an)*L*s,y+up*L*s*(1-.3*s)+Math.sin(s*3)*.15,bz+Math.cos(an)*L*s,sp.tr*.42*(1-t*.4)*(1-.75*s)+.03])}
    if(lod<2)tube4(bark,pts,lod?4:6,1.5);const e=pts[pts.length-1],m=pts[pts.length>>1];
    blobs.push([e[0],e[1]+sp.br*.3,e[2],sp.br*(.8+rg()*.45)]);if(sp.mid)blobs.push([m[0]+(rg()-.5),m[1]+sp.br*.5,m[2]+(rg()-.5),sp.br*(.6+rg()*.3)])}
  blobs.push([tr[tr.length-1][0],sp.th+sp.br*.4,tr[tr.length-1][2],sp.br*1.05]);
  let cy=0,top=0,rad=0;for(const b of blobs){cy+=b[1]/blobs.length;top=Math.max(top,b[1]+b[3]);rad=Math.max(rad,Math.hypot(b[0],b[2])+b[3])}
  if(lod===2){for(const b of blobs){const g=new THREE.IcosahedronGeometry(b[3]*.82,0),q=g.attributes.position,k=bark.p.length/3;for(let i=0;i<q.count;i++){bark.p.push(q.getX(i)+b[0],q.getY(i)*.8+b[1],q.getZ(i)+b[2]);bark.n.push(0,1,0);bark.u.push(0,0);bark.c.push(1,1,1);bark.w.push(0);bark.ix.push(k+i)}}return{sh:geo4(bark)}}
  const nl=Math.round(sp.leaves/(lod?8:1)/blobs.length),size=sp.ls*(lod?2.5:1);
  for(const b of blobs)for(let i=0;i<nl;i++){V.set(rg()-.5,rg()-.5,rg()-.5).normalize();const r=b[3]*(.5+.5*Math.pow(rg(),.45));O.set(b[0]+V.x*r,b[1]+V.y*r*.8,b[2]+V.z*r);
    const go=new THREE.Vector3(O.x,(O.y-cy)*1.2,O.z).normalize().multiplyScalar(.55).addScaledVector(V,.6).normalize(),depth=clamp(r/b[3],0,1),sh=lerp(.34,1.12,smooth(.25+.5*go.y+.35*depth))*lerp(.6,1,depth),tv=.88+rg()*.24;
    leaf4(lf,O,go,size*(.8+rg()*.45),rg,[sh*tv*sp.tint[0],sh*tv*sp.tint[1],sh*sp.tint[2]],sp.lw||.3)}
  return{bark:geo4(bark),leaf:geo4(lf),h:top,r:rad,tris:(bark.ix.length+lf.ix.length)/3}}
// a pine: straight trunk, rings of drooping boughs, each bough carrying flat sprays of needles
function pine4(sp,lod){const rg=mkRng(sp.seed),bark=GB4(),lf=GB4(),H=sp.th,tr=[];for(let i=0;i<=(lod?2:6);i++){const t=i/(lod?2:6);tr.push([0,t*H,0,sp.tr*(1-.9*t)+.03])}tube4(bark,tr,lod?5:9,2);
  const V=new THREE.Vector3(),spray=(c,dir,len,wid,droop,sh)=>{const k=lf.p.length/3,sx=-dir.z,sz=dir.x,tx=c.x+dir.x*len,ty=c.y-droop,tz=c.z+dir.z*len,wd=.1+rg()*.9,u0=rg()*.7,v0=rg()*.7;
    lf.p.push(c.x,c.y,c.z, c.x+dir.x*len*.45+sx*wid,c.y-droop*.3,c.z+dir.z*len*.45+sz*wid, tx,ty,tz, c.x+dir.x*len*.45-sx*wid,c.y-droop*.3,c.z+dir.z*len*.45-sz*wid);
    for(let q=0;q<4;q++){lf.n.push(dir.x*.5,.8,dir.z*.5);lf.c.push(sh*sp.tint[0],sh*sp.tint[1],sh*sp.tint[2]);lf.w.push(wd)}lf.u.push(u0,v0,u0+.1,v0+.05,u0+.14,v0+.14,u0+.05,v0+.1);lf.ix.push(k,k+1,k+2,k,k+2,k+3)};
  if(lod===2){for(let w=0;w<5;w++){const t=.22+.78*w/5,g=new THREE.ConeGeometry((1-t)*sp.bl+.5,H*.24,6),q=g.toNonIndexed().attributes.position,k=bark.p.length/3;for(let i=0;i<q.count;i++){bark.p.push(q.getX(i),q.getY(i)+t*H+H*.06,q.getZ(i));bark.n.push(0,1,0);bark.u.push(0,0);bark.c.push(1,1,1);bark.w.push(0);bark.ix.push(k+i)}}return{sh:geo4(bark)}}
  const NW=sp.nw,D=new THREE.Vector3();for(let w=0;w<NW;w++){const t=.2+.8*w/NW,y=t*H,L=sp.bl*(1-t)*(.85+rg()*.3)+.4,nb=lod?5:(w<NW*.6?7:6);
    for(let b=0;b<nb;b++){const an=b/nb*PI*2+w*1.3+rg()*.4;V.set(Math.sin(an),0,Math.cos(an));const droop=L*(.3+.25*(1-t)),st=lod?2:Math.max(3,Math.round(L*3.2)),sh0=lerp(.5,1.1,t);
      if(!lod&&L>1.1)tube4(bark,[[0,y,0,.05],[V.x*L*.35,y-droop*.12,V.z*L*.35,.03],[V.x*L*.7,y-droop*.5,V.z*L*.7,.012]],3,1);
      for(let s=0;s<st;s++){const f=(s+.35)/st,c=new THREE.Vector3(V.x*L*f,y-droop*f*f,V.z*L*f),sh=sh0*lerp(.45,1.1,f)*(.88+rg()*.24),tw=(lod?.9:.5)*(1-.4*f)*(L>1.2?1:.8);
        if(lod){spray(c,V,L/st*1.6,L*.5+.25,droop*.5,sh);continue}
        for(const [da,ln,dr] of[[.95,1,.16],[-.95,1,.16],[.4,1.15,.1],[-.4,1.15,.1],[0,1.3,.05]]){const a1=an+da+(rg()-.5)*.3;spray(c,D.set(Math.sin(a1),0,Math.cos(a1)),tw*ln*(.85+rg()*.3),.085,dr+rg()*.1,sh*(.9+.2*rg()))}}}}
  spray(new THREE.Vector3(0,H-.5,0),new THREE.Vector3(.01,0,.01),.2,.3,-1.2,1.1);
  return{bark:geo4(bark),leaf:geo4(lf),h:H+.6,r:sp.bl+.5,tris:(bark.ix.length+lf.ix.length)/3}}
// a clump of grass blades standing in a 60 cm circle. lod 0: 14 blades of 5 triangles; 1: 14 single triangles; 2: 6 wider ones
function tuft4(lod,seed){const rg=mkRng(seed),p=[],n=[],c=[],ix=[],nb=lod===2?6:14;
  for(let b=0;b<nb;b++){const a=rg()*6.3,r=Math.sqrt(rg())*.3,bx=Math.cos(a)*r,bz=Math.sin(a)*r,ya=rg()*6.3,cx=Math.cos(ya),sx=Math.sin(ya),h=.6+rg()*.55,w=(lod===2?.085:lod?.06:.034)*(.8+rg()*.5),lean=.1+rg()*.32,k=p.length/3,sh=.85+rg()*.3;
    const P=(lx,y,lz)=>p.push(bx+lx*cx+lz*sx,y,bz-lx*sx+lz*cx),col=t=>c.push(lerp(.3,1.25,t)*sh,lerp(.4,1.2,t)*sh,lerp(.22,.7,t)),nn=t=>n.push(sx*.3*t,lerp(.86,.98,t),cx*.3*t);
    if(lod){P(-w,0,0);P(w,0,0);P(0,h,lean*h);col(0);col(0);col(1);nn(0);nn(0);nn(1);ix.push(k,k+1,k+2)}
    else{for(const [t,ww] of[[0,1],[.4,.82],[.75,.5]]){P(-w*ww,t*h,lean*h*t*t);P(w*ww,t*h,lean*h*t*t);col(t);col(t);nn(t);nn(t)}P(0,h,lean*h);col(1);nn(1);ix.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4,k+3,k+5,k+4,k+4,k+5,k+6)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(ix);return g}
function fern4(){const rg=mkRng(77),B=GB4(),nf=9;for(let f=0;f<nf;f++){const an=f/nf*PI*2+rg()*.5,L=.75+rg()*.4,cx=Math.sin(an),cz=Math.cos(an),sx=cz,sz=-cx,N=9;
    for(let i=0;i<N;i++){const t=i/N,t1=(i+1)/N,P=q=>[cx*L*q,.1+L*.75*Math.sin(q*2.2)*(.5+.3*q)+.05,cz*L*q],a=P(t),b=P(t1),w=.2*Math.sin(Math.min(1,t*1.4+.12)*PI)*(1-t*.3)+.03,k=B.p.length/3,sh=lerp(.55,1.15,t);
      B.p.push(a[0],a[1],a[2], b[0],b[1],b[2], (a[0]+b[0])/2+sx*w,(a[1]+b[1])/2-.03,(a[2]+b[2])/2+sz*w, (a[0]+b[0])/2-sx*w,(a[1]+b[1])/2-.03,(a[2]+b[2])/2-sz*w);
      for(let q=0;q<4;q++){B.n.push(cx*.25,.95,cz*.25);B.c.push(sh*.17,sh*.33,sh*.1);B.w.push(.2+t*.8);B.u.push(rg(),rg())}B.ix.push(k,k+1,k+2,k,k+3,k+1)}}return geo4(B)}
// ---- instanced scatter with level-of-detail: every frame each item goes into the nearest-fitting version (or the far-picture list, or nowhere)
class Scat{constructor(o){Object.assign(this,o);this.it=[];this.cnt=[]}
  add(x,y,z,s,rot=0,tint=1,sy=s,tilt=0){this.it.push([x,y,z,s,rot,tint,sy,tilt])}
  done(G){const n=this.n=this.it.length,M=this.M=new Float32Array(n*16),m=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler();this.X=new Float32Array(n*6);
    this.it.forEach((t,i)=>{m.compose(new THREE.Vector3(t[0],t[1],t[2]),q.setFromEuler(e.set(t[7]*Math.sin(t[4]*7),t[4],t[7]*Math.cos(t[4]*5))),new THREE.Vector3(t[3],t[6],t[3]));M.set(m.elements,i*16);this.X.set([t[0],t[1]+this.cy*t[6],t[2],this.r*Math.max(t[3],t[6]),t[4],t[5]],i*6)});
    const mk_=(geos,mats,cap,cast)=>{const im=new THREE.BufferAttribute(new Float32Array(cap*16),16);im.setUsage(THREE.DynamicDrawUsage);let ic=null;if(this.col){ic=new THREE.BufferAttribute(new Float32Array(cap*3),3);ic.setUsage(THREE.DynamicDrawUsage)}
      return geos.map((g,k)=>{const o=new THREE.InstancedMesh(g,mats[k],cap);o.instanceMatrix=im;if(ic)o.instanceColor=ic;o.frustumCulled=false;o.receiveShadow=!cast;o.castShadow=!!cast;o.count=0;if(cast){o.visible=false;Z4.prox.push(o)}o.userData.lod=true;G.add(o);return o})};
    this.L=this.lods.map(l=>({d:l.d,cap:Math.min(n,l.cap||n),ms:mk_(l.geo,l.mat,Math.min(n,l.cap||n)),tris:l.geo.reduce((s,g)=>s+tris(g),0)}));
    this.S=(this.sh||[]).map(l=>({d:l.d,cap:Math.min(n,l.cap||n),ms:mk_([l.geo],[Z4.depthM],Math.min(n,l.cap||n),true),tris:tris(l.geo)}));
    this.held=n*(this.L[0]?this.L[0].tris:0);Z4.cls.push(this);return this}
  run(cx,cy,cz,pl,mode,k){const X=this.X,M=this.M,L=this.L,nl=L.length,cnt=this.cnt;for(let l=0;l<nl;l++)cnt[l]=0;const far=mode===3,low=mode===1||mode===2,D=[];for(let l=0;l<nl;l++)D[l]=(L[l].d*(l===0?k:1+(k-1)*.45))**2;if(low&&nl>1)D[0]=0;if(low&&this.small||far&&!this.imp){for(const l of L)for(const m of l.ms){m.count=0;m.visible=false}return 0}
    const I=this.imp?Z4.imp:null,ty=this.type,dmax=nl?D[nl-1]:0;
    for(let i=0,o=0;i<this.n;i++,o+=6){const x=X[o],y=X[o+1],z=X[o+2],r=X[o+3],dx=x-cx,dz=z-cz,dy=y-cy,d2=dx*dx+dz*dz+dy*dy;if(!I&&d2>dmax)continue;
      if(pl){let vis=true;for(let p=0;p<6;p++){const q=pl[p];if(q.normal.x*x+q.normal.y*y+q.normal.z*z+q.constant<-r){vis=false;break}}if(!vis)continue}
      let l=0;if(far)l=nl;else while(l<nl&&d2>D[l])l++;
      if(l<nl){const c=cnt[l];if(c<L[l].cap){const ms=L[l].ms[0];ms.instanceMatrix.array.set(M.subarray(i*16,i*16+16),c*16);if(ms.instanceColor){const t=this.it[i][8];ms.instanceColor.array.set(t,c*3)}cnt[l]=c+1}}
      else if(I&&I.n<I.cap){const a=I.n*4;I.A[a]=x;I.A[a+1]=y-this.cy*this.it[i][6];I.A[a+2]=z;I.A[a+3]=this.it[i][3];I.B[a]=X[o+4];I.B[a+1]=ty;I.B[a+2]=X[o+5];I.n++}}
    let t=0;for(let l=0;l<nl;l++){for(const m of L[l].ms){m.count=cnt[l];m.visible=cnt[l]>0}if(cnt[l]){L[l].ms[0].instanceMatrix.needsUpdate=true;if(L[l].ms[0].instanceColor)L[l].ms[0].instanceColor.needsUpdate=true}t+=cnt[l]*L[l].tris}return t}
  // which of them can throw a shadow into the shadow picture this frame
  shadow(c,R,ax,ay,px,pz){const S=this.S;if(!S.length)return 0;const X=this.X,M=this.M,n=[0,0];for(let i=0,o=0;i<this.n;i++,o+=6){const dx=X[o]-c.x,dy=X[o+1]-c.y,dz=X[o+2]-c.z,r=X[o+3];if(Math.abs(dx*ax.x+dy*ax.y+dz*ax.z)>R+r||Math.abs(dx*ay.x+dy*ay.y+dz*ay.z)>R+r)continue;
      const d=Math.hypot(X[o]-px,X[o+2]-pz),l=S.length>1&&d>S[0].d?1:0;if(n[l]<S[l].cap){S[l].ms[0].instanceMatrix.array.set(M.subarray(i*16,i*16+16),n[l]*16);n[l]++}}
    let t=0;S.forEach((s,l)=>{s.ms[0].count=n[l];s.ms[0].instanceMatrix.needsUpdate=true;t+=n[l]*s.tris});return t}}
// ---- far-tree pictures: each kind of tree is photographed from 8 sides when the game loads (its colours and which way each bit of it faces);
// far away, one flat card per tree shows the photo for your side of it, lit by the same sun. Zone 1's billboard windmill, grown up.
function impostors4(kinds){const TW=192,TH=256,W=TW*8,H=TH*4,mkRT=()=>{const r=new THREE.WebGLRenderTarget(W,H,{minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:true});r.texture.anisotropy=4;return r},rA=mkRT(),rN=mkRT();
  const sc=new THREE.Scene(),cam=new THREE.OrthographicCamera(-1,1,1,-1,.1,100),dim=[];
  const mA=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{map:{value:null}},vertexShader:'attribute vec3 color;varying vec2 vU;varying vec3 vC;void main(){vU=uv;vC=color;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform sampler2D map;varying vec2 vU;varying vec3 vC;void main(){vec3 c=texture2D(map,vU).rgb;c=pow(c,vec3(2.2))*vC;gl_FragColor=vec4(pow(c,vec3(.4545)),1.);}'}),
   mN=new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexShader:'varying vec3 vN;void main(){vN=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 vN;void main(){gl_FragColor=vec4(normalize(vN)*.5+.5,1.);}'});
  const oc=new THREE.Color(),oa=renderer.getClearAlpha();renderer.getClearColor(oc);const au=renderer.autoClear;renderer.autoClear=false;
  for(const [rt,cc] of[[rA,0x35561f],[rN,0x80ff80]]){renderer.setRenderTarget(rt);renderer.setClearColor(cc,0);rt.viewport.set(0,0,W,H);rt.scissorTest=false;renderer.clear()}
  kinds.forEach((kd,t)=>{const hw=kd.r*1.04,hh=kd.h*.52;dim.push(new THREE.Vector4(hw,hh,kd.h*.5,0));cam.left=-hw;cam.right=hw;cam.top=hh;cam.bottom=-hh;cam.updateProjectionMatrix();
    const a=new THREE.Mesh(kd.bark,mA.clone()),b=new THREE.Mesh(kd.leaf,mA.clone());a.material.uniforms.map.value=kd.barkT;b.material.uniforms.map.value=kd.leafT;sc.add(a,b);
    for(let k=0;k<8;k++){const an=k*PI/4;cam.position.set(Math.sin(an)*40,kd.h*.5,Math.cos(an)*40);cam.lookAt(0,kd.h*.5,0);cam.updateMatrixWorld();
      for(const [rt,ov] of[[rA,null],[rN,mN]]){rt.viewport.set(k*TW,t*TH,TW,TH);rt.scissor.set(k*TW,t*TH,TW,TH);rt.scissorTest=true;sc.overrideMaterial=ov;renderer.setRenderTarget(rt);renderer.clearDepth();renderer.render(sc,cam)}}
    sc.remove(a,b)});
  for(const rt of[rA,rN]){rt.scissorTest=false;rt.viewport.set(0,0,W,H)}renderer.setRenderTarget(null);renderer.setClearColor(oc,oa);renderer.autoClear=au;
  const cap=Z4.impCap,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,-1,1,0,1,1,0],3));g.setIndex([0,1,2,1,3,2]);
  const A=new Float32Array(cap*4),B=new Float32Array(cap*4),aA=new THREE.InstancedBufferAttribute(A,4),aB=new THREE.InstancedBufferAttribute(B,4);aA.setUsage(THREE.DynamicDrawUsage);aB.setUsage(THREE.DynamicDrawUsage);g.setAttribute('iA',aA);g.setAttribute('iB',aB);
  const mat=new THREE.ShaderMaterial({uniforms:z4uni({tA:{value:rA.texture},tN:{value:rN.texture},uDim:{value:dim}}),
    vertexShader:`attribute vec4 iA;attribute vec4 iB;uniform vec4 uDim[4];varying vec2 vU;varying vec3 vW;varying vec2 vR;
void main(){vec4 dm=uDim[int(iB.y+.5)];vec2 tc=cameraPosition.xz-iA.xz;float ph=atan(tc.x,tc.y),fr=mod(floor((ph-iB.x)/.7853982+.5),8.);
vec3 p=iA.xyz+vec3(cos(ph),0.,-sin(ph))*(position.x*dm.x*iA.w)+vec3(0.,(dm.z+position.y*dm.y)*iA.w,0.);
vU=vec2((fr+position.x*.5+.5)/8.,(floor(iB.y+.5)+position.y*.5+.5)/4.);vW=p;vR=vec2(iB.x,iB.z);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader:Z4GL+`uniform sampler2D tA;uniform sampler2D tN;varying vec2 vU;varying vec3 vW;varying vec2 vR;
void main(){vec4 a=texture2D(tA,vU);if(a.a<.5)discard;vec3 n=texture2D(tN,vU).xyz*2.-1.;float cr=cos(vR.x),sr=sin(vR.x);vec3 N=normalize(vec3(n.x*cr+n.z*sr,n.y,-n.x*sr+n.z*cr));
vec3 alb=s2l(a.rgb)*vR.y;float nl=dot(N,z4Sun);vec3 lit=alb*(z4SunC*(max(nl,0.)+.3*max(-nl,0.))+mix(z4Gnd,z4Amb,N.y*.5+.5));
gl_FragColor=vec4(z4out(lit,vW),uInv>.5?1./(1.+.125/gl_FragCoord.w):1.);}`});
  const mesh=new THREE.Mesh(g,mat);mesh.frustumCulled=false;mesh.userData.lod=true;g.instanceCount=0;
  return{mesh,A,B,aA,aB,n:0,cap,rA,rN,dim,flush(){g.instanceCount=this.n;aA.needsUpdate=aB.needsUpdate=true;mesh.visible=this.n>0}}}
