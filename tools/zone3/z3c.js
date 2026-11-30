
// one flower: a thin stem and five petals round a yellow middle (used lit in zone 4 and flat-painted in zone 3)
function flowerGeos(){const sg=new THREE.CylinderGeometry(.01,.016,1,3,1,true);sg.translate(0,.5,0);const hp=[],hc=[],hn=[],hi=[];
   for(let j=0;j<5;j++){const a=j/5*PI*2,q=(r,o,y)=>hp.push(Math.cos(a+o)*r,y,Math.sin(a+o)*r),b=hp.length/3;q(.012,0,1);q(.05,-.42,1.012);q(.085,0,1.03);q(.05,.42,1.012);for(let i=0;i<4;i++){hc.push(1,1,1);hn.push(0,1,0)}hi.push(b,b+2,b+1,b,b+3,b+2)}
   {const b=hp.length/3;hp.push(0,1.02,0);hc.push(1,.72,.08);hn.push(0,1,0);for(let j=0;j<5;j++){const a=j/5*PI*2+.6;hp.push(Math.cos(a)*.026,1.016,Math.sin(a)*.026);hc.push(1,.72,.08);hn.push(0,1,0)}for(let j=0;j<5;j++)hi.push(b,b+1+(j+1)%5,b+1+j)}
  const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(hp,3));hg.setAttribute('color',new THREE.Float32BufferAttribute(hc,3));hg.setAttribute('normal',new THREE.Float32BufferAttribute(hn,3));hg.setIndex(hi);
  return{sg,hg}}
// three flat blades of grass: two tones, no outline
function tuftGeo(){const tp=[],tcol=[],tn=[],ti=[];for(let b=0;b<3;b++){const a=b*2.1+.3,cx=Math.cos(a),cz=Math.sin(a),lean=.16,k=tp.length/3;
    tp.push(cx*.03-cz*.1,0,cz*.03+cx*.1, cx*.03+cz*.1,0,cz*.03-cx*.1, cx*lean,.36+b*.06,cz*lean);tcol.push(.62,.82,.5,.62,.82,.5,1.2,1.18,.72);tn.push(0,1,0,0,1,0,0,1,0);ti.push(k,k+1,k+2)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(tp,3));g.setAttribute('color',new THREE.Float32BufferAttribute(tcol,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(tn,3));g.setIndex(ti);return g}
const SEAG=[[-39.6,9],[-8,8.4],[-5.2,14],[-5.6,30],[-8.6,35.4],[-20,35.2],[-34,36.6],[-39.8,33]];   // the sea of grass
const PET3=[[1,.86,.2],[1,1,1],[1,.6,.72],[.55,.7,1],[1,.72,.3]];
function inSeaG(x,z){const s=z3.seag;return x>-41&&x<-4&&inPoly(s.p,x,z)&&Math.hypot(x-s.ring.x,z-s.ring.z)>s.ring.r+.3&&!z3.path.some(q=>Math.hypot(q[0]-x,q[1]-z)<2.3)}

/* scenery laid flat or scattered: hard-edged drop shadows, painted patches, swaying tufts and little bunches of flowers */
function celDecor3(G,GL,MT,SH,nearPath,RING){
  const M=new THREE.Matrix4(),Qt=new THREE.Quaternion(),E=new THREE.Euler(),V=new THREE.Vector3(),SV=new THREE.Vector3(),C=new THREE.Color(),dr=mkRng(2024),D=(a,b)=>a+dr()*(b-a);
  z3.seag={p:shape3(SEAG,2,.35),ring:RING};
  const flat=new THREE.CircleGeometry(1,14);flat.rotateX(-PI/2);const ALL=[-66,-2,zv(117),66,14,zv(-8)];
  // hard-edged drop shadows: one flat dark disc per object
  {const sm=new THREE.InstancedMesh(flat,new THREE.MeshBasicMaterial({color:0x16264a,transparent:true,opacity:.3,depthFunc:THREE.LessDepth,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}),SH.length);
   SH.forEach(([x,y,z,rx,rz],i)=>{M.compose(V.set(x,y+.035,z),Qt.identity(),SV.set(rx,1,rz));sm.setMatrixAt(i,M)});sm.renderOrder=-1;G.add(cull(sm,ALL))}
  const AREAS=[['south lawn',-46,15.5,0,43,0],['north green',-47,19,54,80,0],['terrace',-45.4,49.6,68,105.4,7.2],['lagoon islet',-27,-19.5,43.5,50.6,.3],['lighthouse rock',36,47.6,25,37.8,1.3]];
  const ok=(x,z,y,r)=>{const t=grassAt(x,z);if(t===null||Math.abs(t-y)>.01||solidAt3(x,y+.5,z))return false;for(const k of L3.keep)if(Math.hypot(x-k[0],z-k[1])<k[2]+r)return false;return true};
  const edge=(x,z,y,r)=>[[r,0],[-r,0],[0,r],[0,-r]].every(([a,b])=>grassAt(x+a,z+b)===y);
  // painted patches: irregular blobs of lighter and darker green laid flat on the grass
  {const bc=mk(128,128),g=bc.getContext('2d');g.fillStyle='#fff';for(let i=0;i<9;i++){const a=i/9*6.28,r=D(14,30);g.beginPath();g.ellipse(64+Math.cos(a)*r,64+Math.sin(a)*r,D(20,30),D(16,26),a,0,7);g.fill()}
   const bt=new THREE.CanvasTexture(bc),pg=new THREE.PlaneGeometry(1,1);pg.rotateX(-PI/2);
   const NP=230,pm=new THREE.InstancedMesh(pg,painted(new THREE.MeshBasicMaterial({map:bt,alphaTest:.5,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})),NP);let n=0,tries=0;
   while(n<NP&&tries++<6000){const A=AREAS[tries%5<2?0:tries%5<3?1:tries%5<4?2:3+(tries%2)],x=D(A[1],A[2]),z=zv(D(A[3],A[4])),s2=D(2.2,5.6),y=A[5],sea=inSeaG(x,z);if(!ok(x,z,y,0)||!edge(x,z,y,s2*.52))continue;const lt=dr()<.45&&!sea;
     M.compose(V.set(x,y+.016+n*.00012,z),Qt.setFromEuler(E.set(0,D(0,6),0)),SV.set(s2,1,s2*D(.6,1)));pm.setMatrixAt(n,M);pm.setColorAt(n,(lt?C.setRGB(.52,.8,.33):C.setRGB(.25,.55,.22)).convertSRGBToLinear());n++}
   pm.count=n;G.add(cull(pm,ALL))}
  // tufts and flowers, one batch per piece of land so that far-off ones can be switched off
  const tg=tuftGeo(),tm=toon(0x7ccb48,null,{rim:0,wind:'position.y*position.y*.7',vc:true});tm.side=THREE.DoubleSide;
  const {sg,hg}=flowerGeos(),wk='position.y*position.y*.7',stM=toon(0x3f9a3a,null,{rim:0,wind:wk}),hdM=toon(0xffffff,null,{rim:0,wind:wk,vc:true});hdM.side=THREE.DoubleSide;
  z3.flowerGeo={sg,hg,tg,stM,hdM,tm};
  for(const [nm,x0,x1,v0,v1,y] of AREAS){const area=(x1-x0)*(v1-v0),box=[x0,y,zv(v1),x1,y+1.2,zv(v0)],NT=Math.round(clamp(area*.36,24,620)),NF=Math.round(clamp(area*.085,12,170));
    const tu=new THREE.InstancedMesh(tg,tm,NT);let k=0,tries=0;
    while(k<NT&&tries++<NT*12){const x=D(x0,x1),z=zv(D(v0,v1));if(!ok(x,z,y,.1)||nearPath(x,z,1.5)||inSeaG(x,z))continue;const sc=D(.75,1.25);M.compose(V.set(x,y,z),Qt.setFromEuler(E.set(0,D(0,6),0)),SV.set(sc,sc*D(.8,1.25),sc));tu.setMatrixAt(k++,M)}
    const GA=y>7?G:GL;tu.count=k;GA.add(cull(tu,box,null,{far:70}));
    const st=new THREE.InstancedMesh(sg,stM,NF),hd=new THREE.InstancedMesh(hg,hdM,NF);let n=0;tries=0;
    while(n<NF-8&&tries++<NF*8){const cx=D(x0,x1),cz=zv(D(v0,v1));if(!ok(cx,cz,y,.9)||nearPath(cx,cz,2)||inSeaG(cx,cz))continue;const pc=PET3[Math.floor(dr()*4)],nf=4+Math.floor(dr()*5);
      for(let f=0;f<nf&&n<NF;f++){const a=dr()*6.3,r=.2+dr()*.8,x=cx+Math.cos(a)*r,z=cz+Math.sin(a)*r;if(grassAt(x,z)!==y)continue;const sc=D(1.9,2.8);
        M.compose(V.set(x,y,z),Qt.setFromEuler(E.set(D(-.2,.2),dr()*6.3,D(-.2,.2))),SV.set(sc,D(.22,.36),sc));st.setMatrixAt(n,M);hd.setMatrixAt(n,M);hd.setColorAt(n,C.setRGB(pc[0],pc[1],pc[2]).convertSRGBToLinear());n++}}
    st.count=hd.count=n;GA.add(cull(st,box,null,{far:70}),cull(hd,box,null,{far:70}))}
}

/* The sky, Wind Waker's way: nothing up there is lit or far away. A dome painted in bands with a brushy edge,
   a drawn sun whose rays turn, his cloud pictures flattened to three tones, his hills and mountains as hazy cut-outs on the horizon. */
let celSky=null;
const SUNV3=(()=>{const az=1.32,el=.2;return new THREE.Vector3(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el))})();   // where the drawn sun hangs: low over the sea, east-north-east
function buildSky3(){
  celSky=new THREE.Group();celSky.visible=false;scene.add(celSky);const Rr=860,dr=mkRng(606);
  // brush picture: sideways streaks, for the ragged edges of the bands
  const bc=mk(256,64),bg=bc.getContext('2d');bg.fillStyle='#808080';bg.fillRect(0,0,256,64);for(let k=0;k<260;k++){const y=dr()*64,x=dr()*256,l=20+dr()*90,v=Math.round(40+dr()*175);bg.strokeStyle=`rgb(${v},${v},${v})`;bg.lineWidth=.8+dr()*2.4;for(const ox of[-256,0,256]){bg.beginPath();bg.moveTo(x+ox,y);bg.lineTo(x+ox+l,y+dr()*2-1);bg.stroke()}}
  const bt=new THREE.CanvasTexture(bc);bt.wrapS=bt.wrapT=THREE.RepeatWrapping;bt.generateMipmaps=false;bt.minFilter=THREE.LinearFilter;
  const dome=new THREE.Mesh(new THREE.SphereGeometry(Rr,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{uB:{value:bt},uSun:{value:SUNV3},uHor:CEL.fogC},
    vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D uB;uniform vec3 uSun;uniform vec3 uHor;varying vec3 vP;
void main(){vec3 d=normalize(vP);float h=d.y,az=atan(d.x,d.z)/6.2832;
float br=texture2D(uB,vec2(az*5.,h*1.6)).r-.5;
float t=clamp(h*1.25+br*.07,0.,1.),q=floor(t*11.+.5)/11.;t=mix(t,q,.7);            // bands, with a brushed edge
vec3 col=mix(uHor,vec3(.47,.79,.98),smoothstep(0.,.13,t));col=mix(col,vec3(.2,.56,.95),smoothstep(.1,.42,t));col=mix(col,vec3(.1,.36,.86),smoothstep(.38,.95,t));
float s=max(dot(d,uSun),0.);col+=vec3(1.,.86,.5)*(pow(s,10.)*.16+pow(s,70.)*.14);
if(h<0.)col=uHor;
gl_FragColor=vec4(col,.45);}`}));dome.renderOrder=-9;celSky.add(dome);z3.dome=dome;
  const at=(az,el,r)=>new THREE.Vector3(Math.sin(az)*Math.cos(el)*r,Math.sin(el)*r,-Math.cos(az)*Math.cos(el)*r),dummy=new THREE.Object3D();
  // flat cards hung on the inside of the dome; all the cards that share a picture are one mesh
  const card=(az,el,w,h,r,rz=0)=>{dummy.position.copy(at(az,el,r));dummy.rotation.set(0,0,0);dummy.lookAt(0,dummy.position.y*.6,0);dummy.rotateZ(rz);dummy.updateMatrix();return[new THREE.PlaneGeometry(w,h),dummy.matrix.clone()]};
  const sheet=(tx,parts,ro,par,o={})=>{const m=new THREE.Mesh(merge3(parts),new THREE.MeshBasicMaterial(Object.assign({map:tx,alphaTest:.5,fog:false,depthWrite:false,depthTest:false},o)));m.renderOrder=ro;m.frustumCulled=false;par.add(m);return m};
  // far mountains and far islands: his pictures, flattened and hazed toward the horizon colour
  const hz=(src,dst,lv,k,tint)=>{const c=IMG[src],sm=mk(c.width>>1,c.height>>1);sm.getContext('2d').drawImage(c,0,0,sm.width,sm.height);IMG[dst+'_s']=sm;posterA(dst+'_s',dst,lv,(r,g,b)=>[lerp(r,tint[0],k),lerp(g,tint[1],k),lerp(b,tint[2],k)]);delete IMG[dst+'_s'];const t=new THREE.CanvasTexture(IMG[dst]);t.encoding=THREE.sRGBEncoding;return t};
  sheet(hz('far_mountains','cel_mount',4,.5,[176,204,238]),[0,1,2,3,4].map(k=>card(PI-.14+k*.62,.045,560,170,Rr*.97)),-7,celSky);
  sheet(hz('near_hills','cel_isle',3,.62,[150,196,236]),[[.95,250,84],[1.75,330,100],[2.35,210,70],[.2,190,66]].map(([az,w,h])=>card(az,.012,w,h,Rr*.955)),-6,celSky);
  // the sun: a white-gold disc, two rings of rays turning opposite ways, and a soft glow
  {const S=new THREE.Group();S.position.copy(at(1.32,.2,Rr*.94));S.lookAt(0,0,0);celSky.add(S);z3.sun=S;
   const gc=mk(128,128),g=gc.getContext('2d'),gr=g.createRadialGradient(64,64,4,64,64,64);gr.addColorStop(0,'rgba(255,240,170,.5)');gr.addColorStop(.35,'rgba(255,226,140,.2)');gr.addColorStop(1,'rgba(255,220,130,0)');g.fillStyle=gr;g.fillRect(0,0,128,128);
   const glow=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(gc),transparent:true,blending:THREE.AdditiveBlending,fog:false,depthWrite:false}));glow.renderOrder=-5;S.add(glow);
   const rays=(n,r0,r1,w,col)=>{const p=[],ix=[];for(let k=0;k<n;k++){const a=k/n*PI*2,b=p.length/3;p.push(Math.cos(a-w)*r0,Math.sin(a-w)*r0,0,Math.cos(a+w)*r0,Math.sin(a+w)*r0,0,Math.cos(a)*r1,Math.sin(a)*r1,0);ix.push(b,b+1,b+2)}
     const gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.Float32BufferAttribute(p,3));gg.setIndex(ix);const m=new THREE.Mesh(gg,new THREE.MeshBasicMaterial({color:lin(col),fog:false,depthWrite:false,depthTest:false,side:THREE.DoubleSide}));m.renderOrder=-4;S.add(m);return m};
   z3.rayA=rays(12,46,96,.115,0xffd84a);z3.rayB=rays(12,44,70,.1,0xffbe2e);z3.rayB.rotation.z=PI/12;
   const disc=new THREE.Mesh(new THREE.CircleGeometry(40,40),new THREE.MeshBasicMaterial({color:lin(0xfff4c2),fog:false,depthWrite:false,depthTest:false}));disc.renderOrder=-3;S.add(disc);
   const rim=new THREE.Mesh(new THREE.RingGeometry(40,43.5,40),new THREE.MeshBasicMaterial({color:lin(0xffb92a),fog:false,depthWrite:false,depthTest:false}));rim.renderOrder=-3;S.add(rim)}
  // clouds: his two cloud pictures in three flat tones. A slow ring of big ones along the horizon, a faster ring of small ones above.
  posterA('cloud_1','cel_cloud1',3,(r,g,b)=>[r*.5+128,g*.45+142,b*.3+180]);posterA('cloud_2','cel_cloud2',3,(r,g,b)=>[r*.5+128,g*.45+142,b*.3+180]);
  const ct=[1,2].map(k=>{const t=new THREE.CanvasTexture(IMG['cel_cloud'+k]);t.encoding=THREE.sRGBEncoding;return t}),ca=[asp('cel_cloud1'),asp('cel_cloud2')];
  z3.cl1=new THREE.Group();z3.cl2=new THREE.Group();celSky.add(z3.cl1,z3.cl2);
  {const A=[[],[]],B=[[],[]];
   for(let k=0;k<13;k++){const i=k%2,w=170+dr()*150;A[i].push(card(k/13*PI*2+dr()*.3,.055+dr()*.07,w,w/ca[i],Rr*.9))}
   for(let k=0;k<9;k++){const i=(k+1)%2,w=70+dr()*60;B[i].push(card(k/9*PI*2+dr()*.5,.2+dr()*.2,w,w/ca[i],Rr*.86))}
   for(const i of[0,1]){sheet(ct[i],A[i],-2,z3.cl1);sheet(ct[i],B[i],-2,z3.cl2)}}
  // a few long dry-brush strokes high up (ink-wash style)
  {const sc=mk(512,64),g=sc.getContext('2d');for(let k=0;k<70;k++){const y=10+dr()*44,x0=dr()*120,x1=512-dr()*120,a=.25+dr()*.6;g.strokeStyle=`rgba(255,255,255,${a})`;g.lineWidth=.8+dr()*2.6;g.beginPath();g.moveTo(x0,y);for(let x=x0;x<x1;x+=40)g.lineTo(x+40,y+Math.sin(x*.02+k)*3);g.stroke()}
   const P6=[];for(let k=0;k<6;k++)P6.push(card(k*1.05+dr()*.5,.3+dr()*.3,300+dr()*160,34+dr()*14,Rr*.92,(dr()-.5)*.25));
   sheet(new THREE.CanvasTexture(sc),P6,-8,celSky,{alphaTest:0,transparent:true,opacity:.5,depthTest:true})}
}

/* effects that live only in zone 3 */
const FX3={puffs:[],bat:null,bloom:null,sw:[],smokeT:0,stepD:0,last:[0,0],trailT:0,wadeT:0,inWater:false,glide:0,face:null,tip:{face:0,bloom:0,wind:0,quiet:0},wasG:true};
function buildFx3(G,GL){
  /* --- the sea of grass: over eight thousand blades in a dozen meshes. Each blade knows where its root is; the shader leans it with the wind and away from Pip. --- */
  {const t=tones3('tex_cel_grass'),dk=t[0],lt=t[t.length-1],dr=mkRng(8080),CH={},NB=8400;let nb=0,tries=0;
   while(nb<NB&&tries++<NB*5){const x=-41+dr()*37,v=7+dr()*31,z=zv(v);if(!inSeaG(x,z))continue;const cl=2+((dr()*3)|0),lush=.8+.5*vnoise(x*.2+1,z*.2+5),tint=.88+dr()*.24;
     const key=Math.floor((x+45)/10)+'_'+Math.floor(v/10),c=CH[key]||(CH[key]={p:[],r:[],c:[],i:[]});
     for(let b=0;b<cl;b++){const a=dr()*6.3,rx=x+(dr()-.5)*.34,rz=z+(dr()-.5)*.34,w=.05+dr()*.035,h=(.74+dr()*.5)*lush,le=h*(.1+dr()*.22),sx=Math.cos(a),sz=Math.sin(a),fx=-sz,fz=sx,k=c.p.length/3;
       c.p.push(rx-sx*w,0,rz-sz*w, rx+sx*w,0,rz+sz*w, rx-sx*w*.7+fx*le*.25,h*.5,rz-sz*w*.7+fz*le*.25, rx+sx*w*.7+fx*le*.25,h*.5,rz+sz*w*.7+fz*le*.25, rx+fx*le,h,rz+fz*le);
       const cr=tint*(.94+dr()*.12),cb=tint*(.86+dr()*.2);for(let q=0;q<5;q++){c.r.push(rx,h,rz);c.c.push(cr,tint,cb)}c.i.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4);nb++}}
   const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:celU({uPip:CEL.pip,uTrail:CEL.trail,uTip:{value:new THREE.Vector3(lt[0]/255*1.02,lt[1]/255*1.04,lt[2]/255*.9)},uBase:{value:new THREE.Vector3(dk[0]/255*.74,dk[1]/255*.8,dk[2]/255*.82)}}),
     vertexShader:`attribute vec3 aRoot;attribute vec3 color;uniform float uT;uniform vec4 uPip;uniform vec4 uTrail[3];varying vec3 vC;varying float vD;varying float vH;
void main(){vec3 p=position;float h=p.y,k=h*h;vec2 r=aRoot.xz;
float g=sin(dot(r,vec2(.21,.13))-uT*1.4)*.6+sin(dot(r,vec2(-.37,.52))+uT*2.1)*.28+sin(r.x*1.9+r.y*2.3+uT*3.7)*.1;
p.xz+=vec2(.85,.4)*(g+.35)*k*.2;
vec2 d=r-uPip.xy;float l=length(d),push=(1.-smoothstep(.3,1.7,l))*uPip.w;vec2 dir=d/max(l,.001);
for(int i=0;i<3;i++){vec2 e=r-uTrail[i].xy;float le=length(e),q=(1.-smoothstep(.2,1.35,le))*uTrail[i].z;if(q>push){push=q;dir=e/max(le,.001);}}
p.xz+=dir*push*k*.85;p.y-=push*h*.6;
vC=color;vH=h/aRoot.y;vec4 mv=modelViewMatrix*vec4(p,1.);vD=-mv.z;gl_Position=projectionMatrix*mv;}`,
     fragmentShader:`uniform vec3 uTip;uniform vec3 uBase;varying vec3 vC;varying float vD;varying float vH;
${CELP}
void main(){vec3 c=mix(uBase,uTip,step(.34,vH));c=mix(c,uTip*1.1+.03,step(.82,vH));gl_FragColor=vec4(c*vC,1.);
${CELT}}`});
   z3.grass=[];for(const k in CH){const c=CH[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(c.p,3));g.setAttribute('aRoot',new THREE.Float32BufferAttribute(c.r,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c.c,3));g.setIndex(c.i);
     g.computeBoundingSphere();g.boundingSphere.radius+=1.2;const me=new THREE.Mesh(g,m);GL.add(me);z3.grass.push(me)}
   z3.blades=nb}
  /* --- flowers and tufts that spring up in Pip's footsteps (Okami): a pool of 120 that is used round and round --- */
  {const F=z3.flowerGeo,N=120,st=new THREE.InstancedMesh(F.sg,F.stM,N),hd=new THREE.InstancedMesh(F.hg,F.hdM,N),tu=new THREE.InstancedMesh(F.tg,F.tm,N),Z0=new THREE.Matrix4().makeScale(0,0,0),C=new THREE.Color();
   for(let i=0;i<N;i++){st.setMatrixAt(i,Z0);hd.setMatrixAt(i,Z0);tu.setMatrixAt(i,Z0);hd.setColorAt(i,C.setRGB(1,1,1))}
   for(const m of[st,hd,tu]){m.userData.lod=true;G.add(m)}
   FX3.bloom={N,st,hd,tu,k:0,kt:0,fl:Array.from({length:N},()=>({t:-1})),tf:Array.from({length:N},()=>({t:-1}))}}
  /* --- puffs: smoke, dust and splashes are flat drawings (his poof, dust and splash pictures, flattened and inked) that grow, drift and pop --- */
  {const A=mk(256,128),g=A.getContext('2d'),tmp=mk(64,64),tg=tmp.getContext('2d');
   const cell=(k,draw)=>{const x=(k%4)*64,y=Math.floor(k/4)*64;tg.clearRect(0,0,64,64);draw(tg);const ink=mk(64,64),ig=ink.getContext('2d');ig.drawImage(tmp,0,0);ig.globalCompositeOperation='source-in';ig.fillStyle='#231a16';ig.fillRect(0,0,64,64);
     for(let a=0;a<8;a++)g.drawImage(ink,x+Math.cos(a*.785)*2.2,y+Math.sin(a*.785)*2.2);g.drawImage(tmp,x,y)};
   const pic=(n,pad=7)=>q=>{const c=IMG[n],s=Math.min((64-pad*2)/c.width,(64-pad*2)/c.height);q.drawImage(c,32-c.width*s/2,32-c.height*s/2,c.width*s,c.height*s)};
   posterA('poof_1','cel_poof1',3,(r,g,b)=>[r*.3+180,g*.3+182,b*.25+196]);posterA('poof_2','cel_poof2',3,(r,g,b)=>[r*.3+180,g*.3+182,b*.25+196]);posterA('dust_2','cel_dust',3,(r,g,b)=>[r*.45+140,g*.45+136,b*.45+122]);posterA('splash_1','cel_splash',3);
   cell(0,pic('cel_poof1'));cell(1,pic('cel_poof2'));cell(2,pic('cel_dust'));cell(3,pic('cel_splash',5));
   cell(4,q=>{q.fillStyle='#fff7c0';q.beginPath();for(let i=0;i<16;i++){const a=i/16*6.283,r=i%2?10:24;q.lineTo(32+Math.cos(a)*r,32+Math.sin(a)*r)}q.closePath();q.fill()});                         // pop star
   cell(5,q=>{q.fillStyle='#fff';q.beginPath();q.ellipse(32,36,9,13,0,0,7);q.fill();q.beginPath();q.moveTo(32,10);q.lineTo(40,30);q.lineTo(24,30);q.fill()});                                   // drop
   cell(6,q=>{q.fillStyle='#ffd0de';q.beginPath();q.ellipse(32,32,9,17,.5,0,7);q.fill()});                                                                                                   // petal
   cell(7,q=>{q.strokeStyle='#fff';q.lineWidth=5;q.lineCap='round';q.beginPath();q.arc(32,32,15,.4,5.2);q.stroke();q.beginPath();q.arc(36,32,6,2,6.6);q.stroke()});                           // curl of smoke
   {const d=g.getImageData(0,0,256,128),p=d.data;for(let i=3;i<p.length;i+=4)p[i]=p[i]>110?255:0;g.putImageData(d,0,0)}IMG.cel_fx=A;
   const t=new THREE.CanvasTexture(A);t.encoding=THREE.sRGBEncoding;const n=72,geo=new THREE.BufferGeometry(),ix=[];
   geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*12),3));geo.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*8),2));geo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(n*12),3));
   for(let k=0;k<n;k++)ix.push(k*4,k*4+1,k*4+2,k*4+1,k*4+3,k*4+2);geo.setIndex(ix);
   const me=new THREE.Mesh(geo,painted(new THREE.MeshBasicMaterial({map:t,vertexColors:true,alphaTest:.5,side:THREE.DoubleSide})));me.frustumCulled=false;me.renderOrder=3;me.userData.lod=true;G.add(me);FX3.bat={m:me,g:geo,n,k:0}}
  /* --- wind: white lines with a curl that draw themselves across the view and fade (Wind Waker's wind) --- */
  {const N=56,pos=[],uv=[],idx=[];for(let i=0;i<=N;i++){const s=i/N;let x=s*7.4-3.7,y=Math.sin(s*5)*.16;if(s>.4&&s<.66){const a=(s-.4)/.26*PI*2;x=-.74+.62*Math.sin(a)+(s-.4)*1.5;y+=.62*(1-Math.cos(a))}else if(s>=.66)x=s*7.4-3.7-1.55+.39;
     if(s>.8&&s<.93){const a=(s-.8)/.13*PI*2;y+=.2*(1-Math.cos(a));x+=.2*Math.sin(a)}
     const w=.05*Math.sin(Math.min(1,s*1.02)*PI)+.012;pos.push(x,y-w,0,x,y+w,0);uv.push(s,0,s,1);if(i){const a=(i-1)*2;idx.push(a,a+2,a+1,a+1,a+2,a+3)}}
   const sgm=new THREE.BufferGeometry();sgm.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));sgm.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));sgm.setIndex(idx);
   for(let i=0;i<5;i++){const m=new THREE.Mesh(sgm,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{h:{value:-1}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float h;varying vec2 v;void main(){float a=smoothstep(h-.55,h-.4,v.x)*(1.-smoothstep(h-.06,h,v.x));if(a<.02)discard;gl_FragColor=vec4(1.,1.,1.,a*.9);}'}));
     m.visible=false;m.frustumCulled=false;m.userData.lod=true;G.add(m);FX3.sw.push({m,t:-1-i*1.1,vx:0})}}
  // gulls: two white triangles each, wheeling over the bay
  {const N=7,p=new Float32Array(N*18),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));const m=new THREE.Mesh(g,painted(new THREE.MeshBasicMaterial({color:0xffffff,side:THREE.DoubleSide})));m.frustumCulled=false;m.userData.lod=true;GL.add(m);
   z3.gulls={g,p,b:Array.from({length:N},(_,i)=>({cx:26+((i*37)%30),cv:18+((i*53)%50),r:7+i%4*3,y:9+i%3*2.5,sp:(.32+i%3*.07)*(i%2?1:-1),ph:i*1.9}))}}
}
function puff3(x,y,z,o={}){FX3.puffs.push(Object.assign({x,y,z,vx:0,vy:0,vz:0,s0:.1,s1:.5,age:0,life:.5,cell:0,rot:Q3(-.4,.4),vr:0,c:[1,1,1],drag:2.5},o));if(FX3.puffs.length>70)FX3.puffs.shift()}
// the places in the game that make dust call here while Pip is in zone 3
function fx3(kind,x,y,z){
  if(y<WL3-.02){if(kind!=='run')ripple3(x,z,1);return}
  const sand=grassAt(x,z)===null&&y<.2,c=sand?[1,.95,.82]:[1,1,1],cell=sand?2:0;
  if(kind==='run')puff3(x+Q3(-.15,.15),y+.16,z+Q3(-.15,.15),{vy:.5,s0:.14,s1:Q3(.34,.5),life:.42,cell:cell===0?(rng3()<.5?0:1):2,c});
  else if(kind==='land'||kind==='bounce'){const n=kind==='land'?6:8;for(let k=0;k<n;k++){const a=k/n*PI*2+Q3(0,.5),sp=kind==='land'?2.2:3.2;puff3(x+Math.cos(a)*.25,y+.18,z+Math.sin(a)*.25,{vx:Math.cos(a)*sp,vz:Math.sin(a)*sp,vy:.5,s0:.16,s1:Q3(.4,.62),life:.5,cell:k%2?cell:1,c})}
    if(grassAt(x,z)!==null&&Math.abs(grassAt(x,z)-y)<.1)for(let k=0;k<7;k++){const a=k/7*PI*2+Q3(0,.6),r=Q3(.5,1);bloom3(x+Math.cos(a)*r,y,z+Math.sin(a)*r,true)}}
  else if(kind==='poof'){for(let k=0;k<9;k++){const a=k/9*PI*2,sp=Q3(1.6,2.8);puff3(x,y,z,{vx:Math.cos(a)*sp,vz:Math.sin(a)*sp,vy:Q3(.6,2.2),s0:.3,s1:Q3(.7,1.05),life:Q3(.5,.7),cell:k%3===0?7:k%2,vr:Q3(-2,2)})}puff3(x,y+.2,z,{s0:.5,s1:1.5,life:.28,cell:4,drag:0})}
  else if(kind==='splash'){for(let k=0;k<7;k++){const a=k/7*PI*2,sp=Q3(1.2,2.4);puff3(x,WL3+.15,z,{vx:Math.cos(a)*sp,vz:Math.sin(a)*sp,vy:Q3(3.4,5.4),s0:.2,s1:Q3(.26,.4),life:.6,cell:5,g:12,drag:.4})}puff3(x,WL3+.5,z,{s0:.5,s1:1.5,life:.4,cell:3,vy:1.4,drag:1});ripple3(x,z,1.5);ripple3(x,z,.8)}
}
const C3=new THREE.Color();let ripK=0;function ripple3(x,z,w=1){const r=CEL.rip.value[ripK++%4];r.set(x,z,elapsed,w)}
function bloom3(x,y,z,flower){const B=FX3.bloom;if(!B)return;
  if(flower){const fi=B.k++%B.N,f=B.fl[fi];f.t=0;f.x=x;f.y=y;f.z=z;f.s=Q3(1.9,2.9);f.h=Q3(.24,.4)*(inSeaG(x,z)?3.1:1);f.r=Q3(0,6.3);f.tx=Q3(-.2,.2);f.life=Q3(7,10);const c=PET3[(rng3()*PET3.length)|0];B.hd.setColorAt(fi,C3.setRGB(c[0],c[1],c[2]).convertSRGBToLinear());B.hd.instanceColor.needsUpdate=true}
  else{const f=B.tf[B.kt++%B.N];f.t=0;f.x=x;f.y=y;f.z=z;f.s=Q3(.8,1.3);f.h=1;f.r=Q3(0,6.3);f.tx=0;f.life=Q3(6,9)}}

/* everything in zone 3 that changes from frame to frame */
const Z3BOX=new THREE.Box3(new THREE.Vector3(-66,-2,zv(112)),new THREE.Vector3(300,26,zv(-8))),LOWBOX=new THREE.Box3(new THREE.Vector3(-66,-2,zv(82)),new THREE.Vector3(66,24,zv(-8)));
const M3=new THREE.Matrix4(),Q3q=new THREE.Quaternion(),E3=new THREE.Euler(),V3a=new THREE.Vector3(),V3b=new THREE.Vector3();
function updateZone3(dt){
  if(!z3)return;const on=zone===2,F=FX3;
  celSky.visible=on;FX3.bat.m.visible=on;for(const w of F.sw)if(!on)w.m.visible=false;
  // the hilltop beyond the gate: from down by the sea only its outline matters, so it is drawn the simple way until Pip is nearly there
  if(z4lod)z4lod(zone===3||P.z<zv(97));
  // seen from zone 4: nothing of zone 3 is drawn while the camera looks away from it, and the land down by the sea never (the terrace and its wall of pines hide it)
  if(zone===3){Z[2].visible=seesBox(Z3BOX);z3.low.visible=false}else z3.low.visible=seesBox(LOWBOX);
  if(!on){for(const g of z3.grass)g.visible=false;return}
  celSky.position.copy(camera.position);z3.rayA.rotation.z+=dt*.16;z3.rayB.rotation.z-=dt*.11;z3.cl1.rotation.y+=dt*.0035;z3.cl2.rotation.y-=dt*.006;
  for(const g of z3.grass){const d=g.geometry.boundingSphere.center.distanceTo(camera.position),n=g.geometry.index.count;g.visible=d<96;g.geometry.setDrawRange(0,Math.floor(n*(d<36?1:d<62?.6:.36)/9)*9)}   // far-off grass is drawn thinner
  {const k=.5+.5*Math.sin(elapsed*2.4),s=2.2+1.6*k*k;z3.glint.m.scale.set(s*asp('sparkle_1'),s,1);{const p=z3.lamp.position,dx=camera.position.x-p.x,dz=camera.position.z-p.z,l=Math.hypot(dx,dz)||1;z3.glint.m.position.set(p.x+dx/l*1.5,p.y+.05,p.z+dz/l*1.5)}z3.glint.m.material.opacity=.55+.45*k;z3.mist[0].offset.x=elapsed*.02;z3.mist[1].offset.x=-elapsed*.013}
  // where Pip is, for the grass and the sea
  const pad=groundAt(P.x,P.z,P.y+.1,.3)[1],onGrass=P.ground&&pad&&pad.g===1,spd=Math.hypot(P.vx,P.vz),wading=P.ground&&P.y<WL3-.04;
  CEL.pip.value.set(P.x,P.z,wading?1:0,clamp(1.25-P.y/1.1,0,1));
  F.trailT-=dt;if(F.trailT<=0){F.trailT=.14;const T=CEL.trail.value;T[2].copy(T[1]);T[1].copy(T[0]);T[0].set(P.x,P.z,P.y<.6?1:0,0)}
  {const T=CEL.trail.value;T[0].z=Math.max(0,T[0].z-dt*1.1);T[1].z=Math.max(0,T[1].z-dt*1.1);T[2].z=Math.max(0,T[2].z-dt*1.1)}
  // flowers in his footsteps
  if(onGrass&&spd>1.2&&playing){F.stepD+=spd*dt;if(F.stepD>.62){F.stepD=0;const bx=-P.vx/spd,bz=-P.vz/spd,onPath=z3.path.some(q=>Math.abs(q[0]-P.x)<1.5&&Math.abs(q[1]-P.z)<1.5);F.side=-(F.side||1);
      const o=onPath?F.side*Q3(1.75,2.5):Q3(-.5,.5),o2=onPath?-F.side*Q3(1.75,2.5):-o*.8;   // on the dirt path they come up along its grassy edges
      for(const [q,fl] of[[o,rng3()<.72],[o2,false]]){const x=P.x+bx*.25-bz*q,z=P.z+bz*.25+bx*q;if(grassAt(x,z)===pad.top)bloom3(x,pad.top,z,fl)}F.tip.bloom++}}
  {const B=F.bloom,pop=t=>{const k=t/.42;if(k>=1)return 1;const c=1-k;return 1+2.2*c*c*c-3.2*c*c};   // spring up a little too far, then settle
   const sc=f=>{if(f.t<0)return 0;f.t+=dt;if(f.t>f.life){f.t=-1;return 0}return f.t<.42?pop(f.t):f.t>f.life-.8?Math.max(0,(f.life-f.t)/.8):1};
   B.fl.forEach((f,i)=>{if(f.t<0&&!f.live)return;const s=sc(f);f.live=s>0;M3.compose(V3a.set(f.x,f.y,f.z),Q3q.setFromEuler(E3.set(f.tx,f.r,f.tx*.7)),V3b.set(f.s*s,f.h*s,f.s*s));B.st.setMatrixAt(i,M3);B.hd.setMatrixAt(i,M3)});
   B.tf.forEach((f,i)=>{if(f.t<0&&!f.live)return;const s=sc(f);f.live=s>0;M3.compose(V3a.set(f.x,f.y,f.z),Q3q.setFromEuler(E3.set(0,f.r,0)),V3b.set(f.s*s,f.s*s,f.s*s));B.tu.setMatrixAt(i,M3)});
   B.st.instanceMatrix.needsUpdate=B.hd.instanceMatrix.needsUpdate=B.tu.instanceMatrix.needsUpdate=true}
  // chimney smoke
  F.smokeT-=dt;if(F.smokeT<=0){F.smokeT=.5;puff3(-31.3,5.2,zv(66.7),{vx:.5,vz:.22,vy:1.25,s0:.3,s1:Q3(.9,1.3),life:3.4,cell:rng3()<.3?7:rng3()<.5?0:1,drag:.12,c:[.96,.96,1],vr:Q3(-.5,.5),smoke:1})}
  // wading: a ring round Pip's legs, and ripples as he moves
  if(wading&&spd>1){F.wadeT-=dt;if(F.wadeT<=0){F.wadeT=.32;ripple3(P.x,P.z,.7)}}
  if(P.y<WL3&&!F.inWater&&P.vy<-4){ripple3(P.x,P.z,1.1);for(let k=0;k<4;k++)puff3(P.x,WL3+.1,P.z,{vx:Q3(-1.5,1.5),vz:Q3(-1.5,1.5),vy:Q3(2.6,4),s0:.16,s1:.3,life:.5,cell:5,g:12,drag:.4})}F.inWater=P.y<WL3;
  // puffs
  camR.setFromMatrixColumn(camera.matrixWorld,0);camU.setFromMatrixColumn(camera.matrixWorld,1);const b=F.bat;b.k=0;
  for(let i=F.puffs.length-1;i>=0;i--){const p=F.puffs[i];p.age+=dt;if(p.age>=p.life){F.puffs.splice(i,1);continue}const k=p.age/p.life,dg=Math.max(0,1-p.drag*dt);p.vx*=dg;p.vz*=dg;if(p.g)p.vy-=p.g*dt;else p.vy*=dg;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.rot+=p.vr*dt;
    if(p.smoke)p.x+=Math.sin(elapsed*1.3+p.life)*dt*.25;
    const s=lerp(p.s0,p.s1,Math.min(1,k*(p.smoke?1.6:3.2)))*(k>.7?Math.max(0,1-(k-.7)/.3):1);fxQuad(b,p.x,p.y,p.z,s,p.cell,p.c[0],p.c[1],p.c[2],p.rot)}
  b.g.setDrawRange(0,b.k*6);b.g.attributes.position.needsUpdate=b.g.attributes.uv.needsUpdate=b.g.attributes.color.needsUpdate=true;
  // wind lines
  for(const w of F.sw){w.t+=dt*.55;if(w.t>1.6){w.t=-Q3(.3,1.6);const a=yaw+PI+Q3(-.6,.6),d=Q3(8,20);w.m.position.set(P.x+Math.sin(a)*d,P.y+Q3(1.6,6),P.z+Math.cos(a)*d);w.m.scale.setScalar(Q3(.9,1.7));w.m.scale.x*=rng3()<.5?-1:1;w.vx=Q3(.6,1.4)}
    w.m.visible=w.t>0;w.m.position.x-=w.vx*dt;w.m.material.uniforms.h.value=w.t;w.m.rotation.y=Math.atan2(camera.position.x-w.m.position.x,camera.position.z-w.m.position.z)}
  // gulls
  {const U=z3.gulls,p=U.p;U.b.forEach((q,i)=>{const a=elapsed*q.sp+q.ph,x=q.cx+Math.cos(a)*q.r,z=zv(q.cv)+Math.sin(a)*q.r,y=q.y+Math.sin(a*2.3)*.5,tx=-Math.sin(a)*Math.sign(q.sp),tz=Math.cos(a)*Math.sign(q.sp),fl=Math.sin(elapsed*5.2+q.ph)*.34,w=.72,o=i*18;
      const put=(k,X,Y,Zz)=>{p[o+k*3]=X;p[o+k*3+1]=Y;p[o+k*3+2]=Zz};put(0,x+tx*.28,y,z+tz*.28);put(1,x-tx*.2,y,z-tz*.2);put(2,x-tz*w-tx*.1,y+fl,z+tx*w-tz*.1);put(3,x+tx*.28,y,z+tz*.28);put(4,x+tz*w-tx*.1,y+fl,z-tx*w-tz*.1);put(5,x-tx*.2,y,z-tz*.2)});U.g.attributes.position.needsUpdate=true}
  face3(dt);
  // tips that wait for the right moment instead of the right place
  const quiet=bubT<=0&&!Q.length&&!morph&&playing;F.tip.quiet=quiet?F.tip.quiet+dt:0;
  if(F.tip.bloom>14&&F.tip.bloom<1e6&&F.tip.quiet>1.2){F.tip.bloom=1e9;say('Look behind Pip: flowers and grass spring up in his footsteps. Each one starts tiny, grows a bit too big, then settles. Okami did that.')}
  if(F.tip.face<1e6&&pipStyle===2&&!morph){if(Math.abs(angDiff(P.f,yaw))<.75)F.tip.face+=dt;if(F.tip.face>.7&&F.tip.quiet>1.2){F.tip.face=1e9;say('See Pip\'s eyes? They are flat drawings on his head: open, shut, looking left, looking right. The game swaps them so he blinks and glances about, like Link in Wind Waker.')}}
  if(F.tip.wind<1e6&&F.tip.quiet>6&&F.sw.some(w=>w.t>.25&&w.t<.5)){F.tip.wind=1e9;say('See that curly white line? That\'s the wind: a ribbon that draws itself from one end and fades from the other. Wind Waker again.')}
}

/* Pip's face, cel-shaded: eight little drawings of his eyes on one sheet; the game shows one at a time (Wind Waker did Link's face like this) */
function faceTex3(){const c=mk(512,256),g=c.getContext('2d'),INKC='#2b2118',rx=13.2,ry=24.4,cy=78,ex=[64-29,64+29];
  const eye=(ox,oy,cx,o)=>{const x=ox+cx,y=oy+cy;g.save();
    if(o.arc){g.strokeStyle=INKC;g.lineWidth=5.5;g.lineCap='round';g.beginPath();if(o.arc>0)g.ellipse(x,y+7,rx*.95,ry*.5,0,PI*1.12,PI*1.88);else g.ellipse(x,y-4,rx*.95,ry*.42,0,PI*.12,PI*.88);g.stroke();g.restore();return}
    const k=o.lid||0,ry2=ry*(o.big||1),rx2=rx*(o.big||1);
    g.beginPath();g.rect(ox,y-ry2-4+k*ry2*2.05,128,300);g.clip();
    g.fillStyle=INKC;g.beginPath();g.ellipse(x,y,rx2+2.6,ry2+2.6,0,0,7);g.fill();
    g.fillStyle='#fffdf4';g.beginPath();g.ellipse(x,y,rx2,ry2,0,0,7);g.fill();
    g.save();g.beginPath();g.ellipse(x,y,rx2,ry2,0,0,7);g.clip();const pr=o.small?.5:.86;
    g.fillStyle='#3a2416';g.beginPath();g.ellipse(x+(o.dx||0)*rx,y+(o.dy||0)*ry,rx*pr,ry*pr*.98,0,0,7);g.fill();
    g.fillStyle='#1c120c';g.beginPath();g.ellipse(x+(o.dx||0)*rx,y+(o.dy||0)*ry+1,rx*pr*.62,ry*pr*.66,0,0,7);g.fill();
    g.fillStyle='#fff';g.beginPath();g.ellipse(x+(o.dx||0)*rx-rx*.26,y+(o.dy||0)*ry-ry*.36,rx*.3,ry*.2,-.4,0,7);g.fill();g.beginPath();g.ellipse(x+(o.dx||0)*rx+rx*.24,y+(o.dy||0)*ry+ry*.3,rx*.13,ry*.08,0,0,7);g.fill();g.restore();
    if(k>0){g.strokeStyle=INKC;g.lineWidth=5;g.lineCap='round';const yy=y-ry2-4+k*ry2*2.05,hw=rx2*Math.sqrt(Math.max(.05,1-Math.pow((yy-y)/ry2,2)));g.beginPath();g.moveTo(x-hw-1,yy+2);g.lineTo(x+hw+1,yy+2);g.stroke()}
    g.restore();
    if(o.brow){g.strokeStyle=INKC;g.lineWidth=4.5;g.lineCap='round';g.beginPath();g.moveTo(x-rx,y-ry-9-(cx<64?0:4)*o.brow);g.lineTo(x+rx,y-ry-9-(cx<64?4:0)*o.brow);g.stroke()}};
  const FR=[{},{dx:-.42},{dx:.42},{lid:.52},{arc:-1},{arc:1},{big:1.12,small:1,brow:1},{dy:-.34}];
  FR.forEach((o,k)=>{const ox=(k%4)*128,oy=Math.floor(k/4)*128;for(const cx of ex)eye(ox,oy,cx,o)});
  IMG.cel_face=c;const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;t.repeat.set(.25,.5);t.offset.set(0,.5);return t}
const FACE3={tex:null,mesh:null,f:0,blink:2,bt:-1,gl:0,gt:1.5,happy:0};
function faceSet(k){if(FACE3.f===k||!FACE3.tex)return;FACE3.f=k;FACE3.tex.offset.set((k%4)*.25,k<4?.5:0)}
function face3(dt){const A=FACE3;if(!A.tex)return;A.happy=Math.max(0,A.happy-dt);
  // what is worth a glance: the nearest coin or Thornbug in front of him
  let best=null,bd=81;for(const c of COINS){if(c.got)continue;const d=(c.x-P.x)**2+(c.z-P.z)**2;if(d<bd&&d>1){bd=d;best=c}}for(const e of EN){if(!e.alive)continue;const d=(e.x-P.x)**2+(e.z-P.z)**2;if(d<bd&&d>1){bd=d;best=e}}
  let look=0;if(best){const a=angDiff(Math.atan2(best.x-P.x,best.z-P.z),P.f);if(Math.abs(a)<1.9)look=a>.3?2:a<-.3?1:(best.y-P.y>1.6?7:0)}
  else{A.gt-=dt;if(A.gt<=0){A.gt=Q3(1.2,3.4);A.gl=[0,0,1,2][(rng3()*4)|0]}look=A.gl}
  A.blink-=dt;if(A.blink<=0){A.bt=0;A.blink=Q3(2.2,5)}
  let f=look;if(P.knock>0||P.inv>.75||P.vy<-13)f=6;else if(A.happy>0||(!P.ground&&P.vy>2))f=5;
  if(A.bt>=0){A.bt+=dt;f=A.bt<.05?3:A.bt<.14?4:3;if(A.bt>.2)A.bt=-1}
  faceSet(f)}

/* The cel picture pipeline (what Wind Waker did with its copied screen): shrink the finished picture and blur it;
   lay the blurry copy over the far parts (each material has written "how far" into the picture's spare channel);
   add a glow from the brightest parts; then grade the colours. */
const M_CDOWN=fsm({t:{value:null},px:{value:new THREE.Vector2()}},'uniform sampler2D t;uniform vec2 px;varying vec2 v;void main(){gl_FragColor=vec4((texture2D(t,v+px*vec2(-1.,-1.)).rgb+texture2D(t,v+px*vec2(1.,-1.)).rgb+texture2D(t,v+px*vec2(-1.,1.)).rgb+texture2D(t,v+px).rgb)*.25,1.);}');
const M_CBRIGHT=fsm({t:{value:null}},'uniform sampler2D t;varying vec2 v;void main(){vec3 c=min(texture2D(t,v).rgb,vec3(1.3));float l=dot(c,vec3(.3,.59,.11));gl_FragColor=vec4(c*smoothstep(.8,1.03,l),1.);}');
const M_CFIN=fsm({t:{value:null},b1:{value:null},b2:{value:null},uSoft:{value:.92},uBloom:{value:.36},uGrade:{value:1}},`uniform sampler2D t;uniform sampler2D b1;uniform sampler2D b2;uniform float uSoft;uniform float uBloom;uniform float uGrade;varying vec2 v;
void main(){vec4 s=texture2D(t,v);vec3 soft=texture2D(b1,v).rgb,glow=texture2D(b2,v).rgb;
vec3 c=mix(clamp(s.rgb,0.,1.),clamp(soft,0.,1.),(1.-clamp(s.a,0.,1.))*uSoft);
c=1.-(1.-c)*(1.-min(glow*uBloom,vec3(1.)));
vec3 g=c;float l=dot(g,vec3(.299,.587,.114));g=mix(vec3(l),g,1.14);g=mix(g,g*g*(3.-2.*g),.3);g*=mix(vec3(.97,.985,1.05),vec3(1.035,1.01,.955),l);   // richer colour, a little more contrast, cool shadows and warm lights
vec2 q=v-.5;g*=1.-dot(q,q)*.14;gl_FragColor=vec4(mix(c,g,uGrade),1.);}`);
const CELPOST=!location.search.includes('nocel');
function renderCel(){
  renderer.setRenderTarget(HDR.rt);renderer.render(scene,camera);
  M_CDOWN.uniforms.px.value.set(1/HDR.w,1/HDR.h);pass(M_CDOWN,HDR.rt,HDR.a1);
  M_BLUR.uniforms.d.value.set(1/HDR.a1.width,0);pass(M_BLUR,HDR.a1,HDR.b1);M_BLUR.uniforms.d.value.set(0,1/HDR.a1.height);pass(M_BLUR,HDR.b1,HDR.a1);
  pass(M_CBRIGHT,HDR.a1,HDR.a2);
  M_BLUR.uniforms.d.value.set(1.5/HDR.a2.width,0);pass(M_BLUR,HDR.a2,HDR.b2);M_BLUR.uniforms.d.value.set(0,1.5/HDR.a2.height);pass(M_BLUR,HDR.b2,HDR.a2);
  M_CFIN.uniforms.b1.value=HDR.a1.texture;M_CFIN.uniforms.b2.value=HDR.a2.texture;pass(M_CFIN,HDR.rt,null);
}

// the sea in zone 3: Pip can wade, but deep water sends him back to the last dry spot he stood on
function water3(dt){
  if(P.ground&&P.y>WL3+.18){safeT-=dt;if(safeT<=0){safeT=.25;SAFE.push([P.x,P.y,P.z]);if(SAFE.length>6)SAFE.shift()}}
  if(P.y<WL3-.52){fx3('splash',P.x,WL3,P.z);const s=SAFE[0];if(s){P.x=s[0];P.y=s[1];P.z=s[2];P.vx=P.vz=P.vy=0;P.inv=1.2;SAFE.length=1}else respawn()}
}

