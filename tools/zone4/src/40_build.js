function buildZone4(){
  const t00=performance.now(),G=Z[3],rg=mkRng(4004),RQ=(a,b)=>a+rg()*(b-a),M=new THREE.Matrix4(),{X0,V0,ST,NX,NV}=L4,zv4=v=>G4-v;
  const curveOf=(pl,sp)=>{const c=new THREE.CatmullRomCurve3(pl.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal');return c.getSpacedPoints(Math.ceil(c.getLength()/sp))};
  land4(curveOf);const HG=L4.HG,DP=L4.DP,DS=L4.DS,D2=L4.D2,SS=L4.SS;
  solids.push({t:'h',x0:X0,x1:-X0,z0:zv4(150),z1:zv4(-1),fn:hf,wfn:(x,z)=>out4(x,G4-z)?1e3:hf(x,z),wall:true});
  const rimD=(x,v)=>Math.min(x+75,75-x,150-v,Math.abs(x)>51?v+4:99),wet=(x,v)=>water4(x,v)-hv(x,v);
  const slopeN=(x,v)=>{const a=hv(x+.5,v)-hv(x-.5,v),b=hv(x,v+.5)-hv(x,v-.5);return 1/Math.hypot(a,b,1)};
  // where the woods are (0 = open, 1 = thick), and which trees grow where
  const KEEP=[[-31,70,4.2],[-9.5,107.5,3.6],[43.4,58.5,3.6],[-36,101.3,8.5],[-29,104,6],[-29.5,76.2,3],[-22.2,82.6,3],[-25.8,79.4,3],[-52,60,2.6],[-45.5,61.5,2.6],[-33,73,2.5]];
  const clear=(x,v)=>grid4(DP,x,v)<3.2||grid4(D2,x,v)<1.7||grid4(DS,x,v)<3.4||grid4(L4.DB,x,v)<2.2||Math.hypot(x-L4.lake.x,v-L4.lake.v)<lakeR(x,v,L4.lake)+2.5||Math.hypot(x-L4.pool.x,v-L4.pool.v)<8.5||Math.hypot(x-L4.tarn.x,v-L4.tarn.v)<10||Math.hypot(x-L4.S.x,v-L4.S.v)<13||Math.hypot(x-L4.ruins.x,v-L4.ruins.v)<10.5||Math.hypot(x-L4.out.x,v-L4.out.v)<9||Math.hypot(x-L4.crag.x,v-L4.crag.v)<7||(v<7&&Math.abs(x)<9)||KEEP.some(k=>Math.hypot(x-k[0],v-k[1])<k[2]);
  const woods=(x,v)=>{const nz=.55+.9*vnoise(x/11+1,v/11+5);let w=sstep(-17,-29,x)*sstep(27,38,v)*sstep(101.5,97,v);      // the old forest, west
    w=Math.max(w,.85*sstep(-28,-40,x)*sstep(105,109,v));                                              // pines round the tarn
    w=Math.max(w,.7*sstep(126,134,v)*sstep(64,50,Math.abs(x-6)));                                     // birches on the north slope
    w=Math.max(w,.75*sstep(13,9,rimD(x,v)));                                                          // the belt along the cliffs
    w=Math.max(w,.55*sstep(15,9,Math.hypot(x-L4.ruins.x,v-L4.ruins.v)-4));                            // birches round the ruins
    w=Math.max(w,.3*sstep(.74,.84,vnoise(x/13+7,v/13+2)),.5*sstep(.56,.74,vnoise(x/9+3,v/9+11))*sstep(48,40,Math.hypot(x-10,v-116)));                                             // lone trees and little copses
    return w*nz};
  // ---------- materials ----------
  grade('tex_grass','tex_m_grass',(r,g,b)=>[r*.74+10,g*.76,b+g*.13]);grade('tex_dirt','tex_m_dirt',(r,g,b)=>[r*.8,g*.82+6,b*.9+r*.1]);
  Z4.depthM=new THREE.MeshBasicMaterial({side:THREE.DoubleSide});
  const leafM=(n,o={})=>m4({map:tex(n),vertexColors:true,roughness:.68,side:THREE.DoubleSide,envMapIntensity:.45},Object.assign({wind:'position.y*position.y*.0034',flut:.03,sss:.55,noflip:true,near:3.2},o));
  const barkM=(n,c)=>m4({map:tex(n),normalMap:nmap(n,3),roughness:.92,envMapIntensity:.4,color:lin(c||0xffffff)},{wind:'position.y*position.y*.0034',near:2.4});
  // ---------- trees: four kinds, each built three ways (every leaf / an eighth of the leaves / shadow lumps) ----------
  const KIND=[{nm:'oak',f:tree4,sp:{seed:5,th:3.6,tr:.36,bend:.35,nb:6,b0:.55,up:.55,bl:3.1,br:1.7,mid:1,leaves:5600,ls:.34,tint:[1,1,.9]},lf:'sw_leaves_oak',bk:'sw_bark'},
    {nm:'elder',f:tree4,sp:{seed:9,th:6.2,tr:.62,bend:.5,nb:8,b0:.45,up:.6,bl:4.4,br:2.3,mid:1,leaves:9000,ls:.4,tint:[.86,.95,.8]},lf:'sw_leaves_oak',bk:'sw_bark'},
    {nm:'pine',f:pine4,sp:{seed:3,th:11,tr:.3,bl:3,nw:16,tint:[.8,.95,.86]},lf:'sw_leaves_pine',bk:'sw_bark',bc:0xb09a8c},
    {nm:'birch',f:tree4,sp:{seed:14,th:6.4,tr:.15,bend:.45,nb:7,b0:.5,up:.75,bl:1.7,br:1.15,mid:0,leaves:3800,ls:.2,lw:.36,tint:[1.25,1.22,.8]},lf:'sw_leaves_oak',bk:'sw_birch'}];
  const TC=KIND.map((k,t)=>{const g0=k.f(k.sp,0),g1=k.f(k.sp,1),g2=k.f(k.sp,2),lm=leafM(k.lf),bm=barkM(k.bk,k.bc);k.g0=g0;
    return new Scat({type:t,imp:true,r:Math.max(g0.r,g0.h*.5),cy:g0.h*.5,h:g0.h,lods:[{geo:[g0.bark,g0.leaf],mat:[bm,lm],d:26,cap:90},{geo:[g1.bark,g1.leaf],mat:[bm,lm],d:78,cap:420}],sh:[{geo:mergeSh(g1),d:17,cap:60},{geo:g2.sh,d:1e9,cap:500}]})});
  function mergeSh(g){const a=g.bark.toNonIndexed().attributes.position.array,b=g.leaf.toNonIndexed().attributes.position.array,p=new Float32Array(a.length+b.length);p.set(a);p.set(b,a.length);const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.BufferAttribute(p,3));return o}
  const TREES=[];
  for(let v=-1;v<150;v+=3.3)for(let x=-75;x<75;x+=3.3){const px=x+RQ(.3,3),pv=v+RQ(.3,3),w=woods(px,pv);if(rg()>w*.95||clear(px,pv)||pv<1.5&&Math.abs(px)<52||wet(px,pv)>-.3)continue;const rm=rimD(px,pv),ny=slopeN(px,pv);if(ny<.62&&rm>9)continue;
    let k;const r=rg(),west=px<-16&&pv>26&&pv<103,north=pv>124&&rm>12,hill=Math.hypot(px-10,pv-116)<40;
    if(Math.hypot(px-L4.ruins.x,pv-L4.ruins.v)<20||north)k=r<.72?3:r<.9?0:2;else if(west)k=r<.3?1:r<.62?0:r<.9?2:3;else if(rm<13||pv>104&&px<-26||hill)k=r<.7?2:r<.88?0:3;else k=r<.6?0:r<.8?3:1;
    const s=(k===1?RQ(.85,1.25):RQ(.75,1.3))*(rm<8?1.15:1),y=hv(px,pv)-.15;TC[k].add(px,zv4(pv)*0+y,zv4(pv),s,rg()*6.28,RQ(.82,1.1));TREES.push([px,pv,k,s,y,KIND[k].g0.r*s,KIND[k].g0.h*s]);
    if(!out4(px,pv)&&rm>4)SC(px,zv4(pv),(k===1?.95:k===3?.2:.42)*s,y+40,y-1)}
  // far country beyond the cliffs: only ever seen as pictures
  const APR=new Scat({type:2,imp:true,r:5,cy:5,lods:[]});for(let i=0;i<620;i++){const a=rg()*6.283,r=RQ(84,230),x=Math.sin(a)*r,v=75+Math.cos(a)*r;if(v<-2||(Math.abs(x)<78&&v<152&&v>-2))continue;const k=rg()<.7?2:0;APR.it.push([x,apronH(x,v)-.3,zv4(v),RQ(1,1.7),rg()*6.28,RQ(.75,1),1,0,null,k])}
  function apronH(x,v){const e=Math.max(Math.abs(x)-75,v-150,-1-v,0),bx=clamp(x,-75,75),bv=clamp(v,-1,150),y=hv(bx,bv)-Math.min(e*.22,15)+(vnoise(x/23+2,v/23)-.5)*15*sstep(0,30,e)+(vnoise(x/90,v/90+4)-.5)*30*sstep(60,200,e)-(v<0?12*sstep(0,12,-v-1):0);return v<-1&&Math.abs(x)<150?Math.min(y,-3.5):y}
  Z4.impCap=TREES.length+APR.it.length+8;
  // ---------- the ground: height grid in 36 pieces, each with a full and a coarse version ----------
  const NRM=new Float32Array(NX*NV*3),COL=new Float32Array(NX*NV*3),SPL=new Float32Array(NX*NV*3),SHD=new Float32Array(NX*NV).fill(1),AOG=new Float32Array(NX*NV).fill(1);
  const sd={x:-SUN4.x/Math.hypot(SUN4.x,SUN4.z),z:-SUN4.z/Math.hypot(SUN4.x,SUN4.z)},cot=Math.hypot(SUN4.x,SUN4.z)/SUN4.y;
  const stamp=(A,x,v,r,k)=>{const i0=Math.max(0,Math.floor((x-r*2-X0)/ST)),i1=Math.min(NX-1,Math.ceil((x+r*2-X0)/ST)),j0=Math.max(0,Math.floor((v-r*2-V0)/ST)),j1=Math.min(NV-1,Math.ceil((v+r*2-V0)/ST));for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const d2=(X0+i*ST-x)**2+(V0+j*ST-v)**2;A[j*NX+i]*=1-k*Math.exp(-d2/(r*r))}};
  for(const [x,v,k,s,y,r,h] of TREES){stamp(AOG,x,v,.9*s+(k===1?.5:0),.5);stamp(SHD,x+sd.x*h*.62*cot,v-sd.z*h*.62*cot,r*.95,.62)}
  for(let j=0;j<NV;j++)for(let i=0;i<NX;i++){const k=j*NX+i,x=X0+i*ST,v=V0+j*ST,h=HG[k],hx=HG[j*NX+Math.min(NX-1,i+1)]-HG[j*NX+Math.max(0,i-1)],hz=HG[Math.min(NV-1,j+1)*NX+i]-HG[Math.max(0,j-1)*NX+i],l=1/Math.hypot(hx,hz,2*ST);
    NRM[k*3]=-hx*l;NRM[k*3+1]=2*ST*l;NRM[k*3+2]=hz*l;const ny=2*ST*l,wl=water4(x,v),w=woods(x,v),n1=vnoise(x/9+2,v/9),n2=vnoise(x/2.7+7,v/2.7),t=clamp(n1*1.3-.15+(n2-.5)*.35,0,1),fw=clamp(w*1.3,0,1)*(clear(x,v)?.3:1);
    const rock=Math.max(sstep(.66,.5,ny),.9*sstep(4.5,2,rimD(x,v))*sstep(.9,.7,ny)),dirt=Math.max(sstep(1.75,.85,DP[k])*sstep(-.3,.8,v),.85*sstep(1.05,.4,D2[k]),.45*fw,sstep(9.5,7,Math.hypot(x-L4.S.x,v-L4.S.v))*.9,.5*sstep(8,5,Math.hypot(x-L4.ruins.x,v-L4.ruins.v))),sand=wl>-90?sstep(wl+.55,wl+.12,h):0;
    SPL[k*3]=dirt;SPL[k*3+1]=rock;SPL[k*3+2]=sand;const ao=AOG[k]*(1-.25*sand*sstep(wl+.1,wl-.5,h)),lit=1-.18*fw;
    COL[k*3]=lerp(.8,1.14,t)*ao*lit;COL[k*3+1]=lerp(.9,1.06,t)*ao*lit;COL[k*3+2]=lerp(.86,.66,t)*ao*lit}
  const terrM=m4({map:tex('tex_m_grass'),normalMap:nmap('tex_grass',2.2),vertexColors:true,roughness:.93,envMapIntensity:.45},{shade:true,key:'terr',uni:{tDirt:{value:tex('tex_m_dirt')},tRock:{value:tex('tex_cliff')},tSand:{value:tex('tex_creekbank')},tRockN:{value:nmap('tex_cliff',3)}},fx:sh=>{
    sh.vertexShader='attribute vec3 sp;varying vec3 vSp;varying vec3 vWn;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSp=sp;vWn=normal;');
    sh.fragmentShader='uniform sampler2D tDirt;uniform sampler2D tRock;uniform sampler2D tSand;uniform sampler2D tRockN;varying vec3 vSp;varying vec3 vWn;\n'+sh.fragmentShader.replace('#include <map_fragment>',`vec2 ug=z4W.xz*.25;vec3 cg=mapTexelToLinear(texture2D(map,ug)).rgb;cg=mix(cg,mapTexelToLinear(texture2D(map,ug*.21+.37)).rgb*vec3(1.04,1.,.9),.4);
vec3 cd=sRGBToLinear(texture2D(tDirt,z4W.xz*.3)).rgb,cs=sRGBToLinear(texture2D(tSand,z4W.xz*.27)).rgb*vec3(.8,.8,.78);vec3 an=abs(normalize(vWn));float bz=an.x/(an.x+an.z+1e-4);
vec4 rk1=texture2D(tRock,z4W.xy*vec2(.1,.13)),rk2=texture2D(tRock,z4W.zy*vec2(.1,.13));vec3 cr=sRGBToLinear(mix(rk1,rk2,bz)).rgb*vec3(.9,.9,.95);
float dl=dot(cg,vec3(.33)),wr=smoothstep(.3,.6,vSp.y+(dl-.2)*.5),wdt=smoothstep(.25,.75,vSp.x+(dl-.2)*.9),ws=smoothstep(.2,.7,vSp.z);
vec3 tc=mix(mix(mix(cg,cs,ws),cd,wdt*(1.-ws)),cr,wr);diffuseColor.rgb*=tc;`)
      .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
{vec3 tn=mix(texture2D(tRockN,z4W.xy*vec2(.1,.13)).xyz,texture2D(tRockN,z4W.zy*vec2(.1,.13)).xyz,bz)*2.-1.;vec3 wn=normalize(vWn)+mix(vec3(tn.x,tn.y,0.),vec3(0.,tn.y,tn.x),bz)*.9;normal=normalize(mix(normal,normalize((viewMatrix*vec4(wn,0.)).xyz),wr));}`)}});
  const chunkGeo=(ci,cj,st)=>{const i0=ci*50,j0=cj*50,i1=Math.min(NX-1,i0+50),j1=Math.min(NV-1,j0+50),xs=[],js=[];for(let i=i0;i<i1;i+=st)xs.push(i);xs.push(i1);for(let j=j0;j<j1;j+=st)js.push(j);js.push(j1);
    const nx=xs.length,nz=js.length,p=[],n=[],u=[],c=[],s=[],h=[],ix=[],put=(i,j,dy)=>{const k=j*NX+i,x=X0+i*ST,v=V0+j*ST;p.push(x,HG[k]-dy,zv4(v));n.push(NRM[k*3],NRM[k*3+1],NRM[k*3+2]);u.push(x*.25,-zv4(v)*.25);c.push(COL[k*3],COL[k*3+1],COL[k*3+2]);s.push(SPL[k*3],SPL[k*3+1],SPL[k*3+2]);h.push(SHD[k])};
    for(const j of js)for(const i of xs)put(i,j,0);for(let b=0;b<nz-1;b++)for(let a=0;a<nx-1;a++){const q=b*nx+a;ix.push(q,q+1,q+nx,q+1,q+nx+1,q+nx)}
    const edge=(list)=>{const k0=p.length/3;list.forEach(([i,j])=>put(i,j,2.2));list.forEach(([i,j],q)=>{if(!q)return;const a=js.indexOf(list[q-1][1])*nx+xs.indexOf(list[q-1][0]),b=js.indexOf(j)*nx+xs.indexOf(i);ix.push(a,b,k0+q-1,b,k0+q,k0+q-1,b,a,k0+q-1,k0+q,b,k0+q-1)})};
    edge(xs.map(i=>[i,j0]));edge(xs.map(i=>[i,j1]));edge(js.map(j=>[i0,j]));edge(js.map(j=>[i1,j]));
    const g=new THREE.BufferGeometry(),A=(nm,a,k)=>g.setAttribute(nm,new THREE.Float32BufferAttribute(a,k));A('position',p,3);A('normal',n,3);A('uv',u,2);A('color',c,3);A('sp',s,3);A('shade',h,1);g.setIndex(ix);return g};
  let terrT=0;for(let cj=0;cj<Math.ceil((NV-1)/50);cj++)for(let ci=0;ci<6;ci++){const g0=chunkGeo(ci,cj,1),g1=chunkGeo(ci,cj,5),a=new THREE.Mesh(g0,terrM),b=new THREE.Mesh(g1,terrM),s=new THREE.Mesh(g1,Z4.depthM);a.receiveShadow=b.receiveShadow=true;b.userData.lod=true;s.castShadow=true;s.visible=false;s.position.y=-.9;s.userData.lod=true;Z4.prox.push(s);
    g0.computeBoundingSphere();g1.boundingSphere=g0.boundingSphere;G.add(a,b,s);Z4.chunks.push({a,b,c:g0.boundingSphere.center.clone(),t0:tris(g0),t1:tris(g1)});terrT+=tris(g0)}
  // the far country: a coarse skirt of land out to the mist
  {const p=[],c=[],ix=[],n=[],AX=[-640,-460,-330,-240,-175,-130,-100,-78,-52,-26,0,26,52,78,100,130,175,240,330,460,640],NA=AX.length-1;for(let j=0;j<=NA;j++)for(let i=0;i<=NA;i++){const x=AX[i],v=75+AX[j];const y=apronH(x,v)-.6-((Math.abs(x)<76&&v>-2&&v<151)?30:0);p.push(x,y,zv4(v));n.push(0,1,0);const f=.5+.5*vnoise(x/40,v/40);c.push(.1+.05*f,.17+.08*f,.06+.03*f)}
   for(let j=0;j<NA;j++)for(let i=0;i<NA;i++){const q=j*(NA+1)+i;ix.push(q,q+1,q+NA+1,q+1,q+NA+2,q+NA+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();
   const m=new THREE.Mesh(g,m4({vertexColors:true,roughness:1,envMapIntensity:.3,side:THREE.DoubleSide}));m.receiveShadow=false;m.frustumCulled=false;G.add(m);Z4.apron=m}
  // ---------- grass: clumps of blades on a grid of 10 m squares; three versions by distance; how many are drawn is set by the triangle budget ----------
  const grassD=(x,v)=>{if(v<.5||out4(x,v)||rimD(x,v)<5)return 0;const k=Math.min(sstep(.95,1.9,grid4(DP,x,v)),sstep(.5,1.2,grid4(D2,x,v)));if(k<=0||wet(x,v)>-.06||slopeN(x,v)<.72)return 0;const dS=Math.hypot(x-L4.S.x,v-L4.S.v),dR=Math.hypot(x-L4.ruins.x,v-L4.ruins.v);
    return k*sstep(7.2,9.5,dS)*lerp(.45,1,sstep(5,8.5,dR))*lerp(1,.34,clamp(woods(x,v)*1.4,0,1)*(clear(x,v)?.2:1))*(.7+.5*vnoise(x/5+3,v/5+8))};
  {const tg=[tuft4(0,1),tuft4(1,1),tuft4(2,1)],gm=m4({vertexColors:true,roughness:.8,side:THREE.DoubleSide,envMapIntensity:.3},{wind:'position.y*position.y*.15',noflip:true}),TT=tg.map(tris),E=new THREE.Euler(),Qq=new THREE.Quaternion(),V=new THREE.Vector3(),SV=new THREE.Vector3(),tmp=new Float32Array(1900*16),tc=new Float32Array(1900*3);Z4.gT=TT;
   for(let cv=0;cv<150;cv+=10)for(let cx=-75;cx<75;cx+=10){let n=0,ymin=1e9,ymax=-1e9;for(let i=0;i<1800;i++){const x=cx+rg()*10,v=cv+rg()*10,d=grassD(x,v);if(rg()>d)continue;const y=hv(x,v),lush=vnoise(x/4+1,v/4+8),t=clamp(vnoise(x/9+2,v/9)*1.3-.15,0,1),hh=RQ(.3,.5)*(.7+lush*.75)*(.75+.35*d),sc=RQ(.85,1.4),w=RQ(.85,1.12),sh=grid4(AOG,x,v);
       M.compose(V.set(x,y-.03,zv4(v)),Qq.setFromEuler(E.set(RQ(-.2,.2),rg()*6.3,RQ(-.2,.2))),SV.set(sc,hh,sc));tmp.set(M.elements,n*16);tc[n*3]=.2*lerp(.8,1.14,t)*w*sh;tc[n*3+1]=.4*lerp(.9,1.06,t)*w*sh;tc[n*3+2]=.06*lerp(.86,.66,t)*sh;n++;ymin=Math.min(ymin,y);ymax=Math.max(ymax,y)}
     if(n<12)continue;const im=new THREE.BufferAttribute(tmp.slice(0,n*16),16),ic=new THREE.BufferAttribute(tc.slice(0,n*3),3),ms=tg.map(g=>{const o=new THREE.InstancedMesh(g,gm,n);o.instanceMatrix=im;o.instanceColor=ic;o.frustumCulled=false;o.receiveShadow=true;o.visible=false;o.userData.lod=true;G.add(o);return o});
     Z4.cells.push({ms,n,x:cx+5,z:zv4(cv+5),y:(ymin+ymax)/2,box:new THREE.Box3(new THREE.Vector3(cx,ymin,zv4(cv+10)),new THREE.Vector3(cx+10,ymax+1,zv4(cv)))});Z4.blades+=n*14}
   Z4.held+=Z4.blades/14*TT[0]}
  // ---------- rocks: three sculpted kinds (baked), full and simple versions ----------
  const RG=k=>z4mesh('rock'+k)||new THREE.IcosahedronGeometry(1,k.endsWith('0')?2:1),rockM=bakedMat('rock',{},{});
  const RC=['A','B','C'].map(k=>new Scat({r:1.7,cy:0,lods:[{geo:[RG(k+'0')],mat:[rockM],d:42,cap:260},{geo:[RG(k+'1')],mat:[rockM],d:170}],sh:[{geo:RG(k+'1'),d:1e9,cap:260}]}));
  const rock=(k,x,v,s,o={})=>{const sy=o.sy||s,y=o.top!==undefined?o.top-.5*sy:hv(x,v)+(o.dy||0)*s;RC[k].add(x,y,zv4(v),s,o.rot!==undefined?o.rot:rg()*6.28,1,sy,o.tilt||0);if(o.solid)SC(x,zv4(v),(o.rad||.78)*s,o.top!==undefined?o.top:y+(k===2?1.5:k===1?.5:.5)*sy,y-2);return y};
  const plat=(x,v,top,s=2.3)=>{const g=hv(x,v)-.8;let t=top,k=0;while(t>g){const sy=k?RQ(1.7,2.6):1.5,ss=s*(k?RQ(1,1.22):1);RC[1].add(x+(k?RQ(-.25,.25):0),t-.5*sy,zv4(v)+(k?RQ(-.25,.25):0),ss,rg()*6.28,1,sy,0);t-=sy*.86;k++}SC(x,zv4(v),.8*s,top,g-1);return top};
  for(let t=0;t<470;t+=RQ(3.4,5.6)){let x,v;if(t<150){x=-72+RQ(-1,3);v=t}else if(t<300){x=-75+(t-150);v=147+RQ(-3,1)}else{x=72-RQ(-1,3);v=150-(t-300)}if(v<1.5&&Math.abs(x)<52)continue;const k=rg()<.5?1:rg()<.6?2:0,s=RQ(2.6,5.2);rock(k,x,v,s,{sy:s*RQ(.9,1.7),dy:-.1,tilt:.12})}
  for(let x=-71;x<-24;x+=RQ(2.6,4)){const v=103.6+(vnoise(x/5,3)-.5)*2.4;if(Math.abs(x+46)<2.6)continue;rock(rg()<.7?1:2,x,v+RQ(-.8,.8),RQ(2.2,3.8),{sy:RQ(3,6),dy:-.1,tilt:.08})}
  rock(1,-48.6,105,2.3,{top:23.0,sy:2.2,rot:.4});rock(1,-43.5,105,2.3,{top:23.0,sy:2.2,rot:1.3});rock(0,-49.5,102.2,1.5,{dy:.1});rock(0,-42.6,102.4,1.2,{dy:.1});
  L4.streamP.forEach((p,i)=>{if(i%5)return;const t=L4.streamP[Math.min(L4.streamP.length-1,i+1)],dx=t.x-p.x,dv=t.y-p.y,l=Math.hypot(dx,dv)||1,sd2=rg()<.5?1:-1,o=RQ(1.5,3.1);if(grid4(DP,p.x,p.y)<4)return;rock(0,p.x-dv/l*o*sd2,p.y+dx/l*o*sd2,RQ(.3,.95),{dy:.12,tilt:.5})});
  for(let i=0;i<150;i++){const x=RQ(-66,66),v=RQ(4,142);if(clear(x,v)||wet(x,v)>-.2)continue;const s=rg()<.75?RQ(.35,.9):RQ(1,1.9);rock(rg()<.8?0:2,x,v,s,{dy:.15,tilt:.4,solid:s>1,rad:.72})}
  for(let i=0;i<26;i++){const a=rg()*6.28,o=L4.lake,r=lakeR(o.x+Math.cos(a),o.v+Math.sin(a),o)+RQ(.2,1.6);rock(0,o.x+Math.cos(a)*r,o.v+Math.sin(a)*r,RQ(.3,1),{dy:.1,tilt:.5})}
  // ---------- undergrowth: ferns, bushes, flowers ----------
  const fernG=fern4(),fernC=new Scat({r:1.2,cy:.3,small:1,lods:[{geo:[fernG],mat:[m4({vertexColors:true,roughness:.7,side:THREE.DoubleSide,envMapIntensity:.4},{wind:'position.y*position.y*.12',flut:.012,sss:.4,noflip:true,near:1.7})],d:40,cap:900}]});
  for(let i=0;i<9000;i++){const x=RQ(-70,70),v=RQ(1,146),w=woods(x,v);if(rg()>w*1.1+.02*sstep(.2,-.6,wet(x,v)+1.2)||grid4(DP,x,v)<1.8||grid4(D2,x,v)<1||wet(x,v)>-.1||slopeN(x,v)<.7||out4(x,v)||Math.hypot(x-L4.S.x,v-L4.S.v)<11||Math.hypot(x-L4.ruins.x,v-L4.ruins.v)<9.5)continue;fernC.add(x,hv(x,v)-.04,zv4(v),RQ(.7,1.5),rg()*6.28,1,RQ(.7,1.3))}
  {const b=GB4(),rb=mkRng(21),V=new THREE.Vector3(),O=new THREE.Vector3();for(let i=0;i<420;i++){V.set(rb()-.5,rb()*.6,rb()-.5).normalize();const r=.55+.45*Math.pow(rb(),.5);O.set(V.x*r,V.y*r*.75+.1,V.z*r);const sh=lerp(.4,1.1,smooth(.2+.6*V.y+.3*r));leaf4(b,O,V.clone(),.24,rb,[sh*.9,sh,sh*.7])}
   const bushC=new Scat({r:1.2,cy:.4,small:1,lods:[{geo:[geo4(b)],mat:[leafM('sw_leaves_oak',{wind:'position.y*position.y*.03',flut:.015})],d:60,cap:260}]});
   for(let i=0;i<2600;i++){const x=RQ(-70,70),v=RQ(1,146),w=woods(x,v);if(rg()>w*.5+.03||clear(x,v)||wet(x,v)>-.15||slopeN(x,v)<.7||out4(x,v))continue;bushC.add(x,hv(x,v),zv4(v),RQ(.7,1.6),rg()*6.28,1,RQ(.7,1.3))}bushC.done(G)}
  {const {sg,hg}=flowerGeos(),wk='position.y*position.y*.15',PET=[[1,.78,.06],[1,.8,.1],[.2,.36,.95],[.25,.42,1],[1,1,.96],[.95,.4,.6],[1,.6,.1]],fl=new Scat({r:.6,cy:.2,small:1,col:1,lods:[{geo:[sg,hg],mat:[m4({color:lin(0x4f8a2c),roughness:.8},{wind:wk}),m4({vertexColors:true,roughness:.6,side:THREE.DoubleSide,envMapIntensity:.4},{wind:wk,noflip:true})],d:34,cap:1600}]});
   for(let c=0;c<620;c++){const cx=RQ(-66,66),cv=RQ(2,144);if(grassD(cx,cv)<.35||woods(cx,cv)>.5)continue;const pc=PET[(rg()*PET.length)|0],nf=6+((rg()*14)|0);for(let f=0;f<nf;f++){const a=rg()*6.3,r=.15+rg()*1.6,x=cx+Math.cos(a)*r,v=cv+Math.sin(a)*r;if(grassD(x,v)<.2)continue;fl.it.push([x,hv(x,v)-.02,zv4(v),RQ(1.5,2.4),rg()*6.3,1,RQ(.34,.6),.2,pc])}}fl.done(G);Z4.flowers=fl.n}
  fernC.done(G);
  buildSet4(G,rock,plat,zv4,rg,RQ,clear);
  RC.forEach(c=>c.done(G));TC.forEach(c=>c.done(G));
  // far-tree pictures
  Z4.imp=impostors4(KIND.map(k=>({bark:k.g0.bark,leaf:k.g0.leaf,h:k.g0.h,r:Math.max(k.g0.r,1),barkT:tex(k.bk),leafT:tex(k.lf)})));G.add(Z4.imp.mesh);
  APR.n=APR.it.length;APR.L=[];APR.S=[];APR.cnt=[];APR.X=new Float32Array(APR.n*6);APR.it.forEach((t,i)=>APR.X.set([t[0],t[1]+5,t[2],8,t[4],t[5]],i*6));
  APR.run=function(cx,cy,cz,pl){const I=Z4.imp,X=this.X;for(let i=0,o=0;i<this.n;i++,o+=6){const x=X[o],y=X[o+1],z=X[o+2];if(pl){let vis=true;for(let p=0;p<6;p++){const q=pl[p];if(q.normal.x*x+q.normal.y*y+q.normal.z*z+q.constant<-8){vis=false;break}}if(!vis)continue}if(I.n>=I.cap)break;const a=I.n*4,t=this.it[i];I.A[a]=x;I.A[a+1]=t[1];I.A[a+2]=z;I.A[a+3]=t[3];I.B[a]=t[4];I.B[a+1]=t[9];I.B[a+2]=t[5];I.n++}return 0};APR.shadow=()=>0;APR.held=0;Z4.cls.push(APR);
  // the shade trees throw on the ground far away, where the real shadow picture does not reach (stamped into the ground mesh above); now total it all up
  Z4.trees=TREES.length;Z4.kinds=KIND.map((k,i)=>({nm:k.nm,tris:k.g0.tris,n:TC[i].n}));
  for(const c of Z4.cls)Z4.held+=c.held||0;Z4.held+=terrT+(Z4.setTris||0);Z4.held=Math.round(Z4.held);
  z4lod=d=>{if(d&&!Z4.detail)sun.shadow.needsUpdate=true;Z4.detail=d};
  // sky paintings keep the "how far" the sky wrote, so far-off blur and haze treat them as far
  skyG.traverse(o=>{if(o.isMesh&&o.material.transparent)keepA(o.material)});
  const smr=renderer.shadowMap.render;renderer.shadowMap.render=function(l,s,c){if(Z4.noShadow)return;const on=zone>=2&&Z4.detail;if(on)for(const o of Z4.prox)o.visible=true;smr.call(this,l,s,c);if(on)for(const o of Z4.prox)o.visible=false};
  Z4.ready=true;Z4.buildMs=Math.round(performance.now()-t00);
}
