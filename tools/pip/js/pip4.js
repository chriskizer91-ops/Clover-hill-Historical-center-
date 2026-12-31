/* ---------------- Zone 4 Pip: properly modelled ----------------
   Sculpted in code first as a very detailed model (about 1.9 million triangles: fur clumps, knitted scarf, leather grain), then
   that detail was "baked" (copied) onto this lighter game model as pictures: colour, bumps (a normal map) and soft shadow in the creases.
   He has a skeleton of 24 bones, so he bends smoothly instead of moving in stiff pieces, and fur made of 7 see-through shells.
   The model is packed into one picture file (assets/sw/pip4_mesh.png); if it can't be read, the older built-from-shapes Pip is used. */
const PIP4={raw:null,tex:{}};
function readDataPNG(img){   // read a picture's bytes exactly, with no colour correction (a WebGL texture read back)
  const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const gl=c.getContext('webgl',{premultipliedAlpha:false,antialias:false});if(!gl)return null;
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
  const px=new Uint8Array(img.width*img.height*4);gl.readPixels(0,0,img.width,img.height,gl.RGBA,gl.UNSIGNED_BYTE,px);const ext=gl.getExtension('WEBGL_lose_context');ext&&ext.loseContext();
  const out=new Uint8Array(img.width*img.height*3);for(let i=0,j=0;i<px.length;i+=4){out[j++]=px[i];out[j++]=px[i+1];out[j++]=px[i+2]}
  const n=out[0]|out[1]<<8|out[2]<<16|out[3]<<24;if(n<=8||n>out.length-4)return null;const d=out.subarray(4,4+n);let s=0;for(let i=0;i<n-4;i++)s=(s+d[i])>>>0;
  const ck=(d[n-4]|d[n-3]<<8|d[n-2]<<16|d[n-1]<<24)>>>0;return s===ck&&String.fromCharCode(d[0],d[1],d[2],d[3])==='PIP4'?d:null}
function loadPip4(){
  const one=(n,f)=>new Promise(res=>{const im=new Image();im.onload=()=>{try{f(im)}catch(e){}res()};im.onerror=()=>res();im.src='assets/sw/'+n});
  const T=(im,srgb)=>{const t=new THREE.Texture(im);t.needsUpdate=true;t.anisotropy=4;if(srgb)t.encoding=THREE.sRGBEncoding;return t};
  return Promise.all([one('pip4_mesh.png',im=>{PIP4.raw=readDataPNG(im)}),one('pip4_color.jpg',im=>{PIP4.tex.c=T(im,true)}),one('pip4_normal.jpg',im=>{PIP4.tex.n=T(im)}),one('pip4_orm.jpg',im=>{PIP4.tex.o=T(im)})]);
}
function makePip4(){
  const d=PIP4.raw,X=PIP4.tex;if(!d||!X.c||!X.n||!X.o)return null;
  const dv=new DataView(d.buffer,d.byteOffset,d.byteLength);let o=4;const u32=()=>{const v=dv.getUint32(o,true);o+=4;return v},f32=()=>{const v=dv.getFloat32(o,true);o+=4;return v};
  u32();const nV=u32(),nI=u32(),sV=u32(),sI=u32(),lo=[f32(),f32(),f32()],sz=[f32(),f32(),f32()],nB=u32(),BON=[];
  for(let i=0;i<nB;i++){const par=dv.getInt32(o,true);o+=4;BON.push({par,p:[f32(),f32(),f32()]})}
  const take=(Ctor,n)=>{const bytes=n*Ctor.BYTES_PER_ELEMENT,b=new Uint8Array(bytes);b.set(d.subarray(o,o+bytes));o+=bytes;return new Ctor(b.buffer)};
  const pos=(n)=>{const q=take(Uint16Array,n*3),p=new Float32Array(n*3);for(let i=0;i<n*3;i++)p[i]=lo[i%3]+q[i]/65535*sz[i%3];return p};
  const nrm=(n)=>{const q=take(Uint8Array,n*3),p=new Float32Array(n*3);for(let i=0;i<n*3;i++)p[i]=(q[i]-128)/127;return p};
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos(nV),3));g.setAttribute('normal',new THREE.BufferAttribute(nrm(nV),3));
  const uvq=take(Uint16Array,nV*2),uv=new Float32Array(nV*2);for(let i=0;i<nV*2;i++)uv[i]=uvq[i]/65535;g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setAttribute('uv2',new THREE.BufferAttribute(uv,2));
  g.setAttribute('skinIndex',new THREE.BufferAttribute(take(Uint8Array,nV*4),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(take(Uint8Array,nV*4),4,true));g.setIndex(new THREE.BufferAttribute(take(Uint16Array,nI*3),1));
  const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.BufferAttribute(pos(sV),3));sg.setAttribute('normal',new THREE.BufferAttribute(nrm(sV),3));
  sg.setAttribute('color',new THREE.BufferAttribute(take(Uint8Array,sV*3),3,true));sg.setAttribute('fur',new THREE.BufferAttribute(take(Uint8Array,sV),1,true));
  sg.setAttribute('skinIndex',new THREE.BufferAttribute(take(Uint8Array,sV*4),4));sg.setAttribute('skinWeight',new THREE.BufferAttribute(take(Uint8Array,sV*4),4,true));sg.setIndex(new THREE.BufferAttribute(take(Uint16Array,sI*3),1));
  // the skeleton
  const bones=BON.map(()=>new THREE.Bone());BON.forEach((b,i)=>{const pp=b.par>=0?BON[b.par].p:[0,0,0];bones[i].position.set(b.p[0]-pp[0],b.p[1]-pp[1],b.p[2]-pp[2]);if(b.par>=0)bones[b.par].add(bones[i])});
  const NAMES4='root hips spine chest head earL earR armL handL armR handR legL shinL footL legR shinR footR tail0 tail1 tail2 tail3 tail4 scarf bag'.split(' '),BN={};NAMES4.forEach((n,i)=>BN[n]=bones[i]);
  const clip=new THREE.Plane(new THREE.Vector3(0,-1,0),1e6);
  // skin that lets light in a little (red light travels furthest under fur and skin), and fur that catches light at its edges
  const soft=sh=>{sh.fragmentShader=sh.fragmentShader.replace('reflectedLight.directDiffuse += ( 1.0 - clearcoatDHR ) * irradiance * BRDF_Diffuse_Lambert( material.diffuseColor );',
    `{float wr=dot(geometry.normal,directLight.direction);vec3 wI=directLight.color*clamp((wr+.55)/1.55,0.,1.);
#ifndef PHYSICALLY_CORRECT_LIGHTS
wI*=PI;
#endif
reflectedLight.directDiffuse+=(1.0-clearcoatDHR)*mix(irradiance,wI,vec3(.42,.2,.1))*BRDF_Diffuse_Lambert(material.diffuseColor);}`)
    .replace('#include <aomap_fragment>','#include <aomap_fragment>\n#ifdef USE_AOMAP\nreflectedLight.directDiffuse*=mix(1.,ambientOcclusion,.55);\n#endif')
    .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.)*.22;')};
  const mat=new THREE.MeshPhysicalMaterial({map:X.c,normalMap:X.n,aoMap:X.o,roughnessMap:X.o,metalnessMap:X.o,roughness:1,metalness:1,envMapIntensity:.85,clippingPlanes:[clip]});
  mat.sheen=new THREE.Color(.32,.22,.16);mat.onBeforeCompile=soft;
  const root=new THREE.Group(),rig=new THREE.Group();root.add(rig);scene.add(root);
  const body=new THREE.SkinnedMesh(g,mat);body.add(bones[0]);body.updateMatrixWorld(true);const skel=new THREE.Skeleton(bones);body.bind(skel);
  body.castShadow=true;body.receiveShadow=true;body.frustumCulled=false;rig.add(body);
  // fur: the furry parts drawn 7 more times, each a little further out, each with fewer hairs (shell fur, as in modern games)
  const NS=7,LEN=.013,shells=[];
  for(let k=1;k<=NS;k++){const L=k/NS,m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85,metalness:0,envMapIntensity:.7,clippingPlanes:[clip]});
    m.onBeforeCompile=sh=>{sh.uniforms.uL={value:L};
      sh.vertexShader='attribute float fur;varying float vFur;varying vec3 vRest;uniform float uL;\n'+sh.vertexShader.replace('#include <skinning_vertex>',`#include <skinning_vertex>\ntransformed+=normalize(objectNormal)*(uL*${LEN.toFixed(4)}*fur-.0015);vFur=fur;vRest=position*330.;`);
      sh.fragmentShader='varying float vFur;varying vec3 vRest;uniform float uL;\nfloat h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}\n'+sh.fragmentShader.replace('#include <alphatest_fragment>',
       `{vec3 c=floor(vRest),f=fract(vRest)-.5;float h=h3(c),r=length(f.xy+f.yz*.5);if(vFur<.06||h<uL*.85||r>.62-uL*.42)discard;diffuseColor.rgb*=mix(.62,1.12,uL)*mix(.9,1.08,h);}`)
       .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.)*.3*uL;')};
    const s=new THREE.SkinnedMesh(sg,m);s.bind(skel,body.bindMatrix);s.receiveShadow=true;s.frustumCulled=false;rig.add(s);shells.push(s)}
  root.visible=false;
  const tris=nI+sI*NS;
  const B=BN,ST={run:0,air:0,t:0,twitch:3,tw:0};
  const f={root,rig,body,head:B.head,tris,baseTris:nI,shellTris:sI*NS,style:'real',sculpt:1905148,bones:nB,
    reveal(L){clip.normal.set(0,-1,0);clip.constant=L},vanish(L){clip.normal.set(0,1,0);clip.constant=-L},full(){this.reveal(1e6)},
    anim(){  // three poses (stand, run, jump), mixed by how fast he moves and whether he is in the air
      const spd=Math.hypot(P.vx,P.vz),dt=Math.min(.05,Math.max(0,elapsed-ST.t));ST.t=elapsed;
      ST.run+=(clamp(spd/4.5,0,1)-ST.run)*Math.min(1,dt*10);ST.air+=((P.ground?0:1)-ST.air)*Math.min(1,dt*(P.ground?14:8));
      const r=ST.run*(1-ST.air),a=ST.air,i=(1-ST.run)*(1-ST.air),ph=P.anim*2.25,s=Math.sin(ph),c=Math.cos(ph),t=elapsed;
      ST.twitch-=dt;if(ST.twitch<0){ST.twitch=2.5+Math.random()*4;ST.tw=1}ST.tw=Math.max(0,ST.tw-dt*5);
      const set=(b,x,y,z)=>b.rotation.set(x,y,z);
      const br=Math.sin(t*2.2);
      set(B.hips,0,r*s*.12,0);B.hips.position.y=.3+r*(Math.abs(c)*.035-.015)+i*br*.003-a*.02;
      set(B.spine,r*.1+i*br*.015-a*.05,-r*s*.08,0);set(B.chest,r*.12+i*br*.02-a*.1,-r*s*.1,0);
      set(B.head,-r*.14+i*Math.sin(t*1.3)*.04+a*-.1,r*s*.12+i*Math.sin(t*.7)*.12,i*Math.sin(t*.9)*.05);
      set(B.earL,-r*.35-a*.25+i*ST.tw*.3,0,i*ST.tw*.25-a*.1);set(B.earR,-r*.35-a*.25,0,a*.1);
      // arms: swing when running, up in a cheer when jumping (like his jump picture), a little sway standing
      set(B.armL,r*s*.9+i*br*.03-a*.3,0,.12*i+r*.25+a*2.35);set(B.armR,-r*s*.9-i*br*.03-a*.3,0,-.12*i-r*.25-a*2.35);
      set(B.handL,-r*.3-a*.2,0,a*.3);set(B.handR,-r*.3-a*.2,0,-a*.3);
      // legs: stride with a knee bend while the leg swings forward; tucked in the air
      const kL=Math.max(0,c)*1.25,kR=Math.max(0,-c)*1.25;
      set(B.legL,-r*s*.95-a*1.0,0,0);set(B.shinL,r*kL+a*1.4,0,0);set(B.footL,-r*kL*.4-a*.4,0,0);
      set(B.legR,r*s*.95-a*.35,0,0);set(B.shinR,r*kR+a*.7,0,0);set(B.footR,-r*kR*.4-a*.2,0,0);
      // tail: a lazy sway standing, a swish running, up in the air
      for(let k=0;k<5;k++){const bn=B['tail'+k];set(bn,(-.08*r-.25*a+ (k?.0:0))*(k?1:.6),(i*Math.sin(t*1.6-k*.6)*.16+r*Math.sin(ph-k*.7)*.22),0)}
      set(B.scarf,(r*.85+a*1.0)+r*Math.sin(t*15)*.12+i*Math.sin(t*2)*.03,r*Math.sin(t*9)*.15,-a*.4);
      set(B.bag,r*Math.sin(ph*2)*.18-a*.25,0,r*.08-a*.12);
      rig.position.y=0;root.position.set(P.x,P.y,P.z);root.rotation.y=P.f}};
  return f;
}
