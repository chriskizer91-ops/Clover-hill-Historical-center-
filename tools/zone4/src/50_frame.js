// ---- every frame: the shadow picture follows Pip; each tree, rock and tuft is given its level of detail; the lake's mirror picture is drawn; the triangle budget is kept
const _r4=new THREE.Vector3(),_u4=new THREE.Vector3();Z4.fr=new THREE.Frustum();Z4.pm=new THREE.Matrix4();Z4.T=1.58e6;Z4.corr=14e4;Z4.shT=0;Z4.rfT=0;
Z4.light=function(px,py,pz,R){const d=SUN4;_r4.set(d.z,0,-d.x).normalize();_u4.crossVectors(d,_r4).normalize();const tx=2*R/sun.shadow.mapSize.x,a=Math.round((px*_r4.x+pz*_r4.z)/tx)*tx,b=Math.round((px*_u4.x+py*_u4.y+pz*_u4.z)/tx)*tx,c=px*d.x+py*d.y+pz*d.z;
  const cx=_r4.x*a+_u4.x*b+d.x*c,cy=_u4.y*b+d.y*c,cz=_r4.z*a+_u4.z*b+d.z*c;sun.target.position.set(cx,cy,cz);sun.position.set(cx+d.x*160,cy+d.y*160,cz+d.z*160);sun.target.updateMatrixWorld();
  const sc=sun.shadow.camera;if(sc.right!==R||sc.far!==330){sc.left=-R;sc.right=R;sc.top=R;sc.bottom=-R;sc.near=1;sc.far=330;sc.updateProjectionMatrix()}Z4.sh.c.set(cx,cy,cz);Z4.sh.R=R};
Z4.tick=function(dt){if(!Z4.ready||zone<2)return;Z[0].visible=zone!==3;const hd=zone===3&&HDR.ok;
  Z4U.sunC.value.set(sun.color.r,sun.color.g,sun.color.b).multiplyScalar(sun.intensity);Z4U.amb.value.set(hemi.color.r,hemi.color.g,hemi.color.b).multiplyScalar(hemi.intensity*(hd?1.9:1.35));Z4U.gnd.value.set(hemi.groundColor.r,hemi.groundColor.g,hemi.groundColor.b).multiplyScalar(hemi.intensity*(hd?1.5:1.1));
  if(hd){Z4U.fogC.value.set(FOG4.r,FOG4.g,FOG4.b);Z4U.fogS.value.set(FOG4S.r,FOG4S.g,FOG4S.b)}else{Z4U.fogC.value.set(.77,.87,.94);Z4U.fogS.value.set(1,.93,.8)}
  if(zone===3)Z4.light(P.x,P.y,P.z,Z4.sh.R);else Z4.light(0,9,G4-34,40);
  let t=0;if(Z4.detail)for(const c of Z4.cls)t+=c.shadow(Z4.sh.c,Z4.sh.R,_r4,_u4,P.x,P.z);Z4.shT=t+(Z4.detail?9*Z4.chunks[0].t1:0);
  if(Z4.fall&&zone===3){Z4.spr=(Z4.spr||0)-dt;if(Z4.spr<=0&&Math.hypot(P.x+46,P.z-(G4-101))<70){Z4.spr=.11;fx(['splash_1','splash_2'],-46+R(-1.5,1.5),10.5+R(0,.5),G4-102.3+R(-.4,.5),R(1.2,2),.55,{rise:.8,grow:.6})}}
  if(playing&&zone===3&&!ended){const wl=water4(P.x,G4-P.z),spd=Math.hypot(P.vx,P.vz);
    if(P.ground&&(wl<-90||P.y>wl+.05)){safeT-=dt;if(safeT<=0){safeT=.25;SAFE.push([P.x,P.y,P.z]);if(SAFE.length>6)SAFE.shift()}}
    if(wl>P.y+.08&&spd>2&&P.ground){Z4.wsp=(Z4.wsp||0)-dt;if(Z4.wsp<=0){Z4.wsp=.22;fx(['splash_1','splash_2'],P.x,wl+.15,P.z,.8,.3)}}
    if(wl>-90&&P.y<wl-.62){fx(['splash_1','splash_2'],P.x,wl+.4,P.z,1.6,.5);const s=SAFE[0];if(s){P.x=s[0];P.y=s[1];P.z=s[2];P.vx=P.vz=P.vy=0;P.inv=1.2;SAFE.length=1}else respawn()}}};
Z4.assign=function(cam,mode,T){const cp=cam.position,fr=Z4.fr;let pl=null;if(mode!==2){fr.setFromProjectionMatrix(Z4.pm.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));pl=fr.planes}
  const I=Z4.imp;I.n=0;let t=0;for(const c of Z4.cls)t+=c.run(cp.x,cp.y,cp.z,pl,mode,Z4.tl);I.flush();t+=I.n*2;
  for(const c of Z4.chunks){const far=mode!==0||Math.hypot(c.c.x-cp.x,c.c.z-cp.z)>100;c.a.visible=!far;c.b.visible=far;if(!pl||fr.intersectsSphere(c.a.geometry.boundingSphere))t+=far?c.t1:c.t0}
  // grass: full clumps near, thinner and simpler further out; the budget decides how thick
  const TT=Z4.gT,FR=[1,.6,.4],vis=[],lodOf=(d,g)=>d<15*g?0:d<15*g+28?1:d<15*g+80?2:-1;let base=0,gs=1;
  if(mode===0||mode===2){for(const c of Z4.cells){c.d=Math.hypot(c.x-cp.x,c.z-cp.z,(c.y-cp.y)*.6)-6;c.v=c.d<120&&(!pl||fr.intersectsBox(c.box))}
    if(mode===0){const B=g=>{let b=0;for(const c of Z4.cells)if(c.v){const l=lodOf(c.d,g);if(l>=0)b+=c.n*TT[l]*FR[l]}return b};let lo=.7,hi=2.9;gs=hi;base=B(hi);
      if((T-t)<base){for(let k=0;k<9;k++){const m=(lo+hi)/2;if(B(m)>T-t)hi=m;else lo=m}gs=lo;base=B(lo)}}}
  for(const c of Z4.cells){let l=-1;if(mode===0&&c.v)l=lodOf(c.d,gs);else if(mode===2&&c.d<30)l=2;for(let k=0;k<3;k++)c.ms[k].visible=k===l;if(l>=0)vis.push(c,l)}
  let q=mode===0?clamp((T-t)/Math.max(base,1),.08,1.7):.5;if(mode===0){Z4.q=q;Z4.gs=+gs.toFixed(2);if(Z4.wasMain){if(q<.7&&gs<=.75)Z4.tl=Math.max(.55,Z4.tl*.92);else if(Z4.tl<1&&q>=.85)Z4.tl=Math.min(1,Z4.tl*1.1);else if(gs>=2.89&&q>1.5)Z4.tl=Math.min(2.4,Z4.tl*1.1);else if(Z4.tl>1&&gs<2.2)Z4.tl=Math.max(1,Z4.tl*.97)}}
  for(let i=0;i<vis.length;i+=2){const c=vis[i],l=vis[i+1],n=Math.max(1,Math.round(c.n*Math.min(1,FR[l]*q)));c.ms[l].count=n;t+=n*TT[l]}return t};
Z4.vcam=new THREE.PerspectiveCamera();Z4.vcam.matrixAutoUpdate=true;
Z4.mirror=function(){const L=L4.lake.L,v=Z4.vcam,c=camera,f=new THREE.Vector3(),up=new THREE.Vector3(0,1,0).applyQuaternion(c.quaternion);c.getWorldDirection(f);
  v.position.set(c.position.x,2*L-c.position.y,c.position.z);v.up.set(up.x,-up.y,up.z);v.lookAt(c.position.x+f.x,2*L-(c.position.y+f.y),c.position.z+f.z);v.far=c.far;v.near=c.near;v.updateMatrixWorld();v.matrixWorldInverse.copy(v.matrixWorld).invert();v.projectionMatrix.copy(c.projectionMatrix);
  const tm=Z4.wL.uniforms.uTM.value;tm.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);tm.multiply(v.projectionMatrix);tm.multiply(v.matrixWorldInverse);
  const pln=new THREE.Plane(new THREE.Vector3(0,1,0),-L).applyMatrix4(v.matrixWorldInverse),cl=new THREE.Vector4(pln.normal.x,pln.normal.y,pln.normal.z,pln.constant),pm=v.projectionMatrix,q=new THREE.Vector4((Math.sign(cl.x)+pm.elements[8])/pm.elements[0],(Math.sign(cl.y)+pm.elements[9])/pm.elements[5],-1,(1+pm.elements[10])/pm.elements[14]);
  cl.multiplyScalar(2/cl.dot(q));pm.elements[2]=cl.x;pm.elements[6]=cl.y;pm.elements[10]=cl.z+1-.003;pm.elements[14]=cl.w;v.projectionMatrixInverse.copy(pm).invert()};
const LAKEBOX=new THREE.Box3(new THREE.Vector3(L4.lake.x-17,L4.lake.L-.1,G4-L4.lake.v-17),new THREE.Vector3(L4.lake.x+17,L4.lake.L+.2,G4-L4.lake.v+17));
Z4.pre=function(){if(!Z4.ready||zone<2)return;const main=zone===3;Z4.wasMain=main;if(main&&G4-P.z>78)Z[2].visible=false;
  if(main&&Z4.last){Z4.corr+=((Z4.last-Z4.pred)-Z4.corr)*.2;Z4.corr=clamp(Z4.corr,5e4,6e5)}
  let rf=0;const wantR=main&&Z4.detail&&!Z4.noRefl&&camera.position.y>L4.lake.L+.3&&LAKEBOX.distanceToPoint(camera.position)<120&&seesBox(LAKEBOX);
  if(wantR){const w=Math.max(64,cv.width>>1),h=Math.max(64,cv.height>>1);if(!Z4.refl||Z4.refl.width!==w||Z4.refl.height!==h){if(Z4.refl)Z4.refl.dispose();Z4.refl=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});Z4.refl.texture.encoding=THREE.sRGBEncoding;Z4.wL.uniforms.tR.value=Z4.refl.texture}
    Z4.mirror();rf=Z4.assign(Z4.vcam,1,0)+3e4;const hid=[];Z4[3]=0;Z[3].traverse(o=>{if(o.userData.water&&o.visible){o.visible=false;hid.push(o)}});if(FOX[3]&&FOX[3].rig)FOX[3].rig.children.forEach((o,i)=>{if(i&&o.visible){o.visible=false;hid.push(o)}});
    Z4.noShadow=true;renderer.setRenderTarget(Z4.refl);renderer.render(scene,Z4.vcam);Z4.noShadow=false;for(const o of hid)o.visible=true}
  Z4.lake.visible=!!(Z4.refl&&(wantR||!main))||!main;if(main&&!Z4.refl)Z4.lake.visible=wantR;Z4.rfT=rf;
  const fixed=Z4.shT+rf+Z4.corr,t=Z4.assign(camera,Z4.detail?0:3,(main?Z4.T:5e5)-fixed);Z4.pred=t+Z4.shT+rf;Z4.apron.visible=true};
// ---- the modern picture pipeline, zone 4's own: depth of field, soft creases (ambient occlusion), sun shafts, glow, film curve
const M_GI=fsm({t:{value:null},tSh:{value:null},uCamW:{value:new THREE.Matrix4()},uShM:{value:new THREE.Matrix4()},uTan:{value:new THREE.Vector2()},uSun:{value:SUN4},uFog:Z4U.fogP,uOn:{value:new THREE.Vector2(1,1)}},`uniform sampler2D t;uniform sampler2D tSh;uniform mat4 uCamW;uniform mat4 uShM;uniform vec2 uTan;uniform vec3 uSun;uniform vec4 uFog;uniform vec2 uOn;varying vec2 v;
float dep(vec2 q){return 8.*(1./max(texture2D(t,q).a,.002)-1.);}
vec3 vp(vec2 q,float d){return vec3((q*2.-1.)*uTan*d,-d);}
void main(){float a0=texture2D(t,v).a,d=8.*(1./max(a0,.002)-1.);vec3 p=vp(v,d);float rn=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453),ao=1.;
if(uOn.x>.5&&a0<.97&&d<110.){vec3 n=normalize(cross(dFdx(p),dFdy(p)));float oc=0.;for(int i=0;i<8;i++){float an=float(i)*2.4+rn*6.283,rd=.9/d*(float(i)+.6)/8.;vec2 q=v+vec2(cos(an),sin(an))*rd/uTan*.5;vec3 s=vp(q,dep(q))-p;float l=length(s)+1e-4;oc+=max(0.,dot(n,s)/l-.15)/(1.+l*l*1.5)*step(l,2.6);}ao=clamp(1.-oc*.3,0.,1.);}
float sc=0.;if(uOn.y>.5){vec3 dv=vec3((v*2.-1.)*uTan,-1.);float ln=length(dv);vec3 rd=(uCamW*vec4(dv/ln,0.)).xyz,ro=uCamW[3].xyz;float tm=min(d*ln,70.),acc=0.;
for(int i=0;i<14;i++){vec3 w=ro+rd*(tm*(float(i)+rn)/14.);vec4 s4=uShM*vec4(w,1.);vec3 s=s4.xyz/s4.w;float lit=1.;if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.&&s.z<1.){lit=step(s.z-.002,dot(texture2D(tSh,s.xy),vec4(5.9371e-8,1.51992e-5,.00389105,.99609375)));}acc+=lit*exp(-uFog.y*max(w.y-uFog.z,0.));}
sc=acc/14.*tm*(.22+.5*pow(max(dot(rd,uSun),0.),2.))*.009;}
gl_FragColor=vec4(ao,sc,0.,1.);}`);M_GI.extensions={derivatives:true};
const M_FIN4=fsm({t:{value:null},b1:{value:null},b2:{value:null},tD:{value:null},tG:{value:null},uExp:TM.exp,uBloom:{value:.5},uVol:{value:new THREE.Vector3()},uDof:{value:new THREE.Vector3(75,240,.6)},uAO:{value:.85}},`uniform sampler2D t;uniform sampler2D b1;uniform sampler2D b2;uniform sampler2D tD;uniform sampler2D tG;uniform float uExp;uniform float uBloom;uniform vec3 uVol;uniform vec3 uDof;uniform float uAO;varying vec2 v;${LINF}
void main(){vec4 s=texture2D(t,v);float d=8.*(1./max(s.a,.002)-1.);vec3 c=lin(s.rgb);c=mix(c,lin(texture2D(tD,v).rgb),smoothstep(uDof.x,uDof.y,d)*uDof.z);
vec4 g=texture2D(tG,v);c*=mix(1.,g.r,uAO*(1.-smoothstep(45.,105.,d)));c*=uExp;c+=uVol*g.g;c+=(texture2D(b1,v).rgb*.55+texture2D(b2,v).rgb*.75)*uBloom;
c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);vec2 q=v-.5;c*=1.-dot(q,q)*.22;
c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;gl_FragColor=vec4(c,1.);}`);
const FOG4S=(()=>{const s2l=c=>c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4),l2s=c=>c<=.0031308?c*12.92:1.055*Math.pow(c,1/2.4)-.055,inv=y=>{y=Math.min(y,.9);const A=2.51-2.43*y,B=.03-.59*y;return(-B+Math.sqrt(B*B+.56*A*y))/(2*A)};return new THREE.Color(...[255,232,190].map(v=>l2s(inv(s2l(v/255))/TM.exp.value)))})();
function renderHDR4(){
  renderer.setRenderTarget(HDR.rt);renderer.render(scene,camera);const a=HDR.a1;
  if(!HDR.g1||HDR.g1.width!==a.width||HDR.g1.height!==a.height){for(const k of['g1','g2','d1','d2'])if(HDR[k])HDR[k].dispose();const o={minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,type:HDR.half?THREE.HalfFloatType:THREE.UnsignedByteType,format:THREE.RGBAFormat,depthBuffer:false};for(const k of['g1','g2','d1','d2'])HDR[k]=new THREE.WebGLRenderTarget(a.width,a.height,o)}
  M_BRIGHT.uniforms.px.value.set(1/HDR.w,1/HDR.h);pass(M_BRIGHT,HDR.rt,HDR.a1);
  M_BLUR.uniforms.d.value.set(1/a.width,0);pass(M_BLUR,HDR.a1,HDR.b1);M_BLUR.uniforms.d.value.set(0,1/a.height);pass(M_BLUR,HDR.b1,HDR.a1);pass(M_COPY,HDR.a1,HDR.a2);
  M_BLUR.uniforms.d.value.set(1.5/HDR.a2.width,0);pass(M_BLUR,HDR.a2,HDR.b2);M_BLUR.uniforms.d.value.set(0,1.5/HDR.a2.height);pass(M_BLUR,HDR.b2,HDR.a2);
  M_CDOWN.uniforms.px.value.set(1/HDR.w,1/HDR.h);pass(M_CDOWN,HDR.rt,HDR.d1);M_BLUR.uniforms.d.value.set(1.2/a.width,0);pass(M_BLUR,HDR.d1,HDR.d2);M_BLUR.uniforms.d.value.set(0,1.2/a.height);pass(M_BLUR,HDR.d2,HDR.d1);
  const u=M_GI.uniforms,pe=camera.projectionMatrix.elements,q=location.search;u.uCamW.value.copy(camera.matrixWorld);u.uTan.value.set(1/pe[0],1/pe[5]);u.uShM.value.copy(sun.shadow.matrix);u.tSh.value=sun.shadow.map?sun.shadow.map.texture:null;u.uOn.value.set(HDR.half&&!q.includes('noao')?1:0,u.tSh.value&&!q.includes('novol')?1:0);
  pass(M_GI,HDR.rt,HDR.g1);M_BLUR.uniforms.d.value.set(1/a.width,0);pass(M_BLUR,HDR.g1,HDR.g2);M_BLUR.uniforms.d.value.set(0,1/a.height);pass(M_BLUR,HDR.g2,HDR.g1);
  const f=M_FIN4.uniforms;f.b1.value=HDR.a1.texture;f.b2.value=HDR.a2.texture;f.tD.value=HDR.d1.texture;f.tG.value=HDR.g1.texture;f.uVol.value.set(sun.color.r,sun.color.g,sun.color.b).multiplyScalar(sun.intensity*TM.exp.value*(Z4.vol===undefined?1:Z4.vol));if(q.includes('nodof'))f.uDof.value.z=0;pass(M_FIN4,HDR.rt,null);
}
