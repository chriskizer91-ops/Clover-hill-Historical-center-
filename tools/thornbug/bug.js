/* ---------------- Thornbugs in 3D: the same treatment as Pip ----------------
   Zone 1 keeps his flat pictures. Zone 2: a voxel Thornbug carved out of his pictures (two models, one per walk picture, swapped like
   the flipbook). Zone 3: a faceted cel Thornbug with an ink outline and swappable drawn eyes. Zone 4: sculpted in code at about 1.9
   million triangles, baked onto a light game model (colour, bumps, soft shadow and shine maps), with 13 bones for a four-legged trot.
   The zone 3 and zone 4 models are packed in assets/sw/bug_mesh.png (+ bug4_*.jpg). If they can't be read, the bug stays a picture. */
const BUG={k:1.2,raw:null,tex:{},vox:null,t3:null,r4:null,tip:[0,0,0,0],fx:[],dying:[],T:0,fr:new THREE.Frustum(),pm:new THREE.Matrix4(),sp:new THREE.Sphere()};
let bugSeed=99;const brnd=()=>{bugSeed=bugSeed+0x6D2B79F5|0;let t=Math.imul(bugSeed^bugSeed>>>15,1|bugSeed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},BR=(a,b)=>a+brnd()*(b-a);   // its own dice, so the level never shifts
function loadBug(){const one=(n,f)=>new Promise(res=>{const im=new Image();im.onload=()=>{try{f(im)}catch(e){}res()};im.onerror=()=>res();im.src='assets/sw/'+n});
  const T=(im,srgb)=>{const t=new THREE.Texture(im);t.needsUpdate=true;t.anisotropy=4;if(srgb)t.encoding=THREE.sRGBEncoding;return t};
  return Promise.all([one('bug_mesh.png',im=>{BUG.raw=readDataPNG(im)}),one('bug4_color.jpg',im=>{BUG.tex.c=T(im,true)}),one('bug4_normal.jpg',im=>{BUG.tex.n=T(im)}),one('bug4_orm.jpg',im=>{BUG.tex.o=T(im)})])}
function parseBug(){const d=BUG.raw;if(!d||String.fromCharCode(d[3])!=='B')return null;const dv=new DataView(d.buffer,d.byteOffset,d.byteLength);let o=4;
  const u32=()=>{const v=dv.getUint32(o,true);o+=4;return v},f32=()=>{const v=dv.getFloat32(o,true);o+=4;return v},take=(C,n)=>{const b=new Uint8Array(n*C.BYTES_PER_ELEMENT);b.set(d.subarray(o,o+b.length));o+=b.length;return new C(b.buffer)};
  const deq=(q,lo,sz)=>{const p=new Float32Array(q.length);for(let i=0;i<q.length;i++)p[i]=lo[i%3]+q[i]/65535*sz[i%3];return p};
  u32();const nV=u32(),nI=u32(),nB=u32(),sculpt=u32();u32();const lo=[f32(),f32(),f32()],sz=[f32(),f32(),f32()],BON=[];
  for(let i=0;i<nB;i++){const par=dv.getInt32(o,true);o+=4;BON.push({par,p:[f32(),f32(),f32()]})}
  const R={nV,nI,BON,sculpt,pos:deq(take(Uint16Array,nV*3),lo,sz)};const nq=take(Uint8Array,nV*3);R.nrm=new Float32Array(nV*3);for(let i=0;i<nV*3;i++)R.nrm[i]=(nq[i]-128)/127;
  const uq=take(Uint16Array,nV*2);R.uv=new Float32Array(nV*2);for(let i=0;i<nV*2;i++)R.uv[i]=uq[i]/65535;R.si=take(Uint8Array,nV*4);R.sw=take(Uint8Array,nV*4);R.idx=take(Uint16Array,nI*3);
  const t={nV:u32(),nF:u32(),nE:u32(),nEF:u32()},lo3=[f32(),f32(),f32()],sz3=[f32(),f32(),f32()];
  t.pos=deq(take(Uint16Array,t.nV*3),lo3,sz3);t.si=take(Uint8Array,t.nV*4);t.sw=take(Uint8Array,t.nV*4);t.f=take(Uint16Array,t.nF*3);t.col=take(Uint8Array,t.nF*3);t.mat=take(Uint8Array,t.nF);
  t.E=deq(take(Uint16Array,t.nE*3),lo3,sz3);const eu=take(Uint16Array,t.nE*2);t.EU=new Float32Array(eu.length);for(let i=0;i<eu.length;i++)t.EU[i]=eu[i]/65535;t.EF=take(Uint16Array,t.nEF*3);R.t3=t;return R}
const BUGBN='root body head pinL pinR legFL shinFL legFR shinFR legBL shinBL legBR shinBR'.split(' ');
function bugBones(BON){const bones=BON.map(()=>new THREE.Bone());BON.forEach((b,i)=>{const pp=b.par>=0?BON[b.par].p:[0,0,0];bones[i].position.set(b.p[0]-pp[0],b.p[1]-pp[1],b.p[2]-pp[2]);if(b.par>=0)bones[b.par].add(bones[i])});
  const B={};BUGBN.forEach((n,i)=>B[n]=bones[i]);B.rest=bones.map(b=>b.position.clone());return{bones,B}}
// the walk: a trot, the legs moving in diagonal pairs (front left with back right), the shell rocking a little, the pincers working
function bugPose(B,ph,run,t){const L=[['FL',1,0],['FR',-1,PI],['BL',1,PI],['BR',-1,0]];
  for(const [n,sx,o] of L){const s=Math.sin(ph+o),up=Math.max(0,Math.cos(ph+o));B['leg'+n].rotation.set(0,-sx*s*.5*run,sx*up*.42*run);B['shin'+n].rotation.set(0,0,sx*up*.34*run)}
  B.body.position.y=B.rest[1].y+(Math.abs(Math.sin(ph))*.014-.006)*run;B.body.rotation.set(Math.cos(ph*2)*.025*run,0,Math.sin(ph)*.045*run);
  B.head.rotation.set(Math.sin(t*1.7)*.05,Math.sin(t*.9)*.12,0);const pn=.22+.2*Math.sin(t*7.3)*Math.sin(t*2.1);B.pinL.rotation.y=pn;B.pinR.rotation.y=-pn}

/* ---- zone 2: the voxel Thornbug, built the way voxel Pip is (see voxModel), from his ten Thornbug pictures ---- */
const VOXB={ROWS:24,COLS:34,pv:12};
function bugPics(){   // each of his pictures, scaled so the bug stands the same height in all of them (feet on the bottom row), then cut into one cell per block
  const {ROWS,COLS,pv}=VOXB;
  for(const d of DIRS)for(const w of['walkA','walkB']){const c=IMG[`enemy_${d}_${w}`],b=bbox(c);if(!b)return false;const W=COLS*pv,H=ROWS*pv,o=mk(W,H),g=o.getContext('2d'),k=H/(b.y1-b.y0+1),wd=(b.x1-b.x0+1)*k;
    g.imageSmoothingQuality='high';g.drawImage(c,b.x0,b.y0,b.x1-b.x0+1,b.y1-b.y0+1,(W-wd)/2,0,wd,H);
    // each cell takes the colour of its brighter pixels, so his ink lines don't muddy the blocks (like a pixel artist picking one colour)
    const im=g.getImageData(0,0,W,H),p=im.data;
    for(let r=0;r<ROWS;r++)for(let q=0;q<COLS;q++){const L=[];let cov=0;for(let y=r*pv;y<r*pv+pv;y++)for(let x=q*pv;x<q*pv+pv;x++){const i=(y*W+x)*4;cov+=p[i+3];if(p[i+3]>128)L.push([p[i]*.3+p[i+1]*.59+p[i+2]*.11,i])}
      let c3=[0,0,0];if(L.length){L.sort((a,b)=>a[0]-b[0]);const lo=Math.floor(L.length*.35),sel=L[L.length-1][0]<60?L:L.slice(lo);for(const [,i] of sel){c3[0]+=p[i];c3[1]+=p[i+1];c3[2]+=p[i+2]}c3=c3.map(v=>v/sel.length)}
      const a=cov/(pv*pv)>127?255:0;for(let y=r*pv;y<r*pv+pv;y++)for(let x=q*pv;x<q*pv+pv;x++){const i=(y*W+x)*4;p[i]=c3[0];p[i+1]=c3[1];p[i+2]=c3[2];p[i+3]=a}}
    g.putImageData(im,0,0);IMG[`bugv_${d}_${w}`]=o}
  return true}
function voxBugAxis(g,COLS,ROWS){   // the middle of the shell in this picture (the turning axis)
  let lo=1e9,hi=-1;for(let r=Math.round(ROWS*.22);r<Math.round(ROWS*.55);r++)for(let c=0;c<COLS;c++)if(g.A[r*COLS+c]>.5){lo=Math.min(lo,c);hi=Math.max(hi,c)}return (lo+hi+1)/2}
function voxBug(pose){
  const {ROWS,COLS}=VOXB,G=n=>VOX.g[n]||(VOX.g[n]=voxGrid(n,COLS,ROWS));VOX.g=VOX.g||{};
  const VIEWS=[[0,'front',0],[PI/4,'frontside',0],[PI/2,'side',0],[3*PI/4,'backside',0],[PI,'back',0],[-PI/4,'frontside',1],[-PI/2,'side',1],[-3*PI/4,'backside',1]].map(([a,dd,mir])=>{const g=G(`bugv_${dd}_${pose}`);return{a,mir,diag:dd.length>5,g,ax:voxBugAxis(g,COLS,ROWS),dx:Math.sin(a),dz:Math.cos(a)}});
  const NX=Math.ceil(COLS/2)+2,SX=NX*2,SY=ROWS,idx=(i,j,k)=>(j*SX+k)*SX+i,fill=new Uint8Array(SX*SX*SY);
  const at=(v,x,z,row,dil=0)=>{const u=x*Math.cos(v.a)-z*Math.sin(v.a),col=v.mir?v.ax-u:v.ax+u;let best=0;for(let o=-dil;o<=dil;o++){const c=Math.floor(col+o);if(c<0||c>=COLS)continue;best=Math.max(best,v.g.A[row*COLS+c])}return best};
  for(let j=0;j<SY;j++){const row=ROWS-1-j;for(let k=0;k<SX;k++)for(let i=0;i<SX;i++){const x=i-NX+.5,z=k-NX+.5;
    if(at(VIEWS[0],x,z,row)<.5||at(VIEWS[2],x,z,row)<.5||at(VIEWS[6],x,z,row)<.5)continue;   // front and both sides must agree
    let n=0;for(const q of[1,3,5,7])if(at(VIEWS[q],x,z,row,1)>=.5)n++;if(at(VIEWS[4],x,z,row,1)>=.5)n++;
    if(n>=(j<ROWS*.3?2:4))fill[idx(i,j,k)]=1}}   // the legs are thin and drawn in a different place in each picture, so they need fewer views to agree
  const F=(i,j,k)=>i>=0&&j>=0&&k>=0&&i<SX&&j<SY&&k<SX&&fill[idx(i,j,k)];
  for(const v of VIEWS){v.depth=new Map();for(let j=0;j<SY;j++)for(let k=0;k<SX;k++)for(let i=0;i<SX;i++)if(fill[idx(i,j,k)]){const x=i-NX+.5,z=k-NX+.5,u=x*Math.cos(v.a)-z*Math.sin(v.a),key=j*1000+Math.round(u*1.4),d=x*v.dx+z*v.dz;if(!(v.depth.get(key)>=d))v.depth.set(key,d)}}
  const blur=new Float32Array(fill.length);{const t=new Float32Array(fill.length);for(let q=0;q<fill.length;q++)blur[q]=fill[q];
    for(let pass=0;pass<2;pass++)for(const ax of[0,1,2]){t.set(blur);for(let j=0;j<SY;j++)for(let k=0;k<SX;k++)for(let i=0;i<SX;i++){let s2=0,n2=0;for(let o=-1;o<=1;o++){const ii=i+(ax===0?o:0),jj=j+(ax===1?o:0),kk=k+(ax===2?o:0);if(ii<0||jj<0||kk<0||ii>=SX||jj>=SY||kk>=SX)continue;s2+=t[idx(ii,jj,kk)];n2++}blur[idx(i,j,k)]=s2/n2}}}
  const B_=(i,j,k)=>i>=0&&j>=0&&k>=0&&i<SX&&j<SY&&k<SX?blur[idx(i,j,k)]:0;
  const colAt=(i,j,k,nx,nz,strict)=>{const x=i-NX+.5,z=k-NX+.5,row=ROWS-1-j;let best=null,bw=-1;
    for(const v of VIEWS){const w=(nx*v.dx+nz*v.dz)+(nx||nz?0:.001)+(Math.abs(v.dz)>.99?.22:0);if(w<=bw-1e-6&&best)continue;if(v.diag&&!strict)continue;const u=x*Math.cos(v.a)-z*Math.sin(v.a),dp=x*v.dx+z*v.dz;if(dp<(v.depth.get(j*1000+Math.round(u*1.4))??1e9)-1.2)continue;
      const col=Math.floor(v.mir?v.ax-u:v.ax+u);if(col<0||col>=COLS)continue;const cell=row*COLS+col;if(v.g.A[cell]<.35)continue;if(w>bw){bw=w;best=[v.g.C[cell*3],v.g.C[cell*3+1],v.g.C[cell*3+2]]}}
    return best};
  // only blocks with an open face are kept (the inside ones could never be seen); each is one cube, one colour
  const s=.68/ROWS,surf=[];let nvox=0;
  for(let j=0;j<SY;j++)for(let k=0;k<SX;k++)for(let i=0;i<SX;i++){if(!fill[idx(i,j,k)])continue;nvox++;
    if(F(i+1,j,k)&&F(i-1,j,k)&&F(i,j+1,k)&&F(i,j-1,k)&&F(i,j,k+1)&&F(i,j,k-1))continue;
    const gx=B_(i-1,j,k)-B_(i+1,j,k),gz=B_(i,j,k-1)-B_(i,j,k+1),gl=Math.hypot(gx,gz);let c=gl>1e-4?colAt(i,j,k,gx/gl,gz/gl):null;
    if(!c){for(const [ax,az] of[[0,1],[1,0],[-1,0],[0,-1],[.7,.7],[-.7,.7],[.7,-.7],[-.7,-.7]]){c=colAt(i,j,k,ax,az,true);if(c)break}}
    if(!c)c=[60,90,40];
    let sx=B_(i-1,j,k)-B_(i+1,j,k),sy=B_(i,j-1,k)-B_(i,j+1,k),sz=B_(i,j,k-1)-B_(i,j,k+1);const sl=Math.hypot(sx,sy,sz)||1;
    surf.push([(i-NX)*s,j*s,(k-NX)*s,c[0]/255,c[1]/255,c[2]/255,sx/sl,sy/sl,sz/sl])}
  const geo=new THREE.BoxGeometry(s,s,s);geo.translate(s/2,s/2,s/2);const vn=new Float32Array(surf.length*3);surf.forEach((q,n)=>vn.set([q[6],q[7],q[8]],n*3));geo.setAttribute('vN',new THREE.InstancedBufferAttribute(vn,3));
  const im=new THREE.InstancedMesh(geo,null,surf.length),col=new THREE.Color(),Mx=new THREE.Matrix4();surf.forEach((q,n)=>{Mx.makeTranslation(q[0],q[1],q[2]);im.setMatrixAt(n,Mx);im.setColorAt(n,col.setRGB(q[3],q[4],q[5]))});
  return {geo,mat:im.instanceMatrix,col:im.instanceColor,n:surf.length,vox:nvox,tris:surf.length*12,surf,s}}
function voxBugMat(){   // the PS1 material voxel Pip wears, with its own light (so each bug is lit by the painted ground it stands on)
  const m=ps1('__white',[1,1,1],8,THREE.FrontSide,{vc:false});m.defines.VOXN=1;
  m.vertexShader='#ifdef VOXN\nattribute vec3 vN;\n#endif\n'+m.vertexShader.replace('vec3 nn=normal;','vec3 nn=normal;\n#ifdef VOXN\nnn=normalize(vN*.7+normal*.3);\n#endif');
  m.uniforms.uAmb={value:new THREE.Vector3(.6,.65,.8)};m.uniforms.uSun={value:new THREE.Vector3(.5,.45,.3)};return m}
function makeVoxBug(e){const V=BUG.vox;const root=new THREE.Group(),mat=voxBugMat(),fr={};
  for(const p of['walkA','walkB']){const M=V[p],m=new THREE.InstancedMesh(M.geo,mat,M.n);m.instanceMatrix=M.mat;m.instanceColor=M.col;m.visible=p==='walkA';m.frustumCulled=false;root.add(m);fr[p]=m}
  root.position.set(e.x,e.y,e.z);root.scale.setScalar(BUG.k);return {root,fr,mat,cur:'walkA',tris:V.walkA.tris,amb:[.6,.65,.8],sv:1}}

/* ---- zone 3: the faceted Thornbug ---- */
function bugFaceTex(){   // its eye drawings on one sheet: grumpy, blink, cross, dazed, squashed (the game shows one at a time)
  const c=mk(1024,256),g=c.getContext('2d'),INKC='#1e1a10';
  const eye=(ox,oy,s,fr)=>{const x=ox+128+s*60,y=oy+68,rx=40,ry=36;g.save();g.lineCap=g.lineJoin='round';
    if(fr===1){g.strokeStyle=INKC;g.lineWidth=7;g.beginPath();g.moveTo(x-rx,y-2+s*0);g.quadraticCurveTo(x,y+12,x+rx,y-2);g.stroke();g.lineWidth=6;g.beginPath();g.moveTo(x-s*rx*1.1,y-30-14);g.lineTo(x+s*rx*1.05,y-30+2);g.stroke();g.restore();return}
    if(fr===3){g.fillStyle='#ffd23f';g.strokeStyle=INKC;g.lineWidth=5;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.stroke();g.lineWidth=4.5;g.beginPath();for(let a=0;a<15;a+=.25){const r=a*2.1;g.lineTo(x+Math.cos(a*s)*r,y+Math.sin(a*s)*r*.92)}g.stroke();g.restore();return}
    if(fr===4){g.strokeStyle=INKC;g.lineWidth=8;g.beginPath();g.moveTo(x-22,y-20);g.lineTo(x+22,y+20);g.moveTo(x+22,y-20);g.lineTo(x-22,y+20);g.stroke();g.restore();return}
    const slant=fr===2?.62:.36,drop=fr===2?12:0;   // the lid line falls toward the middle of the face: grumpy, and more so when cross
    g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.save();g.clip();g.fillStyle='#ffd23f';g.fillRect(x-rx,y-ry,rx*2,ry*2);g.fillStyle='#f0a81a';g.beginPath();g.ellipse(x,y+ry*.55,rx,ry*.5,0,0,7);g.fill();
    const pr=fr===2?10:15;g.fillStyle='#120c06';g.beginPath();g.ellipse(x-s*10,y+8,pr,pr*1.15,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.ellipse(x-s*10-5,y+2,4.2,3.6,0,0,7);g.fill();
    g.fillStyle='#2f5a2a';g.beginPath();g.moveTo(x-rx-4,y-ry-6);g.lineTo(x+rx+4,y-ry-6);const yo=y-ry+drop+7,yi=yo+slant*42;g.lineTo(x+rx+4,s>0?yi:yo);g.lineTo(x-rx-4,s>0?yo:yi);g.closePath();g.fill();
    g.restore();g.strokeStyle=INKC;g.lineWidth=5.5;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.stroke();
    g.lineWidth=fr===2?9:7;g.beginPath();g.moveTo(x-rx-6,s>0?yo-1:yi-1);g.lineTo(x+rx+6,s>0?yi-1:yo-1);g.stroke();
    if(fr===2){g.strokeStyle='#c8321e';g.lineWidth=4;const vx=x+s*(rx+14),vy=y-ry-8;g.beginPath();g.moveTo(vx-6,vy);g.lineTo(vx+6,vy);g.moveTo(vx,vy-6);g.lineTo(vx,vy+6);g.stroke()}
    g.restore()};
  for(let k=0;k<5;k++){const ox=(k%4)*256,oy=Math.floor(k/4)*128;eye(ox,oy,1,k);eye(ox,oy,-1,k)}
  IMG.bug_face=c;return c}
function triBugGeo(R){const t=R.t3,P_=[],C_=[],SI=[],SW=[],UV=[],G=[[],[]];const s2l=c=>c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4);
  for(const m of[0,1])for(let f=0;f<t.nF;f++){if(t.mat[f]!==m)continue;const vs=[0,1,2].map(k=>t.f[f*3+k]),ps=vs.map(v=>[t.pos[v*3],t.pos[v*3+1],t.pos[v*3+2]]);
    const e1=ps[1].map((x,k)=>x-ps[0][k]),e2=ps[2].map((x,k)=>x-ps[0][k]),n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]].map(Math.abs),ax=n[0]>n[1]&&n[0]>n[2]?0:n[1]>n[2]?1:2;
    const jit=.95+.1*((f*7919%97)/97);   // facets differ a touch, like hand-painted low-poly
    for(let k=0;k<3;k++){P_.push(...ps[k]);C_.push(s2l(t.col[f*3]/255)*jit,s2l(t.col[f*3+1]/255)*jit,s2l(t.col[f*3+2]/255)*jit);for(let j=0;j<4;j++){SI.push(t.si[vs[k]*4+j]);SW.push(t.sw[vs[k]*4+j])}
      const a=ax===0?[ps[k][2],ps[k][1]]:ax===1?[ps[k][0],ps[k][2]]:[ps[k][0],ps[k][1]];UV.push(a[0]/.2,a[1]/.2)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P_,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C_,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(UV,2));
  g.setAttribute('skinIndex',new THREE.Uint8BufferAttribute(SI,4));g.setAttribute('skinWeight',new THREE.Uint8BufferAttribute(SW,4,true));g.computeVertexNormals();
  const n0=t.mat.reduce((a,m)=>a+(m===0),0);g.addGroup(0,n0*3,0);g.addGroup(n0*3,(t.nF-n0)*3,1);g.computeBoundingSphere();
  const ig=inkGeo(g);ig.setAttribute('inkN',ig.attributes.normal);ig.setAttribute('skinIndex',g.attributes.skinIndex);ig.setAttribute('skinWeight',g.attributes.skinWeight);
  const mats=[toon(0xffffff,null,{vc:true,rim:.4}),toon(0xffffff,null,{vc:true,rim:.6})];mats.forEach(m=>m.skinning=true);const ink=pipInk(.0075);
  // the face patch for the eye drawings
  const hb=R.BON[2].p,E=new Float32Array(t.nE*3);for(let i=0;i<t.nE;i++){E[i*3]=t.E[i*3]-hb[0];E[i*3+1]=t.E[i*3+1]-hb[1];E[i*3+2]=t.E[i*3+2]-hb[2]}
  const eg=new THREE.BufferGeometry();eg.setAttribute('position',new THREE.BufferAttribute(E,3));eg.setAttribute('uv',new THREE.BufferAttribute(t.EU,2));eg.setIndex(Array.from(t.EF));
  return {g,ig,mats,ink,eg,face:bugFaceTex(),tris:t.nF,eyeTris:t.nEF}}
function makeTriBug(e,R){const T=BUG.t3,{bones,B}=bugBones(R.BON),root=new THREE.Group();
  const body=new THREE.SkinnedMesh(T.g,T.mats);body.add(bones[0]);body.updateMatrixWorld(true);const sk=new THREE.Skeleton(bones);body.bind(sk);root.add(body);
  const ink=new THREE.SkinnedMesh(T.ig,T.ink);ink.bind(sk,body.bindMatrix);root.add(ink);
  const tx=new THREE.CanvasTexture(T.face);tx.encoding=THREE.sRGBEncoding;tx.generateMipmaps=false;tx.minFilter=tx.magFilter=THREE.LinearFilter;tx.repeat.set(.25,.5);tx.offset.set(0,.5);
  const eyes=new THREE.Mesh(T.eg,painted(new THREE.MeshBasicMaterial({map:tx,alphaTest:.5,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})));B.head.add(eyes);
  root.position.set(e.x,e.y,e.z);root.scale.setScalar(BUG.k);return {root,B,body,ink,eyes,tx,face:{f:0,blink:BR(1.5,4),bt:-1},tris:T.tris*2+T.eyeTris}}
function bugFace(m,k){if(m.face.f===k)return;m.face.f=k;m.tx.offset.set((k%4)*.25,k<4?.5:0)}

/* ---- zone 4: the sculpted, baked Thornbug ---- */
function realBugGeo(R){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(R.pos,3));g.setAttribute('normal',new THREE.BufferAttribute(R.nrm,3));
  g.setAttribute('uv',new THREE.BufferAttribute(R.uv,2));g.setAttribute('uv2',new THREE.BufferAttribute(R.uv,2));g.setAttribute('skinIndex',new THREE.BufferAttribute(R.si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(R.sw,4,true));
  g.setIndex(new THREE.BufferAttribute(R.idx,1));g.computeBoundingSphere();
  // a glossy shell: a clear coat over the paint (the third channel of the soft-shadow map says how much), lit by the valley's own snapshot
  const X=BUG.tex,o={map:X.c,normalMap:X.n,aoMap:X.o,roughnessMap:X.o,roughness:1,metalness:0,envMapIntensity:1.05};
  const base=m4(o,{key:'bug',fx:sh=>{sh.fragmentShader=sh.fragmentShader.replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.clearcoat*=texture2D(roughnessMap,vUv).b;\nmaterial.clearcoatRoughness=.09;')}});
  const mat=new THREE.MeshPhysicalMaterial(Object.assign({clearcoat:1,clearcoatRoughness:.09},o));mat.defines=Object.assign(mat.defines||{},base.defines);mat.onBeforeCompile=base.onBeforeCompile;mat.customProgramCacheKey=()=>'z4bug';mat.skinning=true;
  return {g,mat,tris:R.nI}}
function makeRealBug(e,R){const Q=BUG.r4,{bones,B}=bugBones(R.BON),root=new THREE.Group();
  const body=new THREE.SkinnedMesh(Q.g,Q.mat);body.add(bones[0]);body.updateMatrixWorld(true);body.bind(new THREE.Skeleton(bones));body.castShadow=true;body.receiveShadow=true;root.add(body);
  root.position.set(e.x,e.y,e.z);root.scale.setScalar(BUG.k);return {root,B,body,tris:Q.tris}}

function makeBugs(){
  const R=(()=>{try{return parseBug()}catch(err){return null}})();
  try{if(bugPics()){VOX.g=VOX.g||{};BUG.vox={walkA:voxBug('walkA'),walkB:voxBug('walkB')};BUG.vox.vox=BUG.vox.walkA.vox;BUG.vox.surf=BUG.vox.walkA.n}}catch(err){BUG.vox=null}
  try{if(R)BUG.t3=triBugGeo(R)}catch(err){BUG.t3=null}
  try{if(R&&BUG.tex.c&&BUG.tex.n&&BUG.tex.o)BUG.r4=realBugGeo(R)}catch(err){BUG.r4=null}
  BUG.R=R;
  for(const e of EN){const k=zoneOf(e.a.z);let m=null;
    try{if(k===1&&BUG.vox)m=makeVoxBug(e);else if(k===2&&BUG.t3)m=makeTriBug(e,R);else if(k===3&&BUG.r4)m=makeRealBug(e,R)}catch(err){m=null}
    if(m){m.kind=k;e.m=m;e.yaw=e.f;e.o.m.visible=false;e.o.m.parent.add(m.root)}}
}
// every frame, for a live Thornbug that has a model: face where it walks, walk, and (zone 2) take its light from the ground
function bugAnim(e,dt){const m=e.m;e.yaw+=angDiff(e.f,e.yaw)*Math.min(1,dt*9);m.root.position.set(e.x,e.y,e.z);m.root.rotation.y=e.yaw;
  if(m.kind===1){const p=Math.floor(e.t*5)%2?'walkB':'walkA';if(p!==m.cur){m.fr[m.cur].visible=false;m.fr[p].visible=true;m.cur=p}
    if(z2){const ins=z2.insAt(e.x,e.z),sv=ins?0:z2.sunVis(e.x,e.y+.45,e.z),a=[AMB2[0],AMB2[1],AMB2[2]].map(v=>v*(ins?lerp(.7,.42,ins):1)),k=Math.min(1,dt*6);
      for(const l of LIGHTS2){const d2=(l.x-e.x)**2+(l.y-e.y-.4)**2+(l.z-e.z)**2;if(d2<l.r*l.r*9){const c=1-Math.sqrt(d2)/(l.r*3),w=.8*c*c/(1+d2/(l.r*l.r)*1.4);a[0]+=l.c[0]*w;a[1]+=l.c[1]*w;a[2]+=l.c[2]*w}}
      m.sv=lerp(m.sv,sv,k);m.amb=m.amb.map((v,q)=>lerp(v,a[q],k));m.mat.uniforms.uAmb.value.set(m.amb[0],m.amb[1],m.amb[2]);m.mat.uniforms.uSun.value.set(Math.max(0,SUNC2[0]*1.18-AMB2[0])*m.sv,Math.max(0,SUNC2[1]*1.18-AMB2[1])*m.sv,Math.max(0,SUNC2[2]*1.1-AMB2[2])*m.sv)}}
  else{bugPose(m.B,e.t*2*PI*2.4,1,elapsed+e.a.x);
    if(m.kind===2){const f=m.face,near=(P.x-e.x)**2+(P.z-e.z)**2<4.5*4.5;f.blink-=dt;if(f.blink<=0){f.bt=.13;f.blink=BR(2,5)}f.bt-=dt;bugFace(m,f.bt>0?1:near?2:0)}}
  // a tip, the first time Pip comes close to one in each zone
  if(!BUG.tip[m.kind]&&zone===m.kind&&playing&&(P.x-e.x)**2+(P.z-e.z)**2<36){BUG.tip[m.kind]=1;say(BUGSAY[m.kind]())}}
const BUGSAY=[null,
  ()=>`This Thornbug is a voxel model too: ${BUG.vox.vox.toLocaleString()} little cubes carved out of its own pictures, one model for each walk picture, swapped like a flipbook. Only the ${BUG.vox.surf.toLocaleString()} outside cubes are drawn. Honest note: the PS1 never drew voxels. Late-90s PC games did.`,
  ()=>`This Thornbug is ${BUG.t3.tris.toLocaleString()} flat triangles, cut that coarse on purpose, plus an inside-out ink outline. Its eyes are drawings swapped on its face: grumpy, blinking, and cross when Pip gets close.`,
  ()=>`This Thornbug was sculpted at ${(BUG.R.sculpt/1e6).toFixed(1)} million triangles: every plate, dent and spike. That was baked onto a ${BUG.r4.tris.toLocaleString()}-triangle model with ${BUG.R.BON.length} bones to walk its four legs. A clear coat over the paint makes the shell shine.`];
// stomped: each era breaks its Thornbug its own way
function bugStomp(e){const m=e.m;
  if(!m){if(zone===2)fx3('poof',e.x,e.y+.6,e.z);else fx(['poof_1','poof_2','poof_3'],e.x,e.y+.6,e.z,1.6,.45);return}
  if(m.kind===1){m.root.visible=false;voxBurst(e)}
  else BUG.dying.push({e,t:0,k:m.kind,done:false});
  if(m.kind===2){for(let k=0;k<7;k++){const a=k/7*PI*2+Q3(0,.5);puff3(e.x+Math.cos(a)*.3,e.y+.15,e.z+Math.sin(a)*.3,{vx:Math.cos(a)*2.4,vz:Math.sin(a)*2.4,vy:.5,s0:.14,s1:Q3(.34,.5),life:.45,cell:k%2,c:[1,1,1]})}bugFace(m,4)}}   // a cartoon thump ring
// zone 2: the bug falls apart into its own cubes, which tumble and bounce
function voxBurst(e){const m=e.m,M=BUG.vox[m.cur],step=Math.max(1,Math.floor(M.surf.length/70)),pick=[];for(let i=0;i<M.surf.length;i+=step)pick.push(M.surf[i]);
  const mat=ps1('__white',[1,1,1],8,THREE.FrontSide,{vc:false});mat.uniforms.uAmb=m.mat.uniforms.uAmb;mat.uniforms.uSun=m.mat.uniforms.uSun;
  const s=M.s,geo=new THREE.BoxGeometry(s,s,s),mesh=new THREE.InstancedMesh(geo,mat,pick.length),col=new THREE.Color(),c=Math.cos(e.yaw),sn=Math.sin(e.yaw);mesh.frustumCulled=false;
  const P_=pick.map((q,n)=>{mesh.setColorAt(n,col.setRGB(q[3],q[4],q[5]));const K=BUG.k,lx=(q[0]+s/2)*K,ly=(q[1]+s/2)*K,lz=(q[2]+s/2)*K,x=e.x+lx*c+lz*sn,z=e.z-lx*sn+lz*c,y=e.y+ly,dx=x-e.x,dz=z-e.z,l=Math.hypot(dx,dz)||1,sp=BR(1.4,3.4);
    return {x,y,z,vx:dx/l*sp,vy:BR(2.5,6.5)+ly*4,vz:dz/l*sp,ax:BR(-9,9),az:BR(-9,9),rx:0,rz:0,g:e.y,sc:BR(1.4,2.1)*BUG.k}});   // chunks of a few blocks each
  mesh.visible=false;scene.add(mesh);BUG.fx.push({kind:1,mesh,P:P_,t:0,life:1.6,s})}
// zone 4: the shell cracks into glossy shards that fly, bounce and settle, in a burst of dust
function realBurst(e){const m=e.m;m.root.visible=false;
  if(!BUG.shardG){const g=new THREE.OctahedronGeometry(.05,0);g.scale(1,.38,.8);BUG.shardG=g;BUG.shardM=m4({color:0xffffff,roughness:.16,metalness:0,envMapIntensity:1},{key:'shard'})}
  const n=26,mesh=new THREE.InstancedMesh(BUG.shardG,BUG.shardM,n),col=new THREE.Color();mesh.castShadow=true;mesh.frustumCulled=false;const P_=[];
  for(let i=0;i<n;i++){const a=i/n*PI*2+BR(-.2,.2),up=BR(.2,1),sp=BR(1.6,3.6),sh=i%5!==0;col.setRGB(...(sh?[.025,.075,.025]:[.8,.22,.03]));mesh.setColorAt(i,col);
    P_.push({x:e.x+Math.sin(a)*.2,y:e.y+.25+up*.25,z:e.z+Math.cos(a)*.2,vx:Math.sin(a)*sp,vy:BR(3,6.5),vz:Math.cos(a)*sp,ax:BR(-12,12),az:BR(-12,12),rx:BR(0,6),rz:BR(0,6),g:e.y,sc:BR(.6,1.4)})}
  mesh.visible=false;scene.add(mesh);BUG.fx.push({kind:3,mesh,P:P_,t:0,life:2.2,s:1});
  if(!IMG.bug_dust){const c=mk(64,64),g=c.getContext('2d'),r=g.createRadialGradient(32,32,1,32,32,31);r.addColorStop(0,'rgba(255,255,255,.9)');r.addColorStop(.45,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);IMG.bug_dust=c}
  const D=[];for(let i=0;i<20;i++){const a=i/20*PI*2+BR(0,.4),sp=BR(1.2,3),o=bb('bug_dust',e.x,e.y+.15,e.z,BR(.3,.55),{kind:'full',soft:true,center:true});o.m.material.color.setRGB(.74,.62,.46);o.m.material.depthWrite=false;
    D.push({o,x:e.x+Math.sin(a)*.22,y:e.y+BR(.08,.3),z:e.z+Math.cos(a)*.22,vx:Math.sin(a)*sp,vz:Math.cos(a)*sp,vy:BR(.15,.7),h0:o.h})}   // soft dust, kicked out low and settling
  BUG.fx.push({kind:4,D,t:0,life:1.5})}
function bugStars(e){const G=new THREE.Group(),sh=new THREE.Shape();for(let i=0;i<10;i++){const a=i/10*PI*2,r=i%2?.035:.085;sh[i?'lineTo':'moveTo'](Math.sin(a)*r,Math.cos(a)*r)}
  const g=new THREE.ExtrudeGeometry(sh,{depth:.02,bevelEnabled:false});g.translate(0,0,-.01);const mt=toon(0xffd23f,null,{rim:.6});mt.emissive=new THREE.Color(.25,.18,0);
  for(let i=0;i<3;i++){const s=new THREE.Mesh(g,mt);s.add(new THREE.Mesh(olGeo(g,.012),OLM));G.add(s)}G.position.set(e.x,e.y,e.z);scene.add(G);return G}
function updateBugFX(dt){
  for(let i=BUG.dying.length-1;i>=0;i--){const d=BUG.dying[i],e=d.e,m=e.m;d.t+=dt;const t=d.t;
    if(d.k===2){// squash flat, see stars, then pop in a puff of ink and smoke
      const sq=t<.1?t/.1:1,pop=t>.78?Math.min(1,(t-.78)/.12):0;m.root.scale.set((1+.35*sq)*(1-pop)*BUG.k,Math.max(.02,(1-.65*sq)*(1-pop))*BUG.k,(1+.35*sq)*(1-pop)*BUG.k);
      if(t>.16)bugFace(m,3);if(!d.st&&t>.08)d.st=bugStars(e);
      if(d.st){d.st.children.forEach((s,k)=>{const a=t*7+k*PI*2/3;s.position.set(Math.sin(a)*.38,.5+Math.sin(t*9+k)*.03,Math.cos(a)*.38);s.rotation.y=t*9;s.scale.setScalar(Math.min(1,(t-.08)/.1)*(1-pop))})}
      if(t>.78&&!d.poof){d.poof=true;fx3('poof',e.x,e.y+.35,e.z)}
      if(t>.92){m.root.visible=false;if(d.st){scene.remove(d.st);d.st=null}BUG.dying.splice(i,1)}}
    else if(d.k===3){// a quick squash, then the shell breaks apart
      const sq=Math.min(1,t/.08);m.root.scale.set((1+.18*sq)*BUG.k,(1-.4*sq)*BUG.k,(1+.18*sq)*BUG.k);if(t>=.08){BUG.dying.splice(i,1);realBurst(e)}}}
  for(let i=BUG.fx.length-1;i>=0;i--){const f=BUG.fx[i];f.t+=dt;const end=f.t>=f.life;
    if(f.kind===4){const k=f.t/f.life;for(const p of f.D){const dg=Math.max(0,1-3*dt);p.vx*=dg;p.vz*=dg;p.vy*=Math.max(0,1-1.5*dt);p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.o.m.position.set(p.x,p.y,p.z);const s=p.h0*(1+k*2.4);p.o.m.scale.set(s*asp(p.o.name),s,1);p.o.m.material.opacity=Math.max(0,.55*Math.pow(1-k,1.4)*Math.min(1,f.t*12));if(end)removeBB(p.o)}if(end)BUG.fx.splice(i,1);continue}
    const Mx=new THREE.Matrix4(),q=new THREE.Quaternion(),E=new THREE.Euler(),v=new THREE.Vector3(),sc=new THREE.Vector3(),fade=clamp((f.life-f.t)/.45,0,1);
    f.P.forEach((p,n)=>{if(dt>0){p.vy-=18*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.rx+=p.ax*dt;p.rz+=p.az*dt;
        if(p.y<p.g+.012){p.y=p.g+.012;if(p.vy<0)p.vy*=-.32;p.vx*=.62;p.vz*=.62;p.ax*=.6;p.az*=.6;if(Math.abs(p.vy)<.6)p.vy=0}}
      Mx.compose(v.set(p.x,p.y,p.z),q.setFromEuler(E.set(p.rx,0,p.rz)),sc.setScalar((p.sc||1)*fade));f.mesh.setMatrixAt(n,Mx)});
    f.mesh.instanceMatrix.needsUpdate=true;f.mesh.visible=true;if(end){scene.remove(f.mesh);if(f.kind===1)f.mesh.geometry.dispose();BUG.fx.splice(i,1)}}
}
// zone 4's triangle budget: the Thornbugs it will draw this frame (and their shadows) are counted before the grass is shared out
function bugBudget(){let t=0;if(!BUG.r4)return 0;const fr=BUG.fr;fr.setFromProjectionMatrix(BUG.pm.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
  for(const e of EN){const m=e.m;if(!m||m.kind!==3||!m.root.visible||!m.root.parent.visible)continue;BUG.sp.center.set(e.x,e.y+.3,e.z);BUG.sp.radius=.6;if(fr.intersectsSphere(BUG.sp))t+=m.tris;if(Math.hypot(e.x-Z4.sh.c.x,e.z-Z4.sh.c.z)<Z4.sh.R+1)t+=m.tris}
  for(const f of BUG.fx)if(f.kind===3)t+=f.P.length*8*2;return BUG.T=t}
