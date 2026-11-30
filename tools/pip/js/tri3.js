/* ---------------- Zone 3 Pip: a faceted "triangle" Pip ----------------
   The same Pip as zone 4, cut down to about 2,800 flat triangles on purpose: the facets are the style (his reference picture).
   Each facet is one colour taken from his own fur, scarf and boot textures; the game's 3-step cel shading, ink outline and
   swappable eye drawings sit on top, like a GameCube cartoon hero. He shares zone 4's skeleton, so he bends rather than breaks. */
const PIP3={raw:null};
function grayTex(src,dst,mean=.86){if(IMG[dst])return dst;const c=IMG[src],w=c.width,h=c.height,o=mk(w,h),g=o.getContext('2d');g.drawImage(c,0,0);const d=g.getImageData(0,0,w,h),p=d.data;let s=0;for(let i=0;i<p.length;i+=4)s+=p[i]*.3+p[i+1]*.59+p[i+2]*.11;s/=p.length/4;
  for(let i=0;i<p.length;i+=4){const l=(p[i]*.3+p[i+1]*.59+p[i+2]*.11)/s,v=clamp(255*mean*(1+(l-1)*.55),0,255);p[i]=p[i+1]=p[i+2]=v}g.putImageData(d,0,0);IMG[dst]=o;return dst}
function pipInk(th){   // the ink line: the model again, inside out, pushed out along its smoothed normals, skinned like the model
  return new THREE.ShaderMaterial({side:THREE.BackSide,skinning:true,clipping:true,uniforms:celU({}),defines:{THICK:th.toFixed(4)},
    vertexShader:`#include <common>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
attribute vec3 inkN;varying float vD;
void main(){
#include <skinbase_vertex>
vec3 objectNormal=inkN;
#include <skinnormal_vertex>
vec3 transformed=position;
#include <skinning_vertex>
vec4 w=modelMatrix*vec4(transformed,1.);vec3 wn=normalize(mat3(modelMatrix)*objectNormal);float d=distance(cameraPosition,w.xyz);
w.xyz+=wn*THICK*clamp(d*.11,1.,3.2);vec4 mvPosition=viewMatrix*w;
#include <clipping_planes_vertex>
vD=-mvPosition.z;gl_Position=projectionMatrix*mvPosition;}`,
    fragmentShader:`uniform vec3 uFogC;uniform float uFogN;uniform float uFogF;varying float vD;
#include <clipping_planes_pars_fragment>
void main(){
#include <clipping_planes_fragment>
gl_FragColor=vec4(mix(vec3(.105,.075,.07),uFogC,smoothstep(uFogN,uFogF,vD)*.9),${DOFA});}`})}
function pipBones(BON){const bones=BON.map(()=>new THREE.Bone());BON.forEach((b,i)=>{const pp=b.par>=0?BON[b.par].p:[0,0,0];bones[i].position.set(b.p[0]-pp[0],b.p[1]-pp[1],b.p[2]-pp[2]);if(b.par>=0)bones[b.par].add(bones[i])});
  const BN={};'root hips spine chest head earL earR armL handL armR handR legL shinL footL legR shinR footR tail0 tail1 tail2 tail3 tail4 scarf bag'.split(' ').forEach((n,i)=>BN[n]=bones[i]);return{bones,BN}}
function makeTriPip(){
  const d=PIP3.raw;if(!d||!PIP4.BON)return null;
  const dv=new DataView(d.buffer,d.byteOffset,d.byteLength);let o=4;const u32=()=>{const v=dv.getUint32(o,true);o+=4;return v},f32=()=>{const v=dv.getFloat32(o,true);o+=4;return v};
  const nG=u32(),lo=[f32(),f32(),f32()],sz=[f32(),f32(),f32()];const take=(C,n)=>{const b=new Uint8Array(n*C.BYTES_PER_ELEMENT);b.set(d.subarray(o,o+b.length));o+=b.length;return new C(b.buffer)};
  const P_=[],C_=[],SI=[],SW=[],UV=[],groups=[];let tri=0;const s2l=c=>c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4);
  const fur=[];   // the fur facets, kept for the face drawings
  for(let gi=0;gi<nG;gi++){const mat=u32(),nV=u32(),nF=u32(),q=take(Uint16Array,nV*3),f=take(Uint16Array,nF*3),fc=take(Uint8Array,nF*3),si=take(Uint8Array,nV*4),sw=take(Uint8Array,nV*4);
    const start=P_.length/3;
    for(let t=0;t<nF;t++){const vs=[f[t*3],f[t*3+1],f[t*3+2]].map(v=>[lo[0]+q[v*3]/65535*sz[0],lo[1]+q[v*3+1]/65535*sz[1],lo[2]+q[v*3+2]/65535*sz[2]]);
      const e1=vs[1].map((x,k)=>x-vs[0][k]),e2=vs[2].map((x,k)=>x-vs[0][k]),n=[e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]],an=n.map(Math.abs),ax=an[0]>an[1]&&an[0]>an[2]?0:an[1]>an[2]?1:2;
      const jit=.96+.08*((t*7919%97)/97);   // facets differ a touch, like hand-painted low-poly
      for(let k=0;k<3;k++){const v=f[t*3+k];P_.push(...vs[k]);C_.push(s2l(fc[t*3]/255)*jit,s2l(fc[t*3+1]/255)*jit,s2l(fc[t*3+2]/255)*jit);for(let j=0;j<4;j++){SI.push(si[v*4+j]);SW.push(sw[v*4+j])}
        const a=ax===0?[vs[k][2],vs[k][1]]:ax===1?[vs[k][0],vs[k][2]]:[vs[k][0],vs[k][1]];UV.push(a[0]/.22,a[1]/.22)}
      if(mat===0)fur.push(vs)}
    groups.push([start,nF*3,mat]);tri+=nF}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P_,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C_,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(UV,2));
  g.setAttribute('skinIndex',new THREE.Uint8BufferAttribute(SI,4));g.setAttribute('skinWeight',new THREE.Uint8BufferAttribute(SW,4,true));g.computeVertexNormals();   // not shared corners, so every facet is flat
  const MATS=[0,1,2,3,4].map(m=>null);for(const [s,c,m] of groups)g.addGroup(s,c,m);
  const clip=new THREE.Plane(new THREE.Vector3(0,-1,0),1e6),ink=new THREE.Plane(new THREE.Vector3(0,-1,0),1e6);
  const detail=[grayTex('sw_fur','g_fur'),grayTex('sw_scarf','g_scarf'),grayTex('sw_boot','g_boot'),null,null];
  const mats=detail.map((n,i)=>{const m=toon(0xffffff,n,{vc:true,rim:i===3?.7:.4});m.skinning=true;m.clippingPlanes=[clip];if(i===3){m.emissive=new THREE.Color(.16,.1,.0)}return m});
  const {bones,BN}=pipBones(PIP4.BON);
  const root=new THREE.Group(),rig=new THREE.Group();root.add(rig);scene.add(root);
  const body=new THREE.SkinnedMesh(g,mats);body.add(bones[0]);body.updateMatrixWorld(true);const skel=new THREE.Skeleton(bones);body.bind(skel);body.frustumCulled=false;rig.add(body);
  const ig=inkGeo(g);ig.setAttribute('inkN',ig.attributes.normal);ig.setAttribute('skinIndex',g.attributes.skinIndex);ig.setAttribute('skinWeight',g.attributes.skinWeight);
  const im=pipInk(.0085);im.clippingPlanes=[ink];const inkM=new THREE.SkinnedMesh(ig,im);inkM.bind(skel,body.bindMatrix);inkM.frustumCulled=false;rig.add(inkM);
  // the face: his swappable eye drawings (and a mouth, brows and blush) painted onto the facets at the front of his head
  const hb=PIP4.BON[4].p,FP=[],FU=[],MU=[];
  for(const vs of fur){const cx=(vs[0][0]+vs[1][0]+vs[2][0])/3,cy=(vs[0][1]+vs[1][1]+vs[2][1])/3,cz=(vs[0][2]+vs[1][2]+vs[2][2])/3;
    const e1=vs[1].map((x,k)=>x-vs[0][k]),e2=vs[2].map((x,k)=>x-vs[0][k]),nz=(e1[0]*e2[1]-e1[1]*e2[0])/Math.hypot(e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]);
    if(cz<.02||cy<.76||cy>1.13||Math.abs(cx)>.29||nz<.12)continue;
    for(const v of vs){FP.push(v[0]-hb[0],v[1]-hb[1],v[2]-hb[2]+.002);FU.push(.5+v[0]*1.746,.39+(v[1]-.935)*2.8);MU.push(.5+v[0]*1.6,.5+(v[1]-.9)*1.6)}}
  const fgeo=new THREE.BufferGeometry();fgeo.setAttribute('position',new THREE.Float32BufferAttribute(FP,3));fgeo.setAttribute('uv',new THREE.Float32BufferAttribute(FU,2));
  const mgeo=fgeo.clone();mgeo.setAttribute('uv',new THREE.Float32BufferAttribute(MU,2));
  FACE3.tex=faceTex3();const deco=(tx)=>painted(new THREE.MeshBasicMaterial({map:tx,alphaTest:.5,transparent:false,clippingPlanes:[clip],polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));
  const mc=mk(256,256),mg=mc.getContext('2d'),U=(x,y)=>[(.5+x*1.6)*256,(1-(.5+(y-.9)*1.6))*256];
  mg.strokeStyle='#2b2118';mg.lineCap='round';mg.lineWidth=4.5;{const [x,y]=U(0,.85);mg.beginPath();mg.arc(x,y-9,13,PI*.2,PI*.8);mg.stroke()}
  for(const s of[-1,1]){const [bx,by]=U(s*.135,1.05);mg.lineWidth=5;mg.beginPath();mg.moveTo(bx-14,by+3*s*0+2);mg.quadraticCurveTo(bx,by-6,bx+14,by+2);mg.stroke();
    const [cx,cy]=U(s*.175,.862);const gr=mg.createRadialGradient(cx,cy,1,cx,cy,15);gr.addColorStop(0,'rgba(240,120,120,1)');gr.addColorStop(1,'rgba(240,120,120,0)');mg.fillStyle=gr;mg.globalAlpha=.9;
    for(const dx of[-5,0,5]){mg.fillStyle='rgba(235,110,110,1)';mg.beginPath();mg.ellipse(cx+dx,cy,2.2,5,.5,0,7);mg.fill()}mg.globalAlpha=1}
  const mtx=new THREE.CanvasTexture(mc);mtx.encoding=THREE.sRGBEncoding;
  const eyes=new THREE.Mesh(fgeo,deco(FACE3.tex)),mouth=new THREE.Mesh(mgeo,deco(mtx));BN.head.add(eyes,mouth);FACE3.mesh=eyes;tri+=FP.length/9*2;
  root.visible=false;const ST={run:0,air:0,t:0,twitch:3,tw:0};
  return {root,rig,body,head:BN.head,tris:tri,modelTris:g.attributes.position.count/3,style:'cel',
    reveal(L){clip.normal.set(0,-1,0);clip.constant=L;ink.normal.set(0,-1,0);ink.constant=L+.16},vanish(L){clip.normal.set(0,1,0);clip.constant=-L;ink.normal.set(0,1,0);ink.constant=-L},full(){this.reveal(1e6)},
    anim(){pipPose(BN,ST,rig,root)}};
}
