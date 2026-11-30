// ---- water: ripples from two sliding bump pictures, see-through in the shallows, mirror-like at a low angle (fresnel), a hard sun glint, foam at the edges.
// The lake mirrors a real second drawing of the valley (planar reflection); the stream and falls mirror the one 6-sided snapshot.
function waterMat4(planar,fall){return keepA(new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,defines:planar?{PLANAR:1}:fall?{FALL:1}:{},uniforms:z4uni({tN:{value:nmap('tex_water',3)},tW:{value:tex('tex_water')},tR:{value:null},tC:{value:null},uTM:{value:new THREE.Matrix4()},uK:{value:1.1}}),
  vertexShader:`attribute vec4 wa;varying vec3 vW;varying vec4 vA;varying vec2 vU;varying vec4 vR;uniform mat4 uTM;
void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vA=wa;vU=uv;vR=uTM*w;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:Z4GL+`uniform sampler2D tN;uniform sampler2D tW;uniform sampler2D tR;uniform samplerCube tC;uniform float uTime;uniform float uK;varying vec3 vW;varying vec4 vA;varying vec2 vU;varying vec4 vR;
void main(){
#ifdef FALL
float st=texture2D(tN,vec2(vU.x*2.2,vU.y*.22-uTime*.55)).x*.55+texture2D(tN,vec2(vU.x*5.,vU.y*.4-uTime*.9)).y*.45,ed=smoothstep(0.,.18,vU.x)*smoothstep(1.,.82,vU.x);vec3 lt=z4SunC*.55+z4Amb;
gl_FragColor=vec4(z4out(mix(vec3(.3,.6,.66),vec3(.92,.97,1.),smoothstep(.42,.62,st))*lt,vW),ed*mix(.55,.95,smoothstep(.4,.6,st)));return;
#endif
vec2 fl=vA.yz*uTime;vec3 a=texture2D(tN,vU*1.3+uTime*vec2(.03,.018)-fl).xyz*2.-1.,b=texture2D(tN,vU*2.9-uTime*vec2(.022,.035)-fl*1.7).xyz*2.-1.;
vec3 N=normalize(vec3((a.x+b.x)*.17,1.,(a.y+b.y)*.17));vec3 V=normalize(cameraPosition-vW);float fr=.025+.975*pow(1.-max(dot(V,N),0.),5.);
#ifdef PLANAR
vec3 rf=s2l(texture2D(tR,vR.xy/vR.w+N.xz*.045).rgb);
#else
vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 rf=s2l(textureCube(tC,R).rgb);
#endif
vec3 tx=s2l(texture2D(tW,vU*.8+N.xz*.05-fl*.6).rgb);float dk=1.-exp(-max(vA.x,0.)*1.7);vec3 lit=z4SunC*max(z4Sun.y,.25)+z4Amb;
vec3 c=mix(mix(tx*vec3(.5,.78,.72),vec3(.015,.09,.12),dk)*lit,rf*uK,fr);vec3 H=normalize(V+z4Sun);c+=z4SunC*pow(max(dot(N,H),0.),350.)*6.;
float foam=clamp(smoothstep(.045,.0,vA.x-.03*a.x)*.8+vA.w*smoothstep(.5,.95,b.x*.5+.5+a.y*.35),0.,1.);c=mix(c,vec3(.85,.92,.95)*lit,foam*.85);
gl_FragColor=vec4(z4out(c,vW),mix(clamp(.3+dk*1.2,0.,1.),1.,max(fr,foam)));}`}))}
function buildSet4(G,rock,plat,zv4,rg,RQ,clear){
  const add=(geo,mat,x=0,y=0,z=0,cast=true)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=cast;m.receiveShadow=true;G.add(m);Z4.setTris=(Z4.setTris||0)+tris(geo);return m};
  const T=(x,y,z,ry=0,rx=0,rz=0)=>new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx,ry,rz)).setPosition(x,y,z);
  const millM=bakedMat('mill'),stoneM=bakedMat('rock');
  const box=(w,h,d,r)=>uvRect(new THREE.BoxGeometry(w,h,d),...r),PLK=[0,1536,1024,64],PLK2=[0,1600,1024,64],PLK4=[0,1536,1024,256],CLO=[1024,1536,512,256],PAV=[1536,1536,512,512],WAL=[1024,1024,1024,512],COLR=[1024,1536,1024,512];
  const tiles=(cx,cz,y,n,keepFn)=>{const ps=[];for(let j=-n;j<=n;j++)for(let i=-n;i<=n;i++){if(!keepFn(i,j))continue;const g=new THREE.PlaneGeometry(2.5,2.5);g.rotateX(-PI/2);if((i+j)&1)g.rotateY(PI/2);uvRect(g,...PAV);ps.push([g,T(cx+i*2.5,y,cz+j*2.5)])}const m=add(mergeGeo(ps),millM,0,0,0,false);m.geometry.setAttribute('uv2',m.geometry.attributes.uv);m.material=millP;return m};
  const millP=bakedMat('mill',{polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
  // ---------- the windmill: game model of about 12 thousand triangles wearing the baked sculpt ----------
  {const S=L4.S,wx=S.x,wz=zv4(S.v+2),wy=L4.HS,W=new THREE.Group();W.position.set(wx,wy-.05,wz);G.add(W);Z4.mill=W;const put=(g,m=millM)=>{const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=true;W.add(o);Z4.setTris=(Z4.setTris||0)+tris(g);return o};
   const pts=[];for(let i=0;i<=28;i++){const y=i/28*8.6;pts.push(new THREE.Vector2(2.9-.9*(y/8.6)+.2*Math.max(0,1-y/1.15)**2,y))}
   const tg=new THREE.LatheGeometry(pts,96),tu=tg.attributes.uv;for(let i=0;i<tu.count;i++)tu.setY(i,.5+.5*tu.getY(i));tg.setAttribute('uv2',tu);put(tg).rotation.y=PI;
   const RP=(Z4A.man&&Z4A.man.RP)||[[3.15,0],[2.75,.34],[2.05,1.05],[1.25,2.15],[.5,3.25],[.14,3.85],[.02,3.97]],cum=[0];for(let i=1;i<RP.length;i++)cum.push(cum[i-1]+Math.hypot(RP[i][0]-RP[i-1][0],RP[i][1]-RP[i-1][1]));
   const rp=[];for(let i=0;i<=26;i++){const s=i/26*cum[cum.length-1];let k=0;while(k<RP.length-2&&cum[k+1]<s)k++;const f=(s-cum[k])/(cum[k+1]-cum[k]);rp.push(new THREE.Vector2(lerp(RP[k][0],RP[k+1][0],f),lerp(RP[k][1],RP[k+1][1],f)+8.35))}
   const rgm=new THREE.LatheGeometry(rp,96),ru=rgm.attributes.uv;for(let i=0;i<ru.count;i++)ru.setY(i,.25+.25*ru.getY(i));rgm.setAttribute('uv2',ru);put(rgm).rotation.y=PI;
   const wood=[[uvRect(new THREE.LatheGeometry([new THREE.Vector2(1.95,8.62),new THREE.Vector2(3.13,8.34),new THREE.Vector2(3.17,8.44)],48),...PLK4),null],[uvRect(new THREE.CylinderGeometry(.3,.34,1.5,16),...PLK),T(0,7,2.75,0,PI/2)],[uvRect(new THREE.SphereGeometry(.2,12,8),...PLK),T(0,12.3,0)]];
   const wm=put(mergeGeo(wood));wm.geometry.setAttribute('uv2',wm.geometry.attributes.uv);
   blades3=new THREE.Group();blades3.position.set(0,7,3.45);W.add(blades3);const wp=[],cp=[],Tz=(x,y,z,rz)=>new THREE.Matrix4().makeRotationZ(rz).multiply(new THREE.Matrix4().makeTranslation(x,y,z));
   for(let i=0;i<4;i++){const rz=PI/4+i*PI/2;wp.push([box(.17,4.7,.15,PLK),Tz(0,2.35,0,rz)],[box(.075,3.4,.075,PLK2),Tz(.24,2.95,.03,rz)],[box(.075,3.4,.075,PLK2),Tz(1.34,2.95,.03,rz)]);
     for(let j=0;j<6;j++)wp.push([box(1.17,.075,.075,PLK2),Tz(.79,1.28+j*.668,.03,rz)]);const cg=new THREE.PlaneGeometry(1.08,3.34,3,8),cu=cg.attributes.uv,cq=cg.attributes.position;for(let k=0;k<cu.count;k++){const u=cu.getX(k),v=cu.getY(k);cu.setXY(k,(1024+v*512)/2048,1-(1536+256-u*256)/2048);cq.setZ(k,-.05*Math.sin(u*PI)*Math.sin(v*PI))}cg.computeVertexNormals();cp.push([cg,Tz(.79,2.95,0,rz)])}
   const b1=new THREE.Mesh(mergeGeo(wp),millM),b2=new THREE.Mesh(mergeGeo(cp),bakedMat('mill',{side:THREE.DoubleSide}));for(const b of[b1,b2]){b.geometry.setAttribute('uv2',b.geometry.attributes.uv);b.castShadow=b.receiveShadow=true;blades3.add(b);Z4.setTris+=tris(b.geometry)}
   SC(wx,wz,3.05,wy+14,wy-2);tiles(wx,wz+1,wy+.04,3,(i,j)=>Math.hypot(i,j-.4)<3.3);add(box(2.2,.3,1.3,PAV),millM,wx,wy+.1,wz+3.3);
   Z4.millTris=tris(tg)+tris(rgm)+tris(wm.geometry)+tris(b1.geometry)+tris(b2.geometry);Z4.star={x:S.x+5.2,z:zv4(S.v-5.2),y:wy+1.8}}
  // ---------- ruins: thick broken columns to climb, two wall stubs, a lintel across the tallest pair ----------
  {const R=L4.ruins,y0=L4.HR,rx=R.x,rz=zv4(R.v);tiles(rx,rz,y0+.04,2,(i,j)=>Math.hypot(i,j)<2.4&&(i*7+j*3)%5!==1);
   const col=(dx,dv,h,rs=1,cap=true)=>{const p=[[.64,0],[.64,.16],[.5,.26],[.45,.42],[.45,h-.34]].concat(cap?[[.5,h-.26],[.62,h-.1],[.62,h]]:[[.44,h]]).map(([r,y])=>new THREE.Vector2(r*rs,y)),g=uvRect(new THREE.LatheGeometry(p,24),...COLR,1,Math.min(1,h/3)),tr=(cap?.62:.44)*rs,cg=new THREE.CircleGeometry(tr,24);cg.rotateX(-PI/2);cg.translate(0,h,0);uvRect(cg,1100+((dx*37)&255),1060,380,380);
     add(mergeGeo([[g,null],[cg,null]]),stoneM,rx+dx,y0-.05,rz-dv).geometry.setAttribute('uv2',G.children[G.children.length-1].geometry.attributes.uv);SC(rx+dx,rz-dv,tr,y0+h-.05,y0-1);return[rx+dx,y0+h-.05,rz-dv]};
   const wall=(x0,x1,v0,v1,h)=>{const w=x1-x0,d=v1-v0,g=uvRect(new THREE.BoxGeometry(w,h+1,d),...WAL,Math.min(1,Math.max(w,d)/4),Math.min(1,h/2));add(g,stoneM,rx+(x0+x1)/2,y0+h/2-.5,rz-(v0+v1)/2);S(rx+x0,rx+x1,rz-v0,rz-v1,y0+h,y0-1);return[rx+(x0+x1)/2,y0+h,rz-(v0+v1)/2]};
   Z4.ru={b:wall(-8.2,-6.4,-3.2,-1.4,.85),c0:col(-5.2,-4.6,2.0,2,false),c1:col(-1.9,-6.2,3.2,2),c2:col(1.6,-6.2,3.7,1.25),c3:col(5.4,-6.2,3.7,1.25),l:wall(.9,6.1,-6.85,-5.55,4.35)};
   // the lintel sits on the columns, so only its top slab is solid: redo it as a floating slab
   const ls=solids[solids.length-1];ls.bottom=y0+3.7;const lm=G.children[G.children.length-1];lm.scale.y=.65/5.35;lm.position.y=y0+4.03;
   col(5.8,1.6,2.1,1,false);col(2.4,5.6,.9,1,false);col(-3.2,5,3.0);col(-6,1.4,1.5,1,false);wall(-8,-4.2,5,5.8,1.5);wall(-8,-6.3,5,5.8,2.6);wall(6.8,7.6,-1.2,4.2,2.2);
   for(let i=0;i<7;i++)rock(0,rx+RQ(-9,9),R.v+RQ(-9,9),RQ(.3,.7),{dy:.15,tilt:.6})}
  // ---------- stone footbridge over the stream ----------
  {const x0=2.3,x1=5.7,v0=46.2,v1=55,ya=hv(4,v0)+.05,yb=hv(4,v1)+.05,dy=t=>lerp(ya,yb,t)+.95*Math.sin(clamp(t,0,1)*PI),N=14,p=[],u=[],ix=[],p2=[],u2=[],ix2=[];
   for(let i=0;i<=N;i++){const t=i/N,z=zv4(lerp(v0,v1,t)),y=dy(t),yu=y-.45-(.55*Math.abs(t-.5)*2)**2,k=i*4,q=i*8;p.push(x0,y,z,x1,y,z,x0-.02,y+.42,z,x1+.02,y+.42,z);const tu=(t*3.5)%1;u.push(0,t*3.5,1,t*3.5,0,t*3.5,1,t*3.5);
     p2.push(x0-.25,y+.42,z,x0-.25,yu,z,x1+.25,y+.42,z,x1+.25,yu,z,x0,y+.42,z,x0,y,z,x1,y+.42,z,x1,y,z);for(let s=0;s<4;s++)u2.push(t*2.2,s%2?0:.5);
     if(i<N){ix.push(k,k+1,k+4,k+1,k+5,k+4);ix2.push(q,q+8,q+1,q+1,q+8,q+9,q+2,q+3,q+10,q+3,q+11,q+10,q+4,q+5,q+12,q+5,q+13,q+12,q+6,q+14,q+7,q+7,q+14,q+15,q,q+4,q+8,q+4,q+12,q+8,q+2,q+10,q+6,q+6,q+10,q+14,q+1,q+9,q+3,q+3,q+9,q+11)}}
   const mk_=(p,u,ix,r)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);for(let i=0;i<u.length;i+=2){u[i]=u[i]%1.0001}uvRect(g,...r);g.computeVertexNormals();return g};
   const g1=mk_(p.slice(0),u.map((v,i)=>i%2?v%1:v),ix,PAV);add(g1,millM);add(mk_(p2,u2.map((v,i)=>i%2?v:(v%1)),ix2,WAL),bakedMat('rock',{side:THREE.DoubleSide}));
   solids.push({t:'h',x0,x1,z0:zv4(v1),z1:zv4(v0),fn:(x,z)=>dy((G4-z-v0)/(v1-v0))});Z4.bridge={x:4,v:50.6,y:dy(.5)}}
  // ---------- fallen logs (walk along them), bounce mushrooms ----------
  const barkL=m4({map:tex('sw_bark'),normalMap:nmap('sw_bark',3),roughness:.92,envMapIntensity:.4});
  const log=(xa,va,xb,vb,r,lift=0)=>{const ya=hv(xa,va)+r*.55+lift,yb=hv(xb,vb)+r*.55+lift,za=zv4(va),zb=zv4(vb),L=Math.hypot(xb-xa,yb-ya,zb-za),g=scaleUV(new THREE.CylinderGeometry(r,r*.86,L+.8,12,1),2,L/2.5),m=add(g,barkL,(xa+xb)/2,(ya+yb)/2,(za+zb)/2);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(xb-xa,yb-ya,zb-za).normalize());const dx=xb-xa,dz=zb-za,l2=dx*dx+dz*dz;
    solids.push({t:'h',x0:Math.min(xa,xb)-r,x1:Math.max(xa,xb)+r,z0:Math.min(za,zb)-r,z1:Math.max(za,zb)+r,fn:(x,z)=>{const t=clamp(((x-xa)*dx+(z-za)*dz)/l2,0,1),d=Math.hypot(x-xa-dx*t,z-za-dz*t);return d<r*.9?lerp(ya,yb,t)+r*.92:-999}});return[(xa+xb)/2,(ya+yb)/2+r,(za+zb)/2]};
  Z4.logs=[log(-29.5,76.2,-22.2,82.6,.62,.5),log(-52,60,-45.5,61.5,.5),log(-35.5,46,-30,43,.45),log(-60,84,-55,88.5,.55)];
  const capM=m4({map:tex('sw_mushcap'),normalMap:nmap('sw_mushcap',2),roughness:.5,envMapIntensity:.6}),stemM=m4({map:tex('sw_cream'),roughness:.8});
  const mush=(x,v)=>{const y=hv(x,v),z=zv4(v);add(scaleUV(new THREE.SphereGeometry(1.25,28,12,0,PI*2,0,PI/2),2,1),capM,x,y+.9,z).scale.y=.72;add(new THREE.CylinderGeometry(.42,.56,1,16),stemM,x,y+.45,z);SC(x,z,1.2,y+1.4,y-1,{bounce:true});return y};
  // ---------- rock stairs: the outcrop, the climb beside the falls, the crag, stepping stones in the lake ----------
  const O=L4.out,ot=hv(O.x,O.v),OP=[0,1,2,3,4].map(i=>{const a=-.5+i*1.2566,x=O.x+Math.cos(a)*3.7,v=O.v+Math.sin(a)*3.7;return[x,plat(x,v,ot-1.15+1.05*i,2.25-.08*i),zv4(v)]});
  for(let i=0;i<12;i++){const a=i*.52+RQ(-.15,.15),r=RQ(8.6,11.5);if(Math.cos(a)>.62)continue;rock(i%3===0?2:0,O.x+Math.cos(a)*r,O.v+Math.sin(a)*r,RQ(1.4,2.8),{dy:.1,tilt:.3,solid:true,rad:.7})}
  const FP=[];for(let i=0;i<10;i++){const x=-41+1.5*i,v=i%2?102.3:100.2;FP.push([x,plat(x,v,11.1+1.24*i,1.75),zv4(v)])}
  const C=L4.crag,ct=hv(C.x,C.v),CP=[[C.x-1.5,C.v-.4,ct+1.15],[C.x+1.8,C.v+1.4,ct+2.35]].map(([x,v,t])=>[x,plat(x,v,t,2),zv4(v)]);
  for(let i=0;i<9;i++){const a=i*.7+.4,r=RQ(4.2,6.4);if(Math.cos(a)<-.2)continue;rock(2,C.x+Math.cos(a)*r,C.v+Math.sin(a)*r,RQ(1.2,2.2),{sy:RQ(1.8,3.4),dy:-.05,tilt:.15,solid:true,rad:.55})}
  const LK=L4.lake,SP=[[30.6,28.6],[33.6,29.3],[36.6,28.3],[39.6,29.2],[42.4,28.5]].map(([x,v])=>[x,plat(x,v,LK.L+.38,1.5),zv4(v)]);
  rock(0,10.5,121.6,1.6,{dy:.2,solid:true,rad:.7});rock(0,-2,112.5,1.2,{dy:.2});rock(0,.6,143.4,1.9,{dy:.2,solid:true,rad:.7});
  const M1=[-31,70],M2=[-9.5,107.5],M3=[43.4,58.5];for(const m of[M1,M2,M3])mush(m[0],m[1]);
  // ---------- water ----------
  {const wS=waterMat4(false),wL=waterMat4(true),wF=waterMat4(false,true);Z4.wS=wS;Z4.wL=wL;const mesh=(p,u,a,ix,mat,ro)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setAttribute('wa',new THREE.Float32BufferAttribute(a,4));g.setIndex(ix);const m=new THREE.Mesh(g,mat);m.renderOrder=ro;m.userData.water=1;G.add(m);Z4.setTris+=tris(g);return m};
   const still=(o,mat)=>{const p=[],u=[],a=[],ix=[],id=new Map(),R=o.r*1.4,vi=(x,v)=>{const k=x+'|'+v;if(!id.has(k)){id.set(k,p.length/3);p.push(x,o.L,zv4(v));u.push(x*.22,v*.22);a.push(o.L-hv(x,v),0,0,0)}return id.get(k)};
     for(let v=Math.floor(o.v-R);v<o.v+R;v++)for(let x=Math.floor(o.x-R);x<o.x+R;x++){if(Math.min(hv(x,v),hv(x+1,v),hv(x,v+1),hv(x+1,v+1))>o.L+.03||Math.hypot(x+.5-o.x,v+.5-o.v)>lakeR(x,v,o)*1.3+1)continue;const q=[vi(x,v),vi(x+1,v),vi(x,v+1),vi(x+1,v+1)];ix.push(q[0],q[1],q[2],q[1],q[3],q[2])}return mesh(p,u,a,ix,mat,2)};
   Z4.lake=still(L4.lake,wL);pond=Z4.lake;still(L4.pool,wS);still(L4.tarn,wS);
   const ribbon=(P,lev,hw,sp)=>{const p=[],u=[],a=[],ix=[];let len=0;for(let i=0;i<P.length;i+=2){const q=P[i],n=P[Math.min(P.length-1,i+2)],b=P[Math.max(0,i-2)],dx=n.x-b.x,dv=n.y-b.y,l=Math.hypot(dx,dv)||1,s=i/(P.length-1),L=lev(s),st=Math.abs(lev(Math.min(1,s+.01))-lev(Math.max(0,s-.01)));if(i)len+=Math.hypot(q.x-P[i-2].x,q.y-P[i-2].y);
       for(let k=-2;k<=2;k++){const x=q.x-dv/l*k*hw/2,v=q.y+dx/l*k*hw/2;p.push(x,L,zv4(v));u.push(k*hw/2*.3,len*.3);a.push(L-hv(x,v),0,sp,clamp(st*16,0,1)*1.6+.25)}
       if(i){const o=(i/2-1)*5;for(let k=0;k<4;k++)ix.push(o+k,o+k+1,o+k+5,o+k+1,o+k+6,o+k+5)}}return mesh(p,u,a,ix,wS,3)};
   ribbon(L4.streamP,s=>L4.bedS(s)+.27,3.6,.5);ribbon(L4.brookP,s=>22.5,1.5,.6);
   {const p=[],u=[],a=[],ix=[],N=12;for(let i=0;i<=N;i++){const t=i/N,v=105.3-2.9*Math.sqrt(t)*.9-.3*t,y=22.5-12.3*t*t-.05,w=1.25+.5*t;p.push(-46-w,y,zv4(v),-46+w,y,zv4(v));u.push(0,t*3,1,t*3);a.push(1.2,0,-1.7,1,1.2,0,-1.7,1);if(i<N)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2)}Z4.fall=mesh(p,u,a,ix,wF,4)}
   cubeCam=new THREE.CubeCamera(.5,2500,(()=>{const rt=new THREE.WebGLCubeRenderTarget(256,{generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});rt.texture.encoding=THREE.sRGBEncoding;return rt})());cubeCam.position.set(26,hv(26,34)+2.2,zv4(34));scene.add(cubeCam);wS.uniforms.tC.value=cubeCam.renderTarget.texture;
   // his lily pads and reeds as cut-out cards (still how games do small plants today)
   const card=(n,k)=>m4({map:tex(n),alphaTest:.5,side:THREE.DoubleSide,roughness:.8,envMapIntensity:.4},k?{wind:k,noflip:true,key:n}:{key:n}),lg=new THREE.PlaneGeometry(1.2,1.2);lg.rotateX(-PI/2);const lm=card('lilypad'),rgm=new THREE.PlaneGeometry(1,1);rgm.translate(0,.5,0);const rm=card('reeds','uv.y*uv.y*.13'),ra=asp('reeds'),lp=[],rp=[];
   for(let i=0;i<16;i++){const an=i*2.4,r=RQ(3,9.5),x=LK.x+Math.cos(an)*r,v=LK.v+Math.sin(an)*r;if(Math.hypot(x-45.5,v-29)<4.2||hv(x,v)>LK.L-.2||SP.some(q=>Math.hypot(q[0]-x,q[2]-zv4(v))<2))continue;const s=RQ(.7,1.3);lp.push([lg,new THREE.Matrix4().makeRotationY(i*1.3).scale(new THREE.Vector3(s,1,s)).setPosition(x,LK.L+.03,zv4(v))])}
   for(let i=0;i<40;i++){const an=i*.61,o=i<30?LK:L4.tarn,r=lakeR(o.x+Math.cos(an),o.v+Math.sin(an),o)*RQ(.9,1.02),x=o.x+Math.cos(an)*r,v=o.v+Math.sin(an)*r;if(i%7===3||Math.abs(x-29.5)<2.5&&o===LK)continue;const h=RQ(1.3,2.1);for(const ry of[i,i+PI/2])rp.push([rgm,new THREE.Matrix4().makeRotationY(ry).scale(new THREE.Vector3(h*ra,h,1)).setPosition(x,hv(x,v)-.05,zv4(v))])}
   add(mergeGeo(lp),lm,0,0,0,false);add(mergeGeo(rp),rm,0,0,0,true)}
  // ---------- the dirt paths: ribbons that fade at the edges and melt into the grass ----------
  {const pm=m4({map:tex('tex_m_dirt'),normalMap:nmap('tex_dirt',2),vertexColors:true,transparent:true,depthWrite:false,roughness:1,envMapIntensity:.35,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1},{key:'path'});
   const strip=(P,hw,al)=>{const pos=[],uv=[],col=[],ix=[],ST=[[-hw,0],[-hw*.6,al],[hw*.6,al],[hw,0]];let len=0;P.forEach((q,i)=>{const n=P[Math.min(P.length-1,i+1)],b=P[Math.max(0,i-1)],dx=n.x-b.x,dv=n.y-b.y,l=Math.hypot(dx,dv)||1,e=Math.min(1,i/4,(P.length-1-i)/4);if(i)len+=Math.hypot(q.x-P[i-1].x,q.y-P[i-1].y);
       ST.forEach(([s,a])=>{const x=q.x-dv/l*s,v=q.y+dx/l*s;pos.push(x,hv(x,v)+.045,zv4(v));uv.push(s/2.6+.5,len/2.6);col.push(1,1,1,a*e)});if(i){const a=(i-1)*4;for(let k=0;k<3;k++)ix.push(a+k,a+k+1,a+k+4,a+k+1,a+k+5,a+k+4)}});
     const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setAttribute('color',new THREE.Float32BufferAttribute(col,4));g.setIndex(ix);g.computeVertexNormals();const m=add(g,pm,0,0,0,false);m.renderOrder=1};
   strip(L4.pathP.filter(p=>p.y>.2),1.55,1);L4.sideP.forEach(s=>strip(s,.95,.7))}
  // ---------- coins, Thornbugs, the star, tips, hiding places ----------
  const cn=(x,v,dy=.95)=>coin(x,hv(x,v)+dy,zv4(v),G),ct3=q=>coin(q[0],q[1]+.95,q[2],G);
  for(const [x,v] of[[.5,10],[3,24],[2,38],[8,61],[21,71],[4,83],[22,94],[6,104],[-14,13],[-30,15],[14,27],[25,29.5],[52.5,23],[-12,44],[-24,52],[-34,64],[-40,78],[-44,91],[22,60],[36,61],[26,119],[40,121],[-10,117],[-26,116],[-38,119.5],[-56.5,128],[-48,136],[-39.5,125],[10,125],[8,134],[2,140.5],[-12,137],[-58,40],[-62,72],[30,84],[46,100],[58,44],[-18,30]])cn(x,v);
  coin(4,Z4.bridge.y+1,zv4(50.6),G);OP.forEach(ct3);FP.forEach((q,i)=>{if(i%2===0||i===9)ct3(q)});CP.forEach(ct3);[SP[0],SP[2],SP[4]].forEach(ct3);cn(45.5,29,1);cn(46.6,30.4,1);cn(-46,103.3,.9);
  ['b','c0','c1','l'].forEach(k=>ct3(Z4.ru[k]));ct3(Z4.logs[0]);ct3(Z4.logs[1]);for(const m of[M1,M2,M3])for(const k of[3.6,4.9])coin(m[0],hv(m[0],m[1])+1.4+k,zv4(m[1]),G);
  for(const [ax,av,bx,bv] of[[-7,18,8,20.5],[-27,56,-35,67],[44,67.5,55,66.5],[24,118.7,36,120.4],[4,131,12,138]]){enemy(ax,zv4(av),bx,zv4(bv),G);EN[EN.length-1].y=hv(ax,av)}
  star=bb('star',Z4.star.x,Z4.star.y,Z4.star.z,1.7,{kind:'full',center:true,G,glow:2.2});callout(Z4.star.x,Z4.star.z,1.4,'',winGame);
  const sc=Z4A.man?Z4A.man.sculpt:null,mil=sc?Object.values(sc.mill).reduce((a,b)=>a+b,0):0;Z4.sculpt=sc?mil+Object.values(sc.rocks).reduce((a,b)=>a+b,0):0;
  const tip=(x,v,r,t,act)=>callout(x,zv4(v),r,t,act);
  tip(2,40,4.5,()=>`Every blade of grass here is real: about ${(Z4.blades/1e6).toFixed(1)} million of them in this valley, a few triangles each, all leaning in one wind. Only the ones near you get drawn.`,()=>showTri(10));
  tip(1,14,4.5,()=>`Pick a tree and walk at it. Up close it has every leaf, about ${(Math.round(Z4.kinds[0].tris/1000)*1000).toLocaleString()} triangles. Further off the game quietly swaps in a simpler copy. That swap is called LOD: level of detail.`);
  tip(18,69,5.5,'Look at the far woods. Those trees are flat pictures again. The game photographed each real tree from 8 sides when it loaded, and far away it shows you the photo. Zone 1\'s windmill trick, alive in every modern game.');
  tip(-22,51,6,'Sun shafts. For every pixel the game steps through the misty air and asks: is this spot in a tree\'s shadow? The lit steps add up to beams of light.');
  tip(24,29.5,5,'The lake reflects for real: the whole valley is drawn a second time, upside down, and that picture is laid on the water.');
  tip(4,50.6,3.4,'The stream cheats. It mirrors one 6-sided snapshot of the valley, taken when the game loaded. Cheaper than the lake\'s way, and you rarely notice.');
  tip(L4.ruins.x-2,L4.ruins.v-1,6.5,'See the soft dark where stone meets ground, and under Pip? Nobody painted it. After each frame the game checks how deep every pixel is and dims the creases: ambient occlusion.');
  tip(-41.5,16.5,5,sc?()=>`These rocks were sculpted with ${(sc.rocks.rockA/1e6).toFixed(1)} million triangles each. The game model has about 2,000. The cracks are a picture of the sculpt's bumps (a normal map) wrapped round it.`:'These rocks are simple shapes wearing a picture of bumps, called a normal map.');
  tip(L4.S.x-2,L4.S.v-6.5,4.5,sc?()=>`The windmill was sculpted first: ${(mil/1e6).toFixed(1)} million triangles, every stone and shingle. That detail was baked into pictures and wrapped round a model of ${Z4.millTris.toLocaleString()}. Your phone draws the light one.`:'The windmill is real 3D now, lit by the same sun as everything else.');
  tip(C.x-1,C.v,5,'From up here the far country looks soft and pale. Two tricks: mist that pools in the low ground, and a blur on anything far away, like a camera lens.');
  tip(-45,95.5,5,'The waterfall is a see-through sheet with a picture sliding down it, and the spray at the bottom is flat splash drawings. Old tricks stick around.');
  tip(-4,113.5,4,'Bright things glow here: the sun on the water, the star. The picture is kept brighter than a screen can show, the brightest parts are blurred into a glow, then it is all folded back into screen colours.');
  const hs=(x,v,note)=>HIDE_SPOTS.push({x:+x.toFixed(2),y:+groundAt(x,zv4(v),60,0)[0].toFixed(2),z:+zv4(v).toFixed(2),note});
  hs(-46,103.5,'Behind the waterfall, against the cliff (wade across the pool)');hs(OP[4][0],G4-OP[4][2],'Top of the rock stair on the south-west outcrop');hs(46.8,30.6,'On the lake island (hop the stepping stones)');
  hs(Z4.ru.l[0],G4-Z4.ru.l[2],'On the stone lintel across the two tallest ruin columns (climb block, pillar, pillar)');hs(L4.ruins.x-7.2,L4.ruins.v+6.6,'Ruins: the corner behind the stepped wall');hs(6.4,50.4,'Under the stone bridge, standing in the stream');
  hs(10.2,119.9,'Behind the windmill, between the tower and the boulder');hs(CP[1][0],G4-CP[1][2],'Top of the lookout crag at the east end of the ridge');hs(-55,133,'Far shore of the tarn above the falls, in the pines');
  hs(Z4.logs[0][0],G4-Z4.logs[0][2],'Middle of the big fallen log across the ravine');hs(.4,145,'North slope: behind the big boulder at the foot of the cliff');hs(-63.5,69,'Deep forest, far west, at the foot of the cliff');
}
