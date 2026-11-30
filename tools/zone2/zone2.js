/* ---------------- Zone 2: PS1 Creek ----------------
   A whole valley, built the way the late PS1 showpieces were built:
   - the ground is a grid of square "sectors", each with its own height, with straight rock walls where heights differ
     (Tomb Raider and Spyro levels worked like this). The same numbers draw the valley and hold Pip up.
   - all light is painted onto the corners of the triangles when the level is built: warm sun, cool shade, torch and crystal glow
   - far-away parts are swapped for simple untextured stand-ins instead of being hidden in fog (Spyro's trick)
   - the view to the east is one flat painting made from his pictures (Final Fantasy IX's trick) */
const V2={X0:-50,Z0:-61,cs:2.5,N:40,F:-5,WL:-5.85};
const T={CLIFF:0,FLOOR:1,WATER:2,PORCH:3,RAMP:4,PASS:5,LEDGE:6,LOOK:7,CAVE:8,ALC:9,CRAG:10,ISLE:11,CHAN:12,UP:13};
const SUN2=new THREE.Vector3(-.82,.52,.2).normalize(),AMB2=[.56,.62,.98],SUNC2=[1.2,1.05,.8];   // AMB2: the blue light in shade. SUNC2: the colour a face turns in full evening sun
const HAZE2=[216,206,214],MIST2=[214,226,222];
const LIGHTS2=[],CH2=[],PATH2=[[0,-60.5],[0,-68.5],[0,-81],[1.4,-90],[.6,-99],[0,-105.6],[0,-121.4],[-1,-130],[0,-138],[0,-143.5],[0,-160.9]];
// Good hiding places for the collectables that come next. Nothing is placed in them yet.
const HIDE_SPOTS=[
  {x:-17.5,y:-5.45,z:-154.6,note:'Behind the waterfall: the little cave you reach by hopping the stones through the falling water'},
  {x:-46.3,y:-5,z:-97.3,note:'Back corner of the torch-lit grotto, behind the blue crystals'},
  {x:31.7,y:-4.65,z:-109.9,note:'On the lake island, tucked behind the oak'},
  {x:30.05,y:-.5,z:-85.15,note:'On top of the ruined hut\'s chimney (climb the broken walls)'},
  {x:25.2,y:-5,z:-84.9,note:'Inside the ruined hut, in the dark corner under the scrap of roof'},
  {x:-33.18,y:1.1,z:-129.97,note:'Top of the tallest shrine column'},
  {x:-13.7,y:-2.6,z:-67.2,note:'West ledge under the lip of the porch (drop off the porch edge onto it)'},
  {x:46.6,y:1,z:-126.7,note:'Far corner of the overlook, squeezed between the boulder and the fence'},
  {x:43.6,y:-5.14,z:-103.4,note:'East shore nook where the lake pours out through the gorge'},
  {x:-27.6,y:-5.07,z:-78.2,note:'Behind the rock mesa in the south-west meadow'},
  {x:5.2,y:-5.25,z:-110.6,note:'Flat rock in the river, one jump east of the bridge'},
  {x:27.2,y:-5.1,z:-149.4,note:'Pocket between two crags at the very back of the north-east dell'}
];
let psSky=null,z2far=null,z2=null;
let seed3=90210;const rnd3=()=>{seed3=seed3+0x6D2B79F5|0;let t=Math.imul(seed3^seed3>>>15,1|seed3);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const R3=(a,b)=>a+rnd3()*(b-a);
const sm2=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const hash2=(i,j)=>{const s=Math.sin(i*91.7+j*47.3)*43758.5453;return s-Math.floor(s)};
function waterAt(x,z){   // the creek: plunge pool, stream, the wide crossing, the lake
  const seg=(ax,az,bx,bz,w)=>{const dx=bx-ax,dz=bz-az,t=clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1);return Math.hypot(x-ax-dx*t,z-az-dz*t)<w};
  const ell=(cx,cz,rx,rz)=>((x-cx)/rx)**2+((z-cz)/rz)**2<1;
  return ell(-17.5,-146.5,7,6)||seg(-17.5,-146,-18.5,-136,3)||seg(-18.5,-136,-17.5,-126,2.9)||seg(-17.5,-126,-10,-117,3.3)||ell(0,-113.5,13,7.6)||seg(10,-113,19,-110.5,3.6)||ell(30,-108.5,11.6,10.2);
}
function terrOf(i,j){   // which kind of ground each sector is
  const x=V2.X0+(i+.5)*2.5,z=V2.Z0-(j+.5)*2.5,B=(a,b,c,d)=>i>=a&&i<=b&&j>=c&&j<=d,ell=(cx,cz,rx,rz)=>((x-cx)/rx)**2+((z-cz)/rz)**2<1;
  if(B(18,21,33,39))return T.PASS;
  if(B(18,21,32,32))return T.FLOOR;   // the mouth of the pass is still meadow
  if(j<=1)return B(11,28,0,1)?T.PORCH:T.CLIFF;
  if(B(18,21,2,2))return T.PORCH;
  if(B(23,26,2,2)||B(13,16,2,2))return T.LEDGE;
  if(B(19,20,3,7))return T.RAMP;
  if(B(15,24,32,35))return T.CLIFF;
  if(B(1,4,14,17)||B(5,5,15,16))return T.CAVE;
  if(B(0,5,13,18))return T.CLIFF;
  if(B(12,13,36,37))return T.ALC;
  if(B(12,13,38,39))return T.CHAN;
  if(B(35,39,26,31))return T.LOOK;
  if(B(31,32,18,19))return T.ISLE;
  if(B(36,39,18,19))return T.WATER;
  if(j>=36||i<=1||i>=38)return T.CLIFF;
  if(!B(9,30,2,4)){const u=Math.abs(x)/45.5,v=Math.abs(z+109.5)/43.5,w=(vnoise(x*.16+3,z*.16+1)-.5)*.8;if(Math.pow(u,5)+Math.pow(v,5)>1+w)return T.CLIFF}
  if(ell(42,-93.5,6.5,3.2)||ell(-23,-79,4.4,3.6)||ell(21,-149,4.5,5)||ell(-42,-121,5,3))return T.CLIFF;
  if(waterAt(x,z))return T.WATER;
  if(B(27,34,26,31)||B(29,34,25,25))return T.UP;
  return T.FLOOR;
}
function buildZone2(){
  const G=Z[1],N=V2.N,cs=V2.cs,X0=V2.X0,Z0=V2.Z0,F=V2.F,WL=V2.WL;
  const far=new THREE.Group();far.visible=false;G.add(far);z2far=far;
  /* ---- pictures: his art, shrunk small and unsmoothed like a PS1 texture page ---- */
  grade('tex_grass','tex_ps_grass',(r,g,b)=>[r*.66,g*.8,b+g*.2]);grade('tex_dirt','tex_ps_dirt',(r,g,b)=>[r*.92,g*.9+8,b*.92+r*.08]);
  grade('tex_stone_top','tex_ps_cave',(r,g,b)=>[r*.78,g*.76,b*.84]);
  // waterfall: his water picture smeared downwards into streaks and lightened; and its brightest ripples alone, for glints
  {const s=mk(64,8),sg=s.getContext('2d');sg.drawImage(IMG.tex_water,0,0,64,8);const c=mk(64,64),g=c.getContext('2d');g.imageSmoothingEnabled=false;g.drawImage(s,0,0,64,64);
   const d=g.getImageData(0,0,64,64),p=d.data;for(let i=0;i<p.length;i+=4){const x=(i/4)%64,y=(i/4/64)|0,st=hash2(x*3.1,Math.floor(y/9+hash2(x,7)*5))>.62?1:0,k=.42+.4*st;p[i]=lerp(p[i],255,k);p[i+1]=lerp(p[i+1],255,k);p[i+2]=lerp(p[i+2],255,k*.9)}
   g.putImageData(d,0,0);IMG.tex_fall=c;
   const c2=mk(64,64),g2=c2.getContext('2d');g2.drawImage(IMG.tex_water,0,0,64,64);const d2=g2.getImageData(0,0,64,64),q=d2.data;
   for(let i=0;i<q.length;i+=4){const l=(q[i]*.3+q[i+1]*.59+q[i+2]*.11),v=clamp((l-168)/50,0,1)*255;q[i]=v;q[i+1]=v;q[i+2]=v*.92;q[i+3]=255}g2.putImageData(d2,0,0);IMG.tex_glint=c2;
   const c3=mk(32,64),g3=c3.getContext('2d'),d3=g3.createImageData(32,64),r=d3.data;
   for(let y=0;y<64;y++)for(let x=0;x<32;x++){const e=Math.sin(x/31*PI),st=.55+.45*hash2(Math.floor(x/3),3),v=255*e*e*st,i=(y*32+x)*4;r[i]=v;r[i+1]=v*.9;r[i+2]=v*.62;r[i+3]=255}g3.putImageData(d3,0,0);IMG.tex_shaft=c3}
  // one page holding every plant and prop picture (PS1 games packed sprites into 256-wide "texture pages")
  const AT={};
  {const A=mk(512,256),g=A.getContext('2d');
   const put=(n,x,y,w,h)=>{const c=IMG[n],s=Math.min((w-2)/c.width,(h-2)/c.height),dw=Math.max(1,Math.round(c.width*s)),dh=Math.max(1,Math.round(c.height*s)),dx=x+Math.round((w-dw)/2),dy=y+h-1-dh;g.drawImage(c,dx,dy,dw,dh);
     const d=g.getImageData(dx,dy,dw,dh).data;let r=0,gg=0,b=0,k=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>128){r+=d[i];gg+=d[i+1];b+=d[i+2];k++}k=k||1;
     AT[n]={u0:dx/512,u1:(dx+dw)/512,v0:1-(dy+dh)/256,v1:1-dy/256,asp:dw/dh,flat:[r/k/255,gg/k/255,b/k/255]}};
   put('tree_pine',0,0,128,128);put('tree_oak',128,0,128,128);put('tree_birch',256,0,128,128);put('torch_post',384,0,64,128);put('signpost',448,0,64,128);
   ['bush','grass_tuft','flowers_yellow','flowers_blue','reeds','fence','lilypad','rock_small'].forEach((n,i)=>put(n,i*64,128,64,64));
   ['cloud_1','cloud_2'].forEach((n,i)=>put(n,i*128,192,128,64));
   const d=g.getImageData(0,0,512,256),p=d.data;for(let i=3;i<p.length;i+=4)p[i]=p[i]>110?255:0;g.putImageData(d,0,0);IMG.ps_atlas=A}
  const bk={vc:true,baked:true,lod:true},FS=THREE.FrontSide,DS=THREE.DoubleSide;
  const MAT={grass:ps1('tex_ps_grass',[1,1,1],64,FS,bk),dirt:ps1('tex_ps_dirt',[1,1,1],64,FS,bk),cliff:ps1('tex_cliff',[1,1,1],64,FS,bk),bank:ps1('tex_creekbank',[1,1,1],64,FS,bk),
    stone:ps1('tex_stone_side',[1,1,1],64,FS,bk),stonetop:ps1('tex_stone_top',[1,1,1],64,FS,bk),cave:ps1('tex_ps_cave',[1,1,1],64,FS,bk),planks:ps1('tex_planks',[1,1,1],64,FS,bk),
    roof:ps1('sw_roof',[1,1,1],64,DS,bk),rock:ps1('sw_rock',[1,1,1],64,FS,bk),bark:ps1('sw_bark',[1,1,1],32,FS,bk),
    water:ps1('tex_water',[1,1,1],64,FS,{vc:true,baked:true,lod:true,wave:.045,shim:.1}),glint:ps1('tex_glint',[1,1,1],64,FS,{vc:true,baked:true,add:true}),
    plants:ps1('ps_atlas',[1,1,1],0,DS,{vc:true,baked:true,flatA:true})};
  const LOM2=ps1('__white',[1,1,1],2,DS,{vc:true,baked:true}),LOMP=ps1('__white',[1,1,1],2,FS,{vc:true,baked:true}),CRM=ps1('__white',[1,1,1],2,DS,{vc:true,baked:true});LOMP.polygonOffset=true;LOMP.polygonOffsetFactor=-2;LOMP.polygonOffsetUnits=-2;
  MAT.path=ps1('tex_ps_dirt',[1,1,1],64,FS,bk);MAT.path.polygonOffset=true;MAT.path.polygonOffsetFactor=-2;MAT.path.polygonOffsetUnits=-2;PSU.light.value=SUN2;
  const FLAT={};
  for(const k in MAT)FLAT[k]=MAT[k].userData.flat;
  const SHM=new THREE.MeshBasicMaterial({map:blobT,transparent:true,opacity:.6,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,color:0x1a2040});

  /* ---- 1. the sector map ---- */
  const TT=[];for(let j=0;j<N;j++){TT.push([]);for(let i=0;i<N;i++)TT[j].push(terrOf(i,j))}
  // some cliff tops stand a storey higher, so the skyline is stepped
  for(let j=3;j<N;j++)for(let i=0;i<N;i++)if(TT[j][i]===T.CLIFF&&vnoise(i*.45+7,j*.45+2)>.6&&!(i<=6&&j>=12&&j<=19)&&!(i>=10&&i<=15&&j>=35)&&!(i>=14&&i<=25&&j>=31))TT[j][i]=T.CRAG;
  const tAt=(i,j)=>i<0||j<0||i>=N||j>=N?T.CLIFF:TT[j][i];
  const xn=i=>X0+i*cs,zn=j=>Z0-j*cs;
  const dSeg=(x,z,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz),0,1);return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t)};
  const pathD=(x,z)=>{let m=1e9;for(let k=1;k<PATH2.length;k++)m=Math.min(m,dSeg(x,z,PATH2[k-1],PATH2[k]));return m};
  // the meadow rolls gently, but lies flat under the path and the ruins
  const calm=(x,z)=>Math.min(sm2((pathD(x,z)-2.6)/3.5),sm2((Math.hypot(x-27.5,z+82.7)-6.5)/3),sm2((Math.hypot(x+33.5,z+133)-5.5)/3),sm2((Math.hypot(x+35,z+101)-3)/3),sm2((Math.hypot(x,z+142.5)-6.5)/3));
  const hCliff=(x,z)=>5.4+3.6*vnoise(x*.07+11,z*.07+5)+1.8*sm2((-34-x)/8)+1.2*sm2((-148-z)/6)-1.4*sm2((z+72)/8);
  const TH=[];
  TH[T.CLIFF]=hCliff;TH[T.CRAG]=(x,z)=>hCliff(x,z)+3.2;TH[T.FLOOR]=(x,z)=>F+(vnoise(x*.13+2,z*.13+9)-.5)*.9*calm(x,z);TH[T.WATER]=()=>F-2.2;TH[T.PORCH]=()=>0;
  TH[T.RAMP]=(x,z)=>-5*clamp((-68.5-z)/12.5,0,1);TH[T.PASS]=(x,z)=>F+5*clamp((-143.5-z)/15,0,1);TH[T.LEDGE]=()=>-2.6;TH[T.LOOK]=(x,z)=>1;TH[T.CAVE]=()=>F;
  TH[T.ALC]=()=>F-.45;TH[T.ISLE]=()=>F+.35;TH[T.CHAN]=()=>5;TH[T.UP]=(x,z)=>F+1.4;
  const UND=new Set([T.CLIFF,T.CRAG,T.FLOOR]),HC2={};
  // height of a sector of kind t at grid corner (i,j). Rolling ground is set on every second corner and averaged between,
  // so the simple far-away version of the ground lines up with the detailed one exactly.
  const hv=(t,i,j)=>{const k=t*10000+j*100+i;if(HC2[k]!==undefined)return HC2[k];let h;
    if(!UND.has(t))h=TH[t](xn(i),zn(j));else{const i0=i&~1,i1=i0+(i&1)*2,j0=j&~1,j1=j0+(j&1)*2,f=TH[t];h=(f(xn(i0),zn(j0))+f(xn(i1),zn(j0))+f(xn(i0),zn(j1))+f(xn(i1),zn(j1)))/4}
    return HC2[k]=h};
  const ROOF={[T.CAVE]:{ceil:(i,j)=>F+4.2+hash2(i,j)*.9,cap:T.CLIFF},[T.ALC]:{ceil:()=>F+2.7,cap:T.CHAN}};
  // blocks of 2x2 sectors that are all one kind: far away they are drawn as one square
  const UB=[];for(let J=0;J<N/2;J++){UB.push([]);for(let I=0;I<N/2;I++){const t=TT[2*J][2*I];UB[J].push(t===TT[2*J][2*I+1]&&t===TT[2*J+1][2*I]&&t===TT[2*J+1][2*I+1]&&!ROOF[t]?t:-1)}}
  const ub=(I,J)=>I<0||J<0||I>=N/2||J>=N/2?-2:UB[J][I];
  /* ---- 2. nudge the grid so cliffs and banks are not ruler-straight ---- */
  const VX=[],VZ=[],FRZ=[];
  const hard=t=>t===T.PORCH||t===T.RAMP||t===T.PASS||t===T.LEDGE||t===T.ALC||t===T.CHAN||t===T.LOOK;
  for(let j=0;j<=N;j++){VX.push([]);VZ.push([]);FRZ.push([]);for(let i=0;i<=N;i++){
    let fr=i===0||j===0||i===N||j===N;for(const [a,b] of[[i-1,j-1],[i,j-1],[i-1,j],[i,j]])if(hard(tAt(a,b)))fr=true;
    const x=xn(i),z=zn(j);if(Math.abs(x)<5.1&&(Math.abs(z+106)<.1||Math.abs(z+121)<.1))fr=true;   // the banks the bridge sits on
    FRZ[j].push(fr);VX[j].push(x+(fr?0:(hash2(i+.3,j)-.5)*1.0));VZ[j].push(z+(fr?0:(hash2(i,j+.7)-.5)*1.0))}}
  const isWall=(a,b,c,d)=>{const s=tAt(a,b),t=tAt(c,d);return s!==t};
  for(let it=0;it<3;it++){const NX=VX.map(r=>r.slice()),NZ=VZ.map(r=>r.slice());
    for(let j=1;j<N;j++)for(let i=1;i<N;i++){if(FRZ[j][i])continue;const nb=[];
      if(isWall(i-1,j-1,i,j-1))nb.push([i,j-1]);if(isWall(i-1,j,i,j))nb.push([i,j+1]);if(isWall(i-1,j-1,i-1,j))nb.push([i-1,j]);if(isWall(i,j-1,i,j))nb.push([i+1,j]);
      if(nb.length!==2)continue;const ax=(VX[nb[0][1]][nb[0][0]]+VX[nb[1][1]][nb[1][0]])/2,az=(VZ[nb[0][1]][nb[0][0]]+VZ[nb[1][1]][nb[1][0]])/2;
      NX[j][i]=clamp(lerp(VX[j][i],ax,.5),xn(i)-1.05,xn(i)+1.05);NZ[j][i]=clamp(lerp(VZ[j][i],az,.5),zn(j)-1.05,zn(j)+1.05)}
    for(let j=0;j<=N;j++)for(let i=0;i<=N;i++){VX[j][i]=NX[j][i];VZ[j][i]=NZ[j][i]}}
  // corners in the middle of an edge of a one-kind block must sit exactly half-way (again so near and far versions line up)
  for(let j=0;j<=N;j++)for(let i=0;i<=N;i++){const oi=i&1,oj=j&1;if(!oi&&!oj)continue;
    if(oi&&oj){if(ub((i-1)/2,(j-1)/2)>=0){VX[j][i]=(VX[j-1][i-1]+VX[j-1][i+1]+VX[j+1][i-1]+VX[j+1][i+1])/4;VZ[j][i]=(VZ[j-1][i-1]+VZ[j-1][i+1]+VZ[j+1][i-1]+VZ[j+1][i+1])/4}}
    else if(oi){if(ub((i-1)/2,j/2)>=0||ub((i-1)/2,j/2-1)>=0){VX[j][i]=(VX[j][i-1]+VX[j][i+1])/2;VZ[j][i]=(VZ[j][i-1]+VZ[j][i+1])/2}}
    else if(ub(i/2,(j-1)/2)>=0||ub(i/2-1,(j-1)/2)>=0){VX[j][i]=(VX[j-1][i]+VX[j+1][i])/2;VZ[j][i]=(VZ[j-1][i]+VZ[j+1][i])/2}}
  /* ---- 3. what Pip stands on: find the sector under a point, then the height inside its two triangles ---- */
  const bary=(px,pz,ax,az,bx,bz,cx,cz)=>{const d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz),u=((bz-cz)*(px-cx)+(cx-bx)*(pz-cz))/d,v=((cz-az)*(px-cx)+(ax-cx)*(pz-cz))/d;return[u,v,1-u-v]};
  const LOC={i:0,j:0,w:null,tri:0};
  const locate=(x,z)=>{const i0=clamp(Math.floor((x-X0)/cs),0,N-1),j0=clamp(Math.floor((Z0-z)/cs),0,N-1);let best=-1e9;
    for(let dj=0;dj<3;dj++)for(let di=0;di<3;di++){const i=i0+[0,-1,1][di],j=j0+[0,-1,1][dj];if(i<0||j<0||i>=N||j>=N)continue;
      for(let k=0;k<2;k++){const w=k?bary(x,z,VX[j][i+1],VZ[j][i+1],VX[j+1][i+1],VZ[j+1][i+1],VX[j+1][i],VZ[j+1][i]):bary(x,z,VX[j][i],VZ[j][i],VX[j][i+1],VZ[j][i+1],VX[j+1][i],VZ[j+1][i]),m=Math.min(w[0],w[1],w[2]);
        if(m>best){best=m;LOC.i=i;LOC.j=j;LOC.w=w;LOC.tri=k;if(m>=0)return LOC}}}
    LOC.w=LOC.w.map(v=>clamp(v,0,1));return LOC};
  const hIn=(t,L)=>{const i=L.i,j=L.j,w=L.w;return L.tri?w[0]*hv(t,i+1,j)+w[1]*hv(t,i+1,j+1)+w[2]*hv(t,i,j+1):w[0]*hv(t,i,j)+w[1]*hv(t,i+1,j)+w[2]*hv(t,i,j+1)};
  const h2=(x,z)=>{const L=locate(x,z);return hIn(TT[L.j][L.i],L)};
  const kind=(x,z)=>{if(x<X0||x>X0+N*cs||z>Z0||z<Z0-N*cs)return-1;const L=locate(x,z);return TT[L.j][L.i]};
  solids.push({t:'h',x0:X0,x1:X0+N*cs,z0:Z0-N*cs,z1:Z0,fn:h2,wall:true});
  /* ---- 4. light, painted once: a height picture of everything that can cast a shadow, then sun, sky, bounce, torches ---- */
  const RS=1.25,RN=80,OR=new Float32Array(RN*RN);
  for(let j=0;j<RN;j++)for(let i=0;i<RN;i++){const L=locate(X0+(i+.5)*RS,Z0-(j+.5)*RS),t=TT[L.j][L.i];OR[j*RN+i]=hIn(ROOF[t]?ROOF[t].cap:t,L)}
  const occH=(x,z)=>{const i=Math.floor((x-X0)/RS),j=Math.floor((Z0-z)/RS);if(i<0)return 9+(X0-x)*.14;if(i>=RN)return-99;if(j<0)return Math.abs(x)<22.5?0:6;if(j>=RN)return 7;return OR[j*RN+i]};
  const occBox=(x0,x1,z0,z1,top)=>{for(let j=Math.max(0,Math.floor((Z0-Math.max(z0,z1))/RS));j<=Math.min(RN-1,Math.floor((Z0-Math.min(z0,z1))/RS));j++)for(let i=Math.max(0,Math.floor((Math.min(x0,x1)-X0)/RS));i<=Math.min(RN-1,Math.floor((Math.max(x0,x1)-X0)/RS));i++)OR[j*RN+i]=Math.max(OR[j*RN+i],top)};
  const sunVis=(x,y,z,t0=.8)=>{let res=1;for(let t=t0;t<48;t+=.8+t*.02){const d=y+SUN2.y*t-occH(x+SUN2.x*t,z+SUN2.z*t);if(d<-.4)return 0;res=Math.min(res,4.5*(d+.4)/t)}return clamp(res,0,1)};
  const ptLight=(x,y,z,nx,ny,nz,o)=>{for(const l of LIGHTS2){const dx=l.x-x,dy=l.y-y,dz=l.z-z,d2=dx*dx+dy*dy+dz*dz;if(d2>l.r*l.r*9)continue;const d=Math.sqrt(d2)||1,nl=nx===null?.8:Math.max(0,(nx*dx+ny*dy+nz*dz)/d)*.8+.2,c=1-d/(l.r*3),a=nl*c*c/(1+d2/(l.r*l.r)*1.4);o[0]+=l.c[0]*a;o[1]+=l.c[1]*a;o[2]+=l.c[2]*a}return o};
  // ins: 0 in the open, up to 1 deep inside a cave (no sun, little sky)
  const L2=(x,y,z,nx,ny,nz,ins=0,t0=.8)=>{const ndl=Math.max(0,nx*SUN2.x+ny*SUN2.y+nz*SUN2.z),sv=ins||ndl<=0?0:sunVis(x,y,z,t0),sky=(.8+.2*ny)*(ins?lerp(.62,.32,ins):1),w=sv*Math.min(1,ndl*1.6),bo=ins?0:(1-ny)*.5*(1-w),hot=Math.max(0,ndl-.62)*sv,cv=ins?[.94,.9,1.1]:[1,1,1];
    return ptLight(x,y,z,nx,ny,nz,[lerp(AMB2[0]*sky*cv[0],SUNC2[0],w)+.3*hot+.2*bo,lerp(AMB2[1]*sky*cv[1],SUNC2[1],w)+.14*hot+.13*bo,lerp(AMB2[2]*sky*cv[2],SUNC2[2],w)+.02*bo])};
  // light for flat cut-out pictures (plants), which have no "side"
  const LS=(x,y,z,ins=0)=>{const sv=ins?0:sunVis(x,y,z),k=ins?lerp(.62,.32,ins):.94,w=sv*.85;return ptLight(x,y,z,null,0,0,[lerp(AMB2[0]*k,SUNC2[0]*1.02,w),lerp(AMB2[1]*k,SUNC2[1]*1.02,w),lerp(AMB2[2]*k,SUNC2[2]*1.02,w)])};
  const insAt=(x,z)=>{const t=kind(x,z);return t===T.CAVE?clamp((-35.5-x)/7,.2,1):t===T.ALC?.45:0};
  const mul=(a,b)=>[a[0]*b[0],a[1]*b[1],a[2]*b[2]];
  /* ---- batches: the valley is cut into 25 chunks; each has a detailed version (hi) and a simple far version (lo) ---- */
  for(let c=0;c<25;c++)CH2.push({hi:{},lo:{p:[],u:[],c:[],f:[],ix:[]},x0:X0+(c%5)*20,z1:Z0-Math.floor(c/5)*20,near:true});
  const chunkAt=(x,z)=>CH2[clamp(Math.floor((Z0-z)/20),0,4)*5+clamp(Math.floor((x-X0)/20),0,4)];
  const bat=(ch,k)=>ch.hi[k]||(ch.hi[k]={p:[],u:[],c:[],f:[],ix:[]});
  const U0=[0,0];
  const pq=(B,a,b,c,d,ua,ub,uc,ud,ca,cb,cc,cd,fl,m)=>{const k=B.p.length/3;B.p.push(a[0],a[1],a[2],b[0],b[1],b[2],c[0],c[1],c[2],d[0],d[1],d[2]);B.u.push(ua[0],ua[1],ub[0],ub[1],uc[0],uc[1],ud[0],ud[1]);
    for(const q of[ca,cb,cc,cd])m?B.c.push(q[0]*m[0],q[1]*m[1],q[2]*m[2]):B.c.push(q[0],q[1],q[2]);if(fl)for(let q=0;q<4;q++)B.f.push(fl[0],fl[1],fl[2]);B.ix.push(k,k+1,k+2,k+1,k+3,k+2)};
  const pt=(B,a,b,c,ca,cb,cc,m)=>{const k=B.p.length/3;B.p.push(a[0],a[1],a[2],b[0],b[1],b[2],c[0],c[1],c[2]);B.u.push(0,0,0,0,0,0);for(const q of[ca,cb,cc])m?B.c.push(q[0]*m[0],q[1]*m[1],q[2]*m[2]):B.c.push(q[0],q[1],q[2]);B.ix.push(k,k+1,k+2)};
  // a face that looks the same near and far: textured in the hi batch, flat-coloured in the lo batch
  const face=(ch,key,a,b,c,d,ua,ub,uc,ud,ca,cb,cc,cd,lo=true)=>{pq(bat(ch,key),a,b,c,d,ua,ub,uc,ud,ca,cb,cc,cd);if(lo)pq(ch.lo,a,b,c,d,U0,U0,U0,U0,ca,cb,cc,cd,null,FLAT[key])};
  const geoOf=(B,fl)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(B.p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(B.u,2));g.setAttribute('color',new THREE.Float32BufferAttribute(B.c,3));if(fl)g.setAttribute('flatc',new THREE.Float32BufferAttribute(B.f,3));g.setIndex(B.ix);return g};
  /* ---- things that stand in the valley are declared first (so they can cast shadows), and drawn after the ground ---- */
  const LATER=[];
  // a block of stone, wood or rock with painted light on every corner
  const box=(x0,x1,z0,z1,top,bottom,key,{top:tk=key,s=3,solid=true,occ=true,lo=true,ins=0,tint=[1,1,1],ttint=tint}={})=>{
    if(solid)S(x0,x1,z0,z1,top,bottom);if(occ&&top-bottom>.8)occBox(x0,x1,z0,z1,top);
    LATER.push(()=>{const ch=chunkAt((x0+x1)/2,(z0+z1)/2),xa=Math.min(x0,x1),xb=Math.max(x0,x1),za=Math.max(z0,z1),zb=Math.min(z0,z1);   // za is the south (near) side
      const C=(x,y,z,nx,ny,nz,t)=>{const mx=(xa+xb)/2,mz=(za+zb)/2;return mul(L2(lerp(x,mx,.1)+nx*.35,y+(ny?.05:y<(top+bottom)/2?.25:-.1),lerp(z,mz,.1)+nz*.35,nx,ny,nz,ins,1.3),ny?ttint:(y<(top+bottom)/2?mul(t,[.8,.8,.86]):t))};
      const side=(ax,az,bx,bz,nx,nz)=>{const len=Math.hypot(bx-ax,bz-az),u0=(ax+az)/s;face(ch,key,[ax,bottom,az],[bx,bottom,bz],[ax,top,az],[bx,top,bz],[u0,bottom/s],[u0+len/s,bottom/s],[u0,top/s],[u0+len/s,top/s],C(ax,bottom,az,nx,0,nz,tint),C(bx,bottom,bz,nx,0,nz,tint),C(ax,top,az,nx,0,nz,tint),C(bx,top,bz,nx,0,nz,tint),lo)};
      side(xa,za,xb,za,0,1);side(xb,za,xb,zb,1,0);side(xb,zb,xa,zb,0,-1);side(xa,zb,xa,za,-1,0);
      face(ch,tk,[xa,top,za],[xb,top,za],[xa,top,zb],[xb,top,zb],[xa/s,-za/s],[xb/s,-za/s],[xa/s,-zb/s],[xb/s,-zb/s],C(xa,top,za,0,1,0),C(xb,top,za,0,1,0),C(xa,top,zb,0,1,0),C(xb,top,zb,0,1,0),lo)})};
  // a many-sided post: columns, stepping stones, the shrine floor
  const prism=(x,z,r,top,bottom,n,key,{top:tk=key,solid=true,rot=0,s=3,lo=true,taper=1,tint=[1,1,1]}={})=>{if(solid)SC(x,z,r*.94,top,bottom);if(top-bottom>.8)occBox(x-r*.7,x+r*.7,z-r*.7,z+r*.7,top);
    LATER.push(()=>{const ch=chunkAt(x,z),P=[],ins=insAt(x,z);for(let k=0;k<n;k++){const a=rot+k/n*PI*2;P.push([Math.sin(a),Math.cos(a)])}
      const ct=L2(x,top+.05,z,0,1,0,ins),cc=P.map(([sx,sz])=>mul(L2(x+sx*r*.8,top+.05,z+sz*r*.8,0,1,0,ins),tint));
      for(let k=0;k<n;k++){const a=P[k],b=P[(k+1)%n],mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2,l=Math.hypot(mx,mz),nx=mx/l,nz=mz/l,rb=r*taper;
        const cb=mul(L2(x+nx*(rb+.3),bottom+.3,z+nz*(rb+.3),nx,0,nz,ins,1.3),mul(tint,[.78,.78,.86])),c2=mul(L2(x+nx*(r+.3),top-.1,z+nz*(r+.3),nx,0,nz,ins,1.3),tint),u0=k*r*6.3/n/s,u1=(k+1)*r*6.3/n/s;
        face(ch,key,[x+a[0]*rb,bottom,z+a[1]*rb],[x+b[0]*rb,bottom,z+b[1]*rb],[x+a[0]*r,top,z+a[1]*r],[x+b[0]*r,top,z+b[1]*r],[u0,bottom/s],[u1,bottom/s],[u0,top/s],[u1,top/s],cb,cb,c2,c2,lo);
        const B=bat(ch,tk),i0=B.p.length/3;B.p.push(x,top,z,x+a[0]*r,top,z+a[1]*r,x+b[0]*r,top,z+b[1]*r);B.u.push(x/s,-z/s,(x+a[0]*r)/s,-(z+a[1]*r)/s,(x+b[0]*r)/s,-(z+b[1]*r)/s);B.c.push(...mul(ct,tint),...cc[k],...cc[(k+1)%n]);B.ix.push(i0,i0+1,i0+2);
        if(lo)pt(ch.lo,[x,top,z],[x+a[0]*r,top,z+a[1]*r],[x+b[0]*r,top,z+b[1]*r],mul(ct,tint),cc[k],cc[(k+1)%n],FLAT[tk])}})};
  // a low-poly boulder: every corner gets its own light, so one side glows warm and the other sits in blue shade
  const ICO=new THREE.IcosahedronGeometry(1,0);
  const rock=(x,y,z,sx,sy,sz,{solid=true,key='rock',tint=[1,1,1]}={})=>{if(solid){SC(x,z,Math.min(sx,sz)*.95,y+sy*1.05,y-1);occBox(x-sx*.6,x+sx*.6,z-sz*.6,z+sz*.6,y+sy*.7)}
    const rot=rnd3()*6;LATER.push(()=>{const ch=chunkAt(x,z),B=bat(ch,key),p=ICO.attributes.position,uv=ICO.attributes.uv,cr=Math.cos(rot),sr=Math.sin(rot),ins=insAt(x,z);
      for(let f=0;f<p.count;f+=3){const V=[],C=[],U=[];for(let k=0;k<3;k++){const ax=p.getX(f+k),ay=p.getY(f+k),az=p.getZ(f+k),rx=ax*cr+az*sr,rz=-ax*sr+az*cr,l=Math.hypot(rx/sx,ay/sy,rz/sz)||1;
          V.push([x+rx*sx,y+ay*sy+sy*.3,z+rz*sz]);C.push(mul(L2(x+rx*sx*1.25,y+ay*sy+sy*.3+.2,z+rz*sz*1.25,rx/sx/l,ay/sy/l,rz/sz/l,ins,1.2),mul(tint,ay<-.2?[.7,.7,.8]:[1,1,1])));U.push([uv.getX(f+k)*2,uv.getY(f+k)*2])}
        const i0=B.p.length/3;for(let k=0;k<3;k++){B.p.push(...V[k]);B.u.push(...U[k]);B.c.push(...C[k])}B.ix.push(i0,i0+1,i0+2);
        if(sx+sz>2.3&&f%6===0)pt(ch.lo,V[0],V[1],V[2],C[0],C[1],C[2],FLAT[key])}})};
  // a torch or crystal: a coloured glow painted onto everything near it
  const glowAt=(x,y,z,c,r)=>LIGHTS2.push({x,y,z,c,r});
  const TORCH=[],CRYS=[];
  const torch=(x,y,z)=>{glowAt(x,y+1.9,z,[1.9,1.0,.34],4.4);TORCH.push([x,y,z])};
  const crystal=(x,y,z,s,c)=>{glowAt(x,y+s*.7,z,c.map(v=>v*1.25),4.4*s);CRYS.push([x,y,z,s,c])};

  /* ---- 5. what stands where ---- */
  torch(-39.2,F,-97.2);torch(-42.6,F,-105.3);crystal(-46.4,F,-104.6,1,[.25,1.05,1.5]);crystal(-45.2,F,-96.9,.6,[.75,.4,1.5]);       // the grotto
  torch(-29.4,F,-129.6);torch(-29.4,F,-136.4);crystal(-33.5,F+1.5,-133,.8,[.3,1.2,1.4]);                      // the shrine
  crystal(-18.9,F-.45,-155.3,.55,[.3,.8,1.6]);                                                                // behind the waterfall
  torch(-6.6,F,-139.6);torch(6.6,F,-139.6);torch(22.9,F,-80.4);torch(-4.35,h2(-4.35,-149),-149);torch(4.35,h2(4.35,-154.5),-154.5);                                               // the misty pass, the hut door
  // bridge: two spans with a gap to jump, as before
  const BRZ=[-105.6,-112,-115,-121.4];
  box(-1.6,1.6,BRZ[0],BRZ[1],F+.3,F,'planks',{s:3.2,occ:false});box(-1.6,1.6,BRZ[2],BRZ[3],F+.3,F,'planks',{s:3.2,occ:false});
  for(const z of BRZ)for(const x of[-1.75,1.75])box(x-.16,x+.16,z+.16,z-.16,F+1.05,F-1.4,'planks',{s:1,solid:false,occ:false,lo:false});
  for(const [za,zb] of[[BRZ[0],BRZ[1]],[BRZ[2],BRZ[3]]])for(const x of[-1.75,1.75])box(x-.07,x+.07,za,zb,F+.95,F+.82,'planks',{s:2,solid:false,occ:false,lo:false});
  prism(5.2,-110.6,1.45,F-.25,WL-.6,7,'rock',{rot:.4,taper:1.22});                                                                          // flat rock in the river
  // ruined hut: broken walls you can climb, chimney, a scrap of roof
  {const hx0=23.5,hx1=31.5,hz0=-79,hz1=-86.5,st={top:'stonetop',s:2.5};
   box(hx0,hx0+1,hz0,-81.5,F+3.1,F-.3,'stone',st);box(hx0,hx0+1,-83.7,hz1,F+2.2,F-.3,'stone',st);                 // west wall with the doorway
   box(hx0+1,27.4,hz1+1,hz1,F+3.4,F-.3,'stone',st);box(27.4,hx1-1,hz1+1,hz1,F+1.5,F-.3,'stone',st);                // north wall, broken low at the east end
   box(hx1-1,hx1,hz0,-82,F+2.9,F-.3,'stone',st);box(hx1-1,hx1,-82,-83.6,F+1.6,F-.3,'stone',st);box(hx1-1,hx1,-83.6,hz1,F+2.9,F-.3,'stone',st);   // east wall with a window gap
   box(hx0+1,26,hz0,hz0-1,F+2.5,F-.3,'stone',st);box(26,29,hz0,hz0-1,F+1.2,F-.3,'stone',st);box(29,hx1-1,hz0,hz0-1,F+2.5,F-.3,'stone',st);        // south wall, broken in the middle
   box(29.2,30.9,-84.3,-85.9,F+4.5,F-.3,'stone',st);                                                               // chimney
   box(hx0+1,hx1-1,hz0-1,hz1+1,F+.04,F-.3,'stonetop',{s:2.5,solid:false,occ:false});                             // flagstone floor
   LATER.push(()=>{const ch=chunkAt(25,-85),c1=mul(LS(25,F+3.5,-84.5),[1,.96,.9]),c0=mul(c1,[.62,.6,.7]);                                          // roof scrap over the north-west corner
     face(ch,'roof',[hx0-.3,F+3.0,-82.9],[hx0-.3,F+3.3,hz1-.3],[26,F+4.7,-83.2],[26,F+4.9,hz1-.3],[0,0],[1.2,0],[0,1],[1.2,1],c0,c0,c1,c1);
     face(ch,'roof',[26,F+4.7,-83.2],[26,F+4.9,hz1-.3],[28.2,F+3.5,-84.6],[27.9,F+3.6,hz1-.3],[0,1],[1.2,1],[.3,.2],[1.2,.2],c1,c1,c0,c0)})}
  // shrine: a stone floor ringed by broken columns of rising height, crystal in the middle
  {const sx=-33.5,sz=-133;prism(sx,sz,4.3,F+.45,F-.4,8,'stone',{top:'stonetop',rot:.39});
   [[0,.75],[1,1.75],[2,3.05],[3,4.35],[4,5.65],[5,2.2]].forEach(([k,h])=>{const a=2.2+k*PI/3;prism(sx+Math.sin(a)*3.05,sz+Math.cos(a)*3.05,.88,F+.45+h,F+.4,6,'stone',{top:'stonetop',rot:k,taper:1.12})})}
  // overlook: old stone steps up the east cliff
  box(34.6,37.5,-130.4,-133.4,F+2.7,F+1.2,'stone',{top:'stonetop'});box(34.6,37.5,-133.4,-136.4,F+4.0,F+1.2,'stone',{top:'stonetop'});box(35.4,37.5,-136.4,-139.2,F+5.2,F+1.2,'stone',{top:'stonetop'});
  rock(45.2,1,-127.6,1.4,1.4,1.2);
  // stepping stones: lake shore to island to far shore, and through the waterfall
  for(const [x,z,r] of[[29.3,-100.7,1],[30.7,-103.5,.95],[31.1,-113.3,.95],[29.9,-116.3,1],[-14.1,-142.9,1],[-15.4,-145.9,.95],[-16.6,-148.8,.95]])prism(x,z,r,WL+.42,WL-.6,6,'rock',{rot:x,taper:1.25,lo:false});
  // fallen log across the stream
  S(-22.2,-12.8,-130.5,-131.6,F+.42,F-.6);
  LATER.push(()=>{const x0=-22.4,x1=-12.6,zc=-131.05,yc=F-.13,r=.56,ch=chunkAt(-17,zc),ring=x=>[0,1,2,3,4,5].map(k=>{const a=k*PI/3+.52;return{p:[x,yc+Math.cos(a)*r,zc+Math.sin(a)*r],n:[0,Math.cos(a),Math.sin(a)]}}),A=ring(x0),M=ring(-17.5),B=ring(x1);
    const lc=(q,dx)=>mul(L2(q.p[0]+dx,q.p[1]+q.n[1]*.3,q.p[2]+q.n[2]*.3,q.n[0],q.n[1],q.n[2],0,1.2),q.n[1]<-.2?[.7,.7,.82]:[1,1,1]);
    for(const [P,Q] of[[A,M],[M,B]])for(let k=0;k<6;k++){const a=P[k],b=P[(k+1)%6],c=Q[k],d=Q[(k+1)%6];face(ch,'bark',b.p,a.p,d.p,c.p,[b.p[0]/1.6,(k+1)/2],[a.p[0]/1.6,k/2],[d.p[0]/1.6,(k+1)/2],[c.p[0]/1.6,k/2],lc(b,0),lc(a,0),lc(d,0),lc(c,0))}
    for(const [R,sg] of[[A,-1],[B,1]]){const ctr=[R[0].p[0],yc,zc],cc=mul(L2(ctr[0]+sg*.3,yc,zc,sg,0,0,0,1.2),[1.15,1.05,.9]),Bt=bat(ch,'planks');for(let k=0;k<6;k++){const a=R[k],b=R[(k+1)%6],i0=Bt.p.length/3,o=sg>0?[a,b]:[b,a];Bt.p.push(...ctr,...o[0].p,...o[1].p);Bt.u.push(.5,.5,.5+o[0].n[2]*.4,.5+o[0].n[1]*.4,.5+o[1].n[2]*.4,.5+o[1].n[1]*.4);Bt.c.push(...cc,...cc,...cc);Bt.ix.push(i0,i0+1,i0+2)}}});
  // boulders
  for(const [x,z,s] of[[-9,-73,1.3],[11,-76,1],[-31,-88,1.5],[14,-95,1.1],[-8,-100,.9],[36,-73.5,1.6],[-39,-112,1.4],[-4.5,-125,.8],[13,-128,1.2],[24,-124,1],[-26,-146,1.3],[11.5,-140,1.1],[40,-97.5,1.3],[-36,-70,1.7],[17,-70.5,.9],[-20,-108,1],[33,-142,1.2],[-41,-140,1.5]])rock(x,h2(x,z)-.1,z,s*1.3,s*.95,s*1.1);
  for(const [x,z,s] of[[-9.5,-112,1],[8,-116.5,.8],[24,-102,.9],[35,-114,1],[-20.5,-143.5,.9],[-13.5,-149.3,.8],[-21.5,-149,1]])rock(x,WL-.45,z,s*1.2,s*.9,s,{solid:false});
  rock(-36.6,F-.2,-96.6,1.3,1.5,1.2);rock(-36.3,F-.2,-104.8,1.5,1.2,1.3);rock(-43,F-.2,-103.5,.9,.6,.8,{solid:false});

  /* ---- 6. the ground itself ---- */
  const P3=(t,i,j)=>[VX[j][i],t===T.WATER?WL-.35:hv(t,i,j),VZ[j][i]];
  const FKEY=t=>t===T.RAMP||t===T.PASS?'dirt':t===T.CAVE||t===T.ALC?'cave':t===T.CRAG?'rock':'grass';
  const nearWater=(i,j)=>[[i-1,j-1],[i,j-1],[i-1,j],[i,j]].some(([a,b])=>tAt(a,b)===T.WATER);
  const ftint=(t,x,z,i,j)=>{if(t===T.RAMP||t===T.PASS){const n=vnoise(x*.6+5,z*.45),k=t===T.PASS?.84:1;return[(1+.1*n)*k,(.96+.1*n)*k,(.9+.08*n)*k]}
    if(t===T.CAVE||t===T.ALC)return[.9,.86,.95];if(t===T.CRAG)return[.92,.9,.86];
    const n=vnoise(x/6+3,z/6),m=vnoise(x/2.3,z/2.3+9),k=clamp(n*1.25-.1+(m-.5)*.3,0,1);let c=[lerp(.76,1.1,k),lerp(.86,1.07,k),lerp(.92,.72,k)];
    if(t===T.CLIFF)c=mul(c,[.9,.92,.84]);
    if(t===T.FLOOR&&nearWater(i,j))c=c.map((v,q)=>lerp(v,[1.2,1.08,.72][q],.5));
    return c};
  // colour of a ground corner: its paint, times the light there, a touch darker at the foot of a wall
  const fcol=(t,i,j,ci,cj,flatN)=>{const x=lerp(VX[j][i],ci,.12),z=lerp(VZ[j][i],cj,.12),y=hv(t,i,j),R=ROOF[t],ins=R?insAt(ci,cj)||.3:0;let ao=1;
    for(const [a,b] of[[i-1,j-1],[i,j-1],[i-1,j],[i,j]]){const s=tAt(a,b);if(s!==t&&s!==T.WATER&&hv(s,i,j)>y+1.2)ao=.76}
    const sl=t===T.RAMP?[0,.93,.37]:t===T.PASS?[0,.95,.31]:[0,1,0],l=L2(x,y+.06,z,sl[0],sl[1],sl[2],ins);
    const c=mul(mul(l,ftint(t,VX[j][i],VZ[j][i],i,j)),[ao,ao,ao*1.04]);
    if(t===T.PORCH){const k=sm2((VZ[j][i]+66)/4.6);return c.map((v,q)=>lerp(v,SEAM2[q],k))}return c};   // the porch blends into zone 1's brighter meadow
  const SEAM2=[1.517,1.276,.215],SEAMP=[1.242,1.18,.94];   // measured so the porch grass meets zone 1's grass without a hard colour line
  const cellC=(i,j)=>[(VX[j][i]+VX[j][i+1]+VX[j+1][i]+VX[j+1][i+1])/4,(VZ[j][i]+VZ[j][i+1]+VZ[j+1][i]+VZ[j+1][i+1])/4];
  const flo=(B,t,i0,j0,n,key,m)=>{const [cx,cz]=n===1?cellC(i0,j0):[VX[j0+1][i0+1],VZ[j0+1][i0+1]],a=P3(t,i0,j0),b=P3(t,i0+n,j0),c=P3(t,i0,j0+n),d=P3(t,i0+n,j0+n),s=key==='dirt'?3.2:key==='cave'?4:5;
    pq(B,a,b,c,d,[a[0]/s,-a[2]/s],[b[0]/s,-b[2]/s],[c[0]/s,-c[2]/s],[d[0]/s,-d[2]/s],fcol(t,i0,j0,cx,cz),fcol(t,i0+n,j0,cx,cz),fcol(t,i0,j0+n,cx,cz),fcol(t,i0+n,j0+n,cx,cz),null,m)};
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const t=TT[j][i],ch=CH2[Math.floor(j/8)*5+Math.floor(i/8)],R=ROOF[t];
    if(t!==T.WATER&&t!==T.CHAN){const key=FKEY(t);flo(bat(ch,key),t,i,j,1,key);
      const u=UB[j>>1][i>>1];if(u<0)flo(ch.lo,t,i,j,1,key,FLAT[key]);else if(!(i&1)&&!(j&1))flo(ch.lo,t,i,j,2,key,FLAT[key])}
    if(R){   // caves: a rock ceiling inside, and the cliff top carrying on over it
      const ins=insAt(...cellC(i,j))||.3,V=(a,b)=>[VX[b][a],R.ceil(a,b),VZ[b][a]],cc=(a,b)=>mul(L2(lerp(VX[b][a],cellC(i,j)[0],.15),R.ceil(a,b)-.1,lerp(VZ[b][a],cellC(i,j)[1],.15),0,-1,0,ins),[.8,.78,.9]);
      face(ch,'cave',V(i+1,j),V(i,j),V(i+1,j+1),V(i,j+1),[i+1,j],[i,j],[i+1,j+1],[i,j+1],cc(i+1,j),cc(i,j),cc(i+1,j+1),cc(i,j+1));
      if(R.cap!==T.CHAN){const key=FKEY(R.cap),[cx,cz]=cellC(i,j);const a=P3(R.cap,i,j),b=P3(R.cap,i+1,j),c=P3(R.cap,i,j+1),d=P3(R.cap,i+1,j+1);
        face(ch,key,a,b,c,d,[a[0]/5,-a[2]/5],[b[0]/5,-b[2]/5],[c[0]/5,-c[2]/5],[d[0]/5,-d[2]/5],fcol(R.cap,i,j,cx,cz),fcol(R.cap,i+1,j,cx,cz),fcol(R.cap,i,j+1,cx,cz),fcol(R.cap,i+1,j+1,cx,cz))}}}
  for(let i=11;i<=28;i++){const ch=CH2[Math.floor(i/8)],a=[xn(i),-.03,-60.3],b=[xn(i+1),-.03,-60.3],c=[xn(i),-.03,-61.8],d=[xn(i+1),-.03,-61.8];face(ch,'grass',a,b,c,d,[a[0]/5,12.06],[b[0]/5,12.06],[a[0]/5,12.2],[b[0]/5,12.2],SEAM2,SEAM2,SEAM2,SEAM2)}
  // walls: wherever two neighbouring sectors are solid at different heights, a rock face fills the difference
  const spans=(t,i,j)=>{const R=ROOF[t],f=t===T.WATER?WL-.35:hv(t,i,j);return R?[[-99,f],[R.ceil(i,j),hv(R.cap,i,j)]]:[[-99,f]]};
  const av=v=>(v[0]+v[1])/2;
  const sub=(SA,SB)=>{let out=SA;for(const b of SB){const nx=[];for(const a of out){if(av(b.hi)<=av(a.lo)+.03||av(b.lo)>=av(a.hi)-.03){nx.push(a);continue}if(av(b.lo)>av(a.lo)+.03)nx.push({lo:a.lo,hi:b.lo});if(av(b.hi)<av(a.hi)-.03)nx.push({lo:b.hi,hi:a.hi})}out=nx}return out};
  const LV=[-1.8,1.6,5,8.4];
  // one wall between corner p and corner q: solid sector S on one side, open sector E on the other
  const wallPieces=(pi,pj,qi,qj,tS,tE,sc,ec,hiCh,loCh,wantHi,wantLo)=>{
    const mk2=(t)=>{const a=spans(t,pi,pj),b=spans(t,qi,qj);return a.map((s,k)=>({lo:[s[0],b[k][0]],hi:[s[1],b[k][1]]}))};
    const pieces=sub(mk2(tS),mk2(tE));if(!pieces.length)return;
    let px=VX[pj][pi],pz=VZ[pj][pi],qx=VX[qj][qi],qz=VZ[qj][qi],nx=-(qz-pz),nz=qx-px;const nl=Math.hypot(nx,nz)||1;nx/=nl;nz/=nl;
    let flip=false;if(nx*(ec[0]-sc[0])+nz*(ec[1]-sc[1])<0){flip=true;nx=-nx;nz=-nz}
    const RE=ROOF[tE],along=Math.abs(qx-px)>Math.abs(qz-pz);
    for(const pc of pieces){const lo=[Math.max(pc.lo[0],-9),Math.max(pc.lo[1],-9)],hi=[Math.max(pc.hi[0],lo[0]),Math.max(pc.hi[1],lo[1])];if(av(hi)-av(lo)<.04)continue;
      const inside=RE&&av(hi)<=(RE.ceil(pi,pj)+RE.ceil(qi,qj))/2+.06,ins=inside?insAt(ec[0],ec[1])||.3:0;
      const bankish=tE===T.WATER&&av(hi)<F+.8&&(tS===T.FLOOR||tS===T.ISLE||tS===T.UP),key=bankish?'bank':inside?'cave':'cliff',s=bankish?5:6;
      const grassTop=!inside&&!ROOF[tS]&&(FKEY(tS)==='grass')&&Math.abs(av(hi)-(hv(tS,pi,pj)+hv(tS,qi,qj))/2)<.05;
      const col=(x,z,y,k,tall)=>{const l0=L2(x+nx*.55,y+(k?-.15:.25),z+nz*.55,nx,0,nz,ins,1.5),l=bankish?mul(l0,[.84,.86,.92]):l0,tn=inside?[.86,.82,.95]:k?(grassTop&&k===1?[.98,1.04,.84]:[1,1,1]):(tall?[.8,.8,.9]:[.9,.9,.94]);const v=.86+.28*hash2(Math.round(x*3)+Math.round(y*.6)*17.1,Math.round(z*3));return mul(l,[tn[0]*v,tn[1]*v,tn[2]*(v*.5+.5)])};
      const tall=av(hi)-av(lo)>1.5,uP=(along?px:pz)/s,uQ=(along?qx:qz)/s;
      const emit=(B,l0,l1,h0,h1,k0,k1,m)=>{const a=[px,l0,pz],b=[qx,l1,qz],c=[px,h0,pz],d=[qx,h1,qz],ca=col(px,pz,l0,k0,tall),cb=col(qx,qz,l1,k0,tall),cc=col(px,pz,h0,k1,tall),cd=col(qx,qz,h1,k1,tall);
        if(flip)pq(B,b,a,d,c,[uQ,l1/s],[uP,l0/s],[uQ,h1/s],[uP,h0/s],cb,ca,cd,cc,null,m);else pq(B,a,b,c,d,[uP,l0/s],[uQ,l1/s],[uP,h0/s],[uQ,h1/s],ca,cb,cc,cd,null,m)};
      const cuts=LV.filter(v=>v>Math.max(lo[0],lo[1])+.7&&v<Math.min(hi[0],hi[1])-.7);
      if(wantLo)emit(loCh.lo,lo[0],lo[1],hi[0],hi[1],0,1,FLAT[key]);   // far version: one face, no rows
      if(wantHi){const B=bat(hiCh,key);let a0=lo[0],a1=lo[1],k0=0;for(const v of cuts){emit(B,a0,a1,v,v,k0,.5);a0=a1=v;k0=.5}emit(B,a0,a1,hi[0],hi[1],k0,1)}}};
  const wallEdge=(ai,aj,bi,bj,pi,pj,qi,qj)=>{   // sectors A and B share the edge p-q
    const tA=tAt(ai,aj),tB=tAt(bi,bj);if(tA===tB||ai<0||aj<0||bi>=N||bj>=N)return;
    const ch=CH2[Math.floor(aj/8)*5+Math.floor(ai/8)],ca=cellC(ai,aj),cb=cellC(bi,bj);
    // far version: two one-kind blocks side by side share one long wall
    const uA=ub(ai>>1,aj>>1),uB=ub(bi>>1,bj>>1),merged=uA>=0&&uB>=0;
    wallPieces(pi,pj,qi,qj,tA,tB,ca,cb,ch,ch,true,!merged);wallPieces(pi,pj,qi,qj,tB,tA,cb,ca,ch,ch,true,!merged);
    if(merged&&!(pi&1)&&!(pj&1)){const q2i=pi+(qi-pi)*2,q2j=pj+(qj-pj)*2;wallPieces(pi,pj,q2i,q2j,tA,tB,ca,cb,ch,ch,false,true);wallPieces(pi,pj,q2i,q2j,tB,tA,cb,ca,ch,ch,false,true)}};
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){if(i<N-1)wallEdge(i,j,i+1,j,i+1,j,i+1,j+1);if(j<N-1)wallEdge(i,j,i,j+1,i,j+1,i+1,j+1)}
  // path: a ribbon of his dirt picture laid along the route
  {const pts=[];for(let k=1;k<PATH2.length;k++){const a=PATH2[k-1],b=PATH2[k],n=Math.max(1,Math.round(Math.hypot(b[0]-a[0],b[1]-a[1])/2.4));for(let q=k===1?0:1;q<=n;q++)pts.push([lerp(a[0],b[0],q/n),lerp(a[1],b[1],q/n)])}
   const row=k=>{const p=pts[k],a=pts[Math.max(0,k-1)],b=pts[Math.min(pts.length-1,k+1)],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1,nx=-dz/l,nz=dx/l;
     return[-1.6,0,1.6].map(s=>{const x=p[0]+nx*s,z=p[1]+nz*s,y=h2(x,z)+.035,n=vnoise(x*.6+5,z*.45),l2=L2(x,y+.05,z,0,1,0),e=s?[.8,.72,.62]:[1.1,1.04,.96],sm=sm2((z+66)/5);
       return{p:[x,y,z],u:[s/3.2+.5,-p[1]/3.2],c:mul(l2,e.map(v=>v*(1+.1*n))).map((v,q)=>lerp(v,SEAMP[q]*(s?.97:1),sm))}})};
   for(let k=1;k<pts.length;k++){const z=pts[k][1],t=kind(pts[k][0],(pts[k][1]+pts[k-1][1])/2);if(t===T.WATER||t===T.RAMP)continue;const A=row(k-1),B=row(k),ch=chunkAt(pts[k][0],z),bt=bat(ch,'path');
     const lp=ch.lop||(ch.lop={p:[],u:[],c:[],f:[],ix:[]});
     for(let s=0;s<2;s++){pq(bt,A[s].p,A[s+1].p,B[s].p,B[s+1].p,A[s].u,A[s+1].u,B[s].u,B[s+1].u,A[s].c,A[s+1].c,B[s].c,B[s+1].c);pq(lp,A[s].p,A[s+1].p,B[s].p,B[s+1].p,U0,U0,U0,U0,A[s].c,A[s+1].c,B[s].c,B[s+1].c,null,FLAT.path)}}}

  /* ---- 7. water ---- */
  const WCELL=(i,j)=>{const t=tAt(i,j);return t===T.WATER};
  const wv=(i,j,y)=>[VX[j][i],y,VZ[j][i]];
  const wcol=(i,j,y)=>{const x=VX[j][i],z=VZ[j][i],shore=[[i-1,j-1],[i,j-1],[i-1,j],[i,j]].some(([a,b])=>a>=0&&b>=0&&a<N&&b<N&&!WCELL(a,b)&&tAt(a,b)!==T.CHAN&&tAt(a,b)!==T.ALC),sv=y>0?1:sunVis(x,y+.1,z),n=vnoise(x/4,z/4);
    const fallFoot=Math.hypot(x+17.5,z+150.2)<3.4,base=shore||fallFoot?[1.3,1.38,1.36]:[.74+.14*n,.88+.1*n,1.02],li=[lerp(.6,1.06,sv),lerp(.68,1.02,sv),lerp(.96,.98,sv)];return{c:mul(base,li),sv,shore}};
  const wq=(ch,i,j,n,y,hi,lo)=>{const a=wv(i,j,y),b=wv(i+n,j,y),c=wv(i,j+n,y),d=wv(i+n,j+n,y),A=wcol(i,j,y),B=wcol(i+n,j,y),C=wcol(i,j+n,y),D=wcol(i+n,j+n,y),u=p=>[p[0]/6,-p[2]/6];
    if(hi){pq(bat(ch,'water'),a,b,c,d,u(a),u(b),u(c),u(d),A.c,B.c,C.c,D.c);
      const g=q=>q.shore?[0,0,0]:[.5*q.sv,.46*q.sv,.36*q.sv];if(A.sv+B.sv+C.sv+D.sv>.4){const up=p=>[p[0],p[1]+.03,p[2]],u2=p=>[p[0]/4.2+.3,-p[2]/4.2];pq(bat(ch,'glint'),up(a),up(b),up(c),up(d),u2(a),u2(b),u2(c),u2(d),g(A),g(B),g(C),g(D))}}
    if(lo)pq(ch.lo,a,b,c,d,U0,U0,U0,U0,A.c,B.c,C.c,D.c,null,FLAT.water)};
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const t=TT[j][i],ch=CH2[Math.floor(j/8)*5+Math.floor(i/8)];
    if(t===T.WATER){wq(ch,i,j,1,WL,true,UB[j>>1][i>>1]<0);if(UB[j>>1][i>>1]>=0&&!(i&1)&&!(j&1))wq(ch,i,j,2,WL,false,true)}
    if(t===T.CHAN||t===T.ALC)wq(ch,i,j,1,5.28,true,true)}
  // waterfall: flat strips with his water picture sliding down them; a see-through sheet and a brighter streak layer on top
  const fallM=ps1('tex_fall',[1,1,1],64,DS,{vc:true,baked:true,alpha:.7}),fallA=ps1('tex_glint',[1,1,1],64,DS,{vc:true,baked:true,add:true});
  {const prof=[[5.28,-151],[5.0,-150.55],[3.2,-150.05],[-.6,-149.75],[-4,-149.6],[WL,-149.55]],xs=[-20.1,-18.4,-16.6,-14.9],mkG=(dz,w,cf)=>{const B={p:[],u:[],c:[],f:[],ix:[]};
     for(let r=1;r<prof.length;r++)for(let k=0;k<3;k++){const y0=prof[r-1][0],y1=prof[r][0],z0=prof[r-1][1]+dz,z1=prof[r][1]+dz,xa=lerp(-17.5,xs[k],w),xb=lerp(-17.5,xs[k+1],w),c=(y,x)=>cf(y,Math.abs(x+17.5)/2.6);
       pq(B,[xa,y1,z1],[xb,y1,z1],[xa,y0,z0],[xb,y0,z0],[xa/3,y1/7],[xb/3,y1/7],[xa/3,y0/7],[xb/3,y0/7],c(y1,xa),c(y1,xb),c(y0,xa),c(y0,xb))}return geoOf(B)};
   const m1=new THREE.Mesh(mkG(0,1,(y,e)=>{const k=y>4?1.25:y<-4.6?1.3:.92-.12*e;return[k*.95,k,k*1.04]}),fallM),m2=new THREE.Mesh(mkG(.12,.86,(y,e)=>{const k=(y>4.5||y<-5.3?.2:.75)*(1-e*.6);return[k,k,k]}),fallA);m2.renderOrder=3;G.add(m1,m2)}
  // the pictures the rest of the game needs from this build
  // is this point inside rock? (used to keep the camera out of cliffs and inside caves)
  const solidAt=(x,y,z)=>{if(x<X0||x>X0+N*cs||z>Z0||z<Z0-N*cs)return false;const L=locate(x,z),t=TT[L.j][L.i],R=ROOF[t],f=hIn(t,L);if(R)return y<f||(y>F+(t===T.ALC?2.5:4.1)&&y<hIn(R.cap,L));return t!==T.WATER&&y<f-.15};
  z2={h2,kind,sunVis,LS,L2,insAt,fallM,fallA,MAT,AT,TT,VX,VZ,hv,OR,occH,solidAt};

  /* ---- 8. plants: every tree, bush and tuft is his picture on two crossed cards, all on one texture page ---- */
  const lb=[.74,.76,.9];
  const plant=(n,x,y,z,h,{rot=rnd3()*PI,one=false,flatY=false,dim=1}={})=>{const r=AT[n],w=h*r.asp/2,ch=chunkAt(x,z),B=bat(ch,'plants'),ins=insAt(x,z),c1=mul(LS(x,y+h*.75,z,ins),[dim,dim,dim]),c0=mul(mul(LS(x,y+.25,z,ins),lb),[dim,dim,dim]);
    if(flatY){const c=Math.cos(rot)*w,s=Math.sin(rot)*w;pq(B,[x-c+s,y,z+s+c],[x+c+s,y,z-s+c],[x-c-s,y,z+s-c],[x+c-s,y,z-s-c],[r.u0,r.v0],[r.u1,r.v0],[r.u0,r.v1],[r.u1,r.v1],c1,c1,c1,c1,r.flat);return}
    for(const a of one?[rot]:[rot,rot+PI/2]){const cx=Math.cos(a)*w,cz=-Math.sin(a)*w;pq(B,[x-cx,y,z-cz],[x+cx,y,z+cz],[x-cx,y+h,z-cz],[x+cx,y+h,z+cz],[r.u0,r.v0],[r.u1,r.v0],[r.u0,r.v1],[r.u1,r.v1],c0,c0,c1,c1,r.flat)}
    return[c0,c1]};
  const shBat=ch=>ch.sh||(ch.sh={p:[],u:[],c:[],f:[],ix:[]});
  const sdx=-SUN2.x/Math.hypot(SUN2.x,SUN2.z),sdz=-SUN2.z/Math.hypot(SUN2.x,SUN2.z);
  // long evening shadow on the ground, pointing away from the sun
  const shadow=(x,y,z,w,len)=>{const B=shBat(chunkAt(x,z)),px=-sdz*w,pz=sdx*w,ax=x-sdx*w*.6,az=z-sdz*w*.6,bx=x+sdx*len,bz=z+sdz*len,W=[1,1,1];
    const yb=clamp(h2(bx,bz)+.07,y-.5,y+.5);pq(B,[ax-px,y,az-pz],[ax+px,y,az+pz],[bx-px,yb,bz-pz],[bx+px,yb,bz+pz],[0,0],[1,0],[0,1],[1,1],W,W,W,W)};
  const TREES=[];
  const tree=(n,x,z,h,{solid=true,y=null}={})=>{const t=kind(x,z);if(y===null)y=h2(x,z)-.05;if(solid)SC(x,z,.5,y+h*.8,y-1);TREES.push([x,z,h]);
    const [c0,c1]=plant(n,x,y,z,h),ch=chunkAt(x,z),fl=AT[n].flat,sv=sunVis(x,y+.3,z);
    if(sv>.35&&(t===T.FLOOR||t===T.UP||t===T.ISLE||t===T.LOOK))shadow(x,y+.07,z,h*.24,h*1.25);
    // far version: a single card instead of two crossed ones
    {const r=AT[n],w=h*r.asp/2,L=ch.lot||(ch.lot={p:[],u:[],c:[],f:[],ix:[]}),a=.5+x*.3,cx=Math.cos(a)*w,cz=-Math.sin(a)*w;
     pq(L,[x-cx,y,z-cz],[x+cx,y,z+cz],[x-cx,y+h,z-cz],[x+cx,y+h,z+cz],[r.u0,r.v0],[r.u1,r.v0],[r.u0,r.v1],[r.u1,r.v1],c0,c0,c1,c1,r.flat)}};
  // landmark trees placed by hand
  tree('tree_oak',-13,-88.5,9);tree('tree_oak',30,-108.4,6.6);tree('tree_pine',45.5,-139,7.2);tree('tree_birch',19,-86,6.4);tree('tree_birch',21.5,-90.5,5.8);tree('tree_birch',33.5,-90,6.2);
  tree('tree_oak',36,-80,7);tree('tree_pine',-27,-124,7.4);tree('tree_pine',-40,-128,8);tree('tree_pine',-38,-144,7.6);tree('tree_pine',-25,-139.5,6.6);
  tree('tree_oak',17,-134,7.4);tree('tree_birch',10,-146,6);tree('tree_pine',-40.5,-86,7.8);tree('tree_pine',-37,-79,6.8);tree('tree_oak',-30,-98,7.2);tree('tree_pine',-9,-68.5,6.4);
  tree('tree_oak',19.5,-72.5,6.2);tree('tree_birch',-17,-70,5.6);tree('tree_pine',40,-70,7);tree('tree_birch',8,-124,5.4);tree('tree_pine',31,-126,6.8);tree('tree_oak',-25,-112,6.6);
  tree('tree_pine',26,-146,7);tree('tree_birch',39,-120.5,5.8);tree('tree_oak',9,-84,6.8);tree('tree_pine',-6,-95,6.2);tree('tree_birch',-34,-118,6);tree('tree_pine',14,-102,6.4);
  // the rim: lines of trees along the cliff tops, so the valley is walled by forest, not by nothing
  for(let j=2;j<N;j++)for(let i=0;i<N;i++){const t=TT[j][i];if(t!==T.CLIFF&&t!==T.CRAG)continue;let edge=false;for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++){const s=tAt(i+a,j+b);if(s!==T.CLIFF&&s!==T.CRAG)edge=true}
    if(!edge&&rnd3()<.6)continue;if(rnd3()<.42||(i>=10&&i<=15&&j>=35)||(i>=16&&i<=23&&j>=37)||(i<=6&&j>=13&&j<=18&&rnd3()<.5))continue;
    const x=xn(i)+R3(.5,2),z=zn(j)-R3(.5,2),w=x<-20||z<-140,tk=kind(x,z);if(tk!==T.CLIFF&&tk!==T.CRAG)continue;tree(rnd3()<(w?.75:.3)?'tree_pine':rnd3()<.6?'tree_oak':'tree_birch',x,z,R3(5.6,8.4),{solid:false})}
  // small plants: only the detailed near version has them
  const clear=(x,z,r)=>pathD(x,z)>r&&!TREES.some(q=>Math.hypot(x-q[0],z-q[1])<1.2)&&!blocked(x,z,h2(x,z)+.1);
  const meadow=(x,z)=>{const t=kind(x,z);return t===T.FLOOR||t===T.UP||t===T.ISLE||t===T.LOOK||t===T.LEDGE};
  for(let k=0,n=0;n<210&&k<3000;k++){const x=R3(-46,48),z=R3(-151,-66);if(!meadow(x,z)||!clear(x,z,2.1))continue;plant(k%6===0?'flowers_yellow':k%9===0?'flowers_blue':'grass_tuft',x,h2(x,z),z,R3(.45,.8));n++}
  for(let k=0,n=0;n<46&&k<900;k++){const [px,pz]=PATH2[1+Math.floor(rnd3()*(PATH2.length-2))],x=px+R3(-5,5),z=pz+R3(-8,8);if(kind(x,z)!==T.FLOOR||!clear(x,z,1.9)||pathD(x,z)>4.5)continue;plant(n%3?'flowers_yellow':'flowers_blue',x,h2(x,z),z,R3(.5,.7));n++}
  for(let k=0,n=0;n<30&&k<2500;k++){const x=R3(-46,48),z=R3(-151,-66);if(kind(x,z)!==T.FLOOR||!clear(x,z,3.2))continue;let wall=false;for(const [a,b] of[[2,0],[-2,0],[0,2],[0,-2]]){const t=kind(x+a,z+b);if(t===T.CLIFF||t===T.CRAG)wall=true}if(!wall)continue;const h=R3(1,1.5);plant('bush',x,h2(x,z),z,h);n++}
  for(let k=0,n=0;n<52&&k<4000;k++){const x=R3(-30,46),z=R3(-151,-97);if(kind(x,z)!==T.FLOOR||pathD(x,z)<2.4)continue;let wet=false;for(const [a,b] of[[1.3,0],[-1.3,0],[0,1.3],[0,-1.3]])if(kind(x+a,z+b)===T.WATER)wet=true;if(!wet)continue;plant('reeds',x,h2(x,z)-.1,z,R3(1.3,1.9));n++}
  for(let k=0,n=0;n<18&&k<900;k++){const x=k%3?R3(19,41):R3(-12,12),z=k%3?R3(-118,-99):R3(-120,-107);if(kind(x,z)!==T.WATER||Math.abs(x)<3)continue;let ok=true;for(const [a,b] of[[1.4,0],[-1.4,0],[0,1.4],[0,-1.4]])if(kind(x+a,z+b)!==T.WATER)ok=false;if(!ok||blocked(x,z,WL))continue;plant('lilypad',x,WL+.04,z,R3(1.1,1.5),{flatY:true,rot:rnd3()*6});n++}
  plant('signpost',2.6,0,-66.6,1.8,{one:true,rot:.25});plant('signpost',44.6,1,-128.2,1.7,{one:true,rot:1.2});
  {const fw=1.25*AT.fence.asp;for(let z=-126.2;z-fw>-141;z-=fw)plant('fence',47.6,1,z-fw/2,1.25,{one:true,rot:PI/2})}
  for(const [x,y,z] of TORCH)plant('torch_post',x,y,z,2.1);
  plant('bush',22.6,F,-85.6,1.3);plant('bush',32.4,F,-80.2,1.2);plant('grass_tuft',25.5,F,-81,.6);plant('flowers_blue',-30.5,F,-130.6,.6);plant('flowers_blue',-36.5,F,-137.5,.6);

  /* ---- 9. coins, Thornbugs, the gate, the talking points ---- */
  for(let i=0;i<8;i++){const t=i/7;coin(0,F+1+Math.sin(PI*t)*1.6,-109-t*9,G)}                   // the bridge arc, as before
  coin(10,-1.7,-67.2,G);coin(13.5,-1.7,-67.2,G);                                                // ledge under the porch
  coin(27.5,F+.95,-82.8,G);coin(30.05,F+5.45,-85.1,G);                                          // hut: inside, and on the chimney
  for(const a of[.4,2.5,4.6])coin(30+Math.sin(a)*1.7,F+1.3,-108.5+Math.cos(a)*1.7,G);           // island
  coin(-41.5,F+.95,-100.8,G);coin(-44.6,F+.95,-98.4,G);coin(-44.2,F+.95,-103.2,G);              // grotto
  {const sx=-33.5,sz=-133;for(const [k,h] of[[1,1.75],[2,3.05],[3,4.35]]){const a=2.2+k*PI/3;coin(sx+Math.sin(a)*3.05,F+.45+h+.95,sz+Math.cos(a)*3.05,G)}}   // shrine columns
  coin(-17.5,F+1.4,-131.05,G);                                                                  // on the log
  coin(-16.3,F+.5,-153,G);coin(-18.6,F+.5,-153,G);                                              // behind the waterfall
  coin(36,F+3.65,-131.9,G);coin(42,1.95,-133,G);coin(45,1.95,-130,G);                           // overlook steps and top
  coin(5.2,F+.75,-110.6,G);                                                                     // river rock
  enemy(-6,-128,6,-128,G);enemy(3,-136,10,-136,G);enemy(17,-76,17,-87,G);enemy(-37,-125.5,-28,-125.5,G);enemy(20.5,-130,30,-134.5,G);
  gate(GATES[1],0,'CEL-SHADED · 2002',G);
  callout(0,-74,12.9,'No fog wall here. Look far off: the distant ground and cliffs have no pictures on them, just flat painted colours and fewer triangles. That is how the PS1 could afford to show the whole valley. Spyro did exactly this.');
  callout(0,-108,3,'Look at the planks and ground as you move. They bend and swim. The PS1 couldn\'t correct textures for perspective.');
  callout(0,-127,4,'Turn the camera and watch the corners jitter. The PS1 snapped every corner to whole pixels.');
  callout(0,-150,4.5,'This misty pass does it the cheap way. The fog isn\'t weather: it hides how close the PS1 stopped drawing.');
  callout(-39.5,-101,3.6,'Nothing in this cave is really lit. The orange torch glow and blue crystal glow are colours painted onto the corners of each triangle. The warm sun and cool shade outside are painted the same way.');
  callout(42.5,-133,5.5,'The view east isn\'t 3D. It\'s one flat painting, made from the sky, mountain, hill and tree pictures, standing behind the 3D like a stage backdrop. Final Fantasy IX built whole towns this way.');
  callout(-9.5,-141,5,'The waterfall is a few flat strips with a water picture sliding down them, plus little spray pictures popping at the bottom.');

  /* ---- 10. run the stored drawing jobs and turn every batch into meshes ---- */
  for(const f of LATER)f();
  for(const ch of CH2){ch.H=new THREE.Group();ch.L=new THREE.Group();
    for(const k in ch.hi){const B=ch.hi[k];if(!B.ix.length)continue;const m=new THREE.Mesh(geoOf(B,k==='plants'),MAT[k]);if(k==='glint')m.renderOrder=2;ch.H.add(m)}
    if(ch.sh){const m=new THREE.Mesh(geoOf(ch.sh),SHM);m.renderOrder=1;ch.H.add(m)}
    if(ch.lo.ix.length){const m=new THREE.Mesh(geoOf(ch.lo),LOM2);m.userData.lod=true;ch.L.add(m)}
    if(ch.lop){const m=new THREE.Mesh(geoOf(ch.lop),LOMP);m.userData.lod=true;ch.L.add(m)}
    if(ch.lot){const m=new THREE.Mesh(geoOf(ch.lot,true),MAT.plants);m.userData.lod=true;ch.L.add(m)}
    ch.L.visible=false;G.add(ch.H,ch.L)}
  {const B={p:[],u:[],c:[],f:[],ix:[]},c=[.13,.11,.17],y=F-2.45;pq(B,[X0,y,Z0],[X0+N*cs,y,Z0],[X0,y,Z0-N*cs],[X0+N*cs,y,Z0-N*cs],U0,U0,U0,U0,c,c,c,c);const m=new THREE.Mesh(geoOf(B),LOMP);m.userData.lod=true;G.add(m);
   const B2={p:[],u:[],c:[],f:[],ix:[]};for(const [x0,x1,z0,z1] of[[X0-16,X0,Z0,Z0-N*cs],[X0+N*cs,X0+N*cs+16,Z0,Z0-N*cs],[-26,-9,Z0-N*cs,Z0-N*cs-12]])pq(B2,[x0,y,z0],[x1,y,z0],[x0,y,z1],[x1,y,z1],U0,U0,U0,U0,c,c,c,c);const m2=new THREE.Mesh(geoOf(B2),LOMP);m2.userData.lod=true;far.add(m2)}
  // torch flames (3-picture flipbook), crystals
  for(const [x,y,z] of TORCH){FLIPS.push({o:bb('flame_1',x,y+1.92,z,.95,{soft:true,G}),frames:['flame_1','flame_2','flame_3'],fps:9})}
  {const B={p:[],u:[],c:[],f:[],ix:[]};
   for(const [x,y,z,s,c] of CRYS){const base=y<F+1?0:1;for(let k=0;k<(base?1:3);k++){const a=k*2.1+x,ox=base?0:Math.sin(a)*.45*s,oz=base?0:Math.cos(a)*.45*s,h=s*(base?1.5:[1.7,1.1,.8][k]),r=s*(base?.42:[.36,.28,.22][k]),tx=ox*.5,tz=oz*.5,cy=y+(base?0:h*.38);
       const top=[x+ox+tx,cy+h*(base?.5:.62),z+oz+tz],bot=[x+ox,cy-h*(base?.5:.38),z+oz],q=[0,1,2,3].map(n=>[x+ox+Math.cos(n*PI/2+k)*r,cy,z+oz+Math.sin(n*PI/2+k)*r]);
       const hi=[c[0]*.9+.75,c[1]*.9+.75,c[2]*.9+.75],mid=[c[0]*.85+.2,c[1]*.85+.2,c[2]*.85+.2],lo=[c[0]*.4,c[1]*.4,c[2]*.45];
       for(let n=0;n<4;n++){pt(B,q[(n+1)%4],q[n],top,n%2?mid:lo,mid,hi);pt(B,q[n],q[(n+1)%4],bot,mid,n%2?mid:lo,lo)}}}
   const m=new THREE.Mesh(geoOf(B),CRM);G.add(m);z2.crys=m}
  z2.shrineCrystal=CRYS[2];
  buildFar2(far);buildSky2();buildFx2(G);
}

/* Beyond the valley (only drawn while you are in zone 2):
   - low hills ringing the cliffs, a handful of flat-coloured triangles each: Spyro-style stand-ins for a world that is not really there
   - a stand-in for zones 3 and 4, so the hilltop windmill shows on the skyline in PS1 style
   - to the east, one big flat painting put together from his pictures */
function buildFar2(far){
  const F=V2.F,B={p:[],u:[],c:[],f:[],ix:[]},hz=HAZE2.map(v=>v/255);
  const tri=(a,b,c,ca,cb,cc)=>{const k=B.p.length/3;B.p.push(...a,...b,...c);B.u.push(0,0,0,0,0,0);B.c.push(...ca,...cb,...cc);B.ix.push(k,k+1,k+2)};
  const quad=(a,b,c,d,ca,cb,cc,cd)=>{tri(a,b,c,ca,cb,cc);tri(b,d,c,cb,cd,cc)};
  const hazeMix=(c,k)=>c.map((v,i)=>lerp(v,hz[i],k));
  // hills: rows marching outward from the rim, climbing as they go
  const per=[];for(let x=-50;x<50;x+=10)per.push([x,-161,0,-1]);for(let z=-161;z<-61;z+=10)per.push([50,z,1,0]);for(let x=50;x>-50;x-=10)per.push([x,-61,0,1]);for(let z=-61;z>-161;z-=10)per.push([-50,z,-1,0]);
  const D=[-2,12,34,70,125],cx=0,cz=-111,ring=per.map(([x,z,nx,nz],k)=>{const ox=x-cx,oz=z-cz,l=Math.hypot(ox,oz),dx=lerp(nx,ox/l,.7),dz=lerp(nz,oz/l,.7),dl=Math.hypot(dx,dz);
    return D.map((d,r)=>{const px=x+dx/dl*d,pz=z+dz/dl*d,n=vnoise(px*.045+3,pz*.045+8),y=r===0?4:[0,10.5,13,19,27][r]+n*[0,4,8,12,16][r]+(px<-50?2.5:0);return[px,y,pz]})});
  const hcol=(p,r,side)=>{const n=vnoise(p[0]*.08,p[2]*.08+4),g=[.2+.1*n,.42+.12*n,.2+.04*n],lit=side===3?[.52,.6,.9]:side===0?[1.0,.92,.74]:[1.12,.98,.7];return hazeMix(mul3(g,lit),[0,.08,.3,.55,.78][r])};
  const mul3=(a,b)=>[a[0]*b[0],a[1]*b[1],a[2]*b[2]];
  for(let k=0;k<per.length;k++){const a=ring[k],b=ring[(k+1)%per.length],[x,z]=per[k],[x2,z2]=per[(k+1)%per.length],side=Math.floor(k/10),mx=(x+x2)/2,mz=(z+z2)/2;
    if((side===0||side===2)&&Math.abs(mx)<22)continue;                 // zones 1 and 3 sit in these gaps
    if(side===1||((side===0||side===2)&&mx>36))continue;                // the painting covers the east
    for(let r=1;r<D.length;r++)quad(a[r-1],b[r-1],a[r],b[r],hcol(a[r-1],r-1,side),hcol(b[r-1],r-1,side),hcol(a[r],r,side),hcol(b[r],r,side));
    // a few flat-coloured pines on the first two rows
    if(side!==1)for(let q=0;q<3;q++){const r=2+(q%2),t=hash2(k,q),s=hash2(q,k+5),p=[lerp(a[r][0],b[r][0],t)+(s-.5)*6,0,lerp(a[r][2],b[r][2],t)+(s-.5)*6];p[1]=lerp(a[r][1],b[r][1],t)-.5;const h=6+s*4,w=h*.3,c0=hazeMix(mul3([.1,.3,.16],side===3?[.6,.7,1]:[1.1,1,.8]),r*.12),c1=hazeMix(mul3([.18,.46,.2],side===3?[.6,.7,1]:[1.2,1.05,.75]),r*.12);
      const tp=[p[0],p[1]+h,p[2]],qq=[0,1,2].map(n=>[p[0]+Math.cos(n*2.1+k)*w,p[1],p[2]+Math.sin(n*2.1+k)*w]);for(let n=0;n<3;n++)tri(qq[(n+1)%3],qq[n],tp,c0,c0,c1)}}
  {const wl=V2.WL,rk=[.58,.43,.31],gr=[.32,.6,.22],w0=mul3([.17,.67,.66],[1.02,1.02,.98]),w1=hazeMix(w0,.25);quad([50,wl,-106],[84,wl,-104.6],[50,wl,-111],[84,wl,-112.4],w0,w1,w0,w1);
   for(const sg of[-1,1]){const z0=-108.5+sg*2.5,z1=-108.5+sg*3.9,zo=-108.5+sg*20,lit=sg>0?[.62,.66,.98]:[1.1,.98,.74],c0=mul3(rk,mul3(lit,[.8,.8,.88])),c1=mul3(rk,lit),t0=mul3(gr,[1.05,.98,.8]),t1=hazeMix(t0,.3),A=[50,wl-.4,z0],B2=[84,wl-.4,z1],C=[50,6.5,z0],Dd=[84,8,z1];
     if(sg>0)quad(B2,A,Dd,C,hazeMix(c0,.2),c0,hazeMix(c1,.2),c1);else quad(A,B2,C,Dd,c0,hazeMix(c0,.2),c1,hazeMix(c1,.2));
     if(sg>0)quad(C,Dd,[50,7.5,zo],[84,9,zo],t0,t1,t0,t1);else quad(Dd,C,[84,9,zo],[50,7.5,zo],t1,t0,t1,t0)}}
  // stand-in for zones 3 and 4: grass shelf, pillars, the terrace with its ring of pines, the hill and the windmill
  {const lit=[1.05,.98,.8],sh=[.56,.62,.9],gr=[.3,.56,.2],rk=[.5,.42,.36],st=[.72,.71,.7];
   const bx=(x0,x1,z0,z1,top,bot,ct,cs)=>{quad([x0,top,z0],[x1,top,z0],[x0,top,z1],[x1,top,z1],ct,ct,ct,ct);quad([x0,bot,z0],[x1,bot,z0],[x0,top,z0],[x1,top,z0],cs,cs,mul3(cs,[1.15,1.15,1.1]),mul3(cs,[1.15,1.15,1.1]));
     quad([x1,bot,z0],[x1,bot,z1],[x1,top,z0],[x1,top,z1],mul3(cs,[.7,.74,.95]),mul3(cs,[.7,.74,.95]),mul3(cs,[.8,.84,1]),mul3(cs,[.8,.84,1]));quad([x0,bot,z1],[x0,bot,z0],[x0,top,z1],[x0,top,z0],mul3(cs,[1.2,1.1,.9]),mul3(cs,[1.2,1.1,.9]),mul3(cs,[1.3,1.2,.95]),mul3(cs,[1.3,1.2,.95]))};
   const g1=mul3(gr,lit),r1=mul3(rk,[.9,.9,.95]);
   bx(-22,22,ZO-111,ZO-141.5,0,-2,g1,r1);bx(-22,22,ZO-141.5,ZO-174.5,7.2,0,hazeMix(g1,.1),hazeMix(r1,.1));
   for(const [x,z,h] of[[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]])bx(x-1.3,x+1.3,ZO+z+1.3,ZO+z-1.3,h,0,mul3(st,lit),mul3(st,[.8,.8,.9]));
   for(let k=0;k<22;k++){const a=k/22*PI*2+.14;if(Math.abs(Math.sin(a))<.3)continue;const x=Math.sin(a)*11.2,z=ZO-158+Math.cos(a)*11.2,h=5.4+hash2(k,2)*1.6,w=1.5,c0=hazeMix(mul3([.12,.34,.2],Math.sin(a)<0?lit:sh),.12),c1=hazeMix(mul3([.2,.5,.26],lit),.12),tp=[x,7.2+h,z],qq=[0,1,2,3].map(n=>[x+Math.cos(n*PI/2)*w,8,z+Math.sin(n*PI/2)*w]);for(let n=0;n<4;n++)tri(qq[(n+1)%4],qq[n],tp,c0,c0,c1)}
   // the hill, from the same height formula zone 4 really uses
   const nx=10,nz=9,X=i=>-40+i*8,Zz=j=>ZO-174.5-j*8.4,hc=(x,z)=>{const n=vnoise(x/9+2,(z-ZO)/9),e=hf(x+2,z)-hf(x-2,z);return hazeMix(mul3([.26+.1*n,.52+.08*n,.2],e>0?[1.15,1.02,.78]:[.7,.76,.98]),.22)};
   for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const P=(a,b)=>[X(a),hf(X(a),Zz(b)),Zz(b)];quad(P(i,j),P(i+1,j),P(i,j+1),P(i+1,j+1),hc(X(i),Zz(j)),hc(X(i+1),Zz(j)),hc(X(i),Zz(j+1)),hc(X(i+1),Zz(j+1)))}
   quad([-40,0,ZO-174.5],[40,0,ZO-174.5],[-40,7.2,ZO-174.5],[40,7.2,ZO-174.5],hazeMix(r1,.2),hazeMix(r1,.2),hazeMix(r1,.2),hazeMix(r1,.2));
   const wy=hf(0,ZO-218),wc=hazeMix([.92,.86,.74],.2),ws=hazeMix([.6,.6,.78],.2),rc=hazeMix([.78,.3,.2],.2);
   for(let k=0;k<6;k++){const a=k/6*PI*2,b=(k+1)/6*PI*2,c=Math.sin(a+.5)<0?wc:ws;quad([Math.sin(a)*2.7,wy,ZO-218+Math.cos(a)*2.7],[Math.sin(b)*2.7,wy,ZO-218+Math.cos(b)*2.7],[Math.sin(a)*2,wy+8,ZO-218+Math.cos(a)*2],[Math.sin(b)*2,wy+8,ZO-218+Math.cos(b)*2],c,c,c,c);
     tri([Math.sin(a)*3,wy+7.8,ZO-218+Math.cos(a)*3],[Math.sin(b)*3,wy+7.8,ZO-218+Math.cos(b)*3],[0,wy+11.6,ZO-218],rc,rc,mul3(rc,[1.2,1.1,1]))}
   z2.millY=wy+6.7}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(B.p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(B.u,2));g.setAttribute('color',new THREE.Float32BufferAttribute(B.c,3));g.setIndex(B.ix);
  const lom=ps1('__white',[1,1,1],2,THREE.DoubleSide,{vc:true,baked:true});far.add(new THREE.Mesh(g,lom));
  // windmill sails on the stand-in, turning like the real ones
  {const b={p:[],u:[],c:[],f:[],ix:[]},c=hazeMix([.9,.84,.7],.2);for(let k=0;k<4;k++){const a=PI/4+k*PI/2,ca=Math.cos(a),sa=Math.sin(a),q=(x,y)=>[x*ca-y*sa,x*sa+y*ca,0],i0=b.p.length/3;b.p.push(...q(.1,.4),...q(1.4,.4),...q(.1,4.4),...q(1.4,4.4));b.u.push(0,0,0,0,0,0,0,0);for(let n=0;n<4;n++)b.c.push(...c);b.ix.push(i0,i0+1,i0+2,i0+1,i0+3,i0+2)}
   const gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.Float32BufferAttribute(b.p,3));gg.setAttribute('uv',new THREE.Float32BufferAttribute(b.u,2));gg.setAttribute('color',new THREE.Float32BufferAttribute(b.c,3));gg.setIndex(b.ix);
   const m=new THREE.Mesh(gg,lom);m.position.set(0,z2.millY,ZO-218+2.9);far.add(m);z2.sails=m}
  /* the painted backdrop (Final Fantasy IX's trick): layers of his hills, mountains, trees, windmill and clouds, arranged by hand into one picture */
  const W=1024,H=384,c=mk(W,H),g2=c.getContext('2d'),tint=(src,fn)=>{const o=mk(src.width,src.height),q=o.getContext('2d');q.drawImage(src,0,0);const d=q.getImageData(0,0,o.width,o.height),p=d.data;for(let i=0;i<p.length;i+=4){const v=fn(p[i],p[i+1],p[i+2]);p[i]=v[0];p[i+1]=v[1];p[i+2]=v[2]}q.putImageData(d,0,0);return o};
  const hzf=k=>(r,g,b)=>[lerp(r,156,k),lerp(g,172,k),lerp(b,208,k)];
  const dr=mkRng(4711),sprite=(n,x,y,h,k=0,flip=false)=>{const s=k?tint(IMG[n],hzf(k)):IMG[n],w=h*s.width/s.height;g2.save();g2.translate(x,y);if(flip)g2.scale(-1,1);g2.drawImage(s,-w/2,-h,w,h);g2.restore()};
  const mt=tint(IMG.far_mountains,hzf(.16)),mh=IMG.far_mountains.height,mw=IMG.far_mountains.width;
  g2.drawImage(mt,0,mh*.52,mw,mh*.48,-30,92,620,112);g2.save();g2.translate(W+40,0);g2.scale(-1,1);g2.drawImage(mt,0,mh*.52,mw,mh*.48,0,100,560,104);g2.restore();
  sprite('cloud_2',300,108,30,.25);sprite('cloud_1',735,100,38,.2);sprite('cloud_2',900,126,24,.3,true);
  // one band of his rolling hills; returns the height of its skyline at every column, so trees can stand on it
  const nh=IMG.near_hills,hh=nh.height,hw=nh.width,layer=(x,y,w,h,flip,fn)=>{const s=tint(nh,fn),L=mk(W,H),q=L.getContext('2d');q.save();if(flip){q.translate(W,0);q.scale(-1,1)}q.drawImage(s,0,hh*.46,hw,hh*.54,x,y,w,h);q.restore();
    const d=q.getImageData(0,0,W,H).data,r=new Int16Array(W);for(let c=0;c<W;c++){let yy=y;while(yy<H&&d[(yy*W+c)*4+3]<128)yy++;r[c]=yy}g2.drawImage(L,0,0);return r};
  const stand=(rg,n,sz,dep,k,types,skip)=>{const T=[];for(let i=0;i<n;i++){const x=12+dr()*1000;if(skip&&skip(x))continue;T.push([x,rg[x|0]+2+dr()*dr()*dep,sz[0]+dr()*(sz[1]-sz[0]),types[Math.floor(dr()*types.length)]])}
    T.sort((p,q)=>p[1]-q[1]).forEach(([x,y,h,t])=>{g2.fillStyle='rgba(30,50,40,.28)';g2.beginPath();g2.ellipse(x+h*.18,y-1,h*.42,h*.1,0,0,7);g2.fill();sprite(t,x,y,h,k,dr()<.5)})};
  const PO=['tree_pine','tree_oak'],ALLT=['tree_pine','tree_oak','tree_oak','tree_birch'];
  let rg=layer(-240,166,1500,74,false,(r,g,b)=>hzf(.5)(r*.9,g,b));stand(rg,64,[6,10],22,.46,PO);
  rg=layer(-150,186,1300,104,true,(r,g,b)=>hzf(.3)(r*.88,g,b*.9));stand(rg,44,[11,16],34,.28,ALLT);
  rg=layer(-320,218,1500,140,false,(r,g,b)=>hzf(.13)(r*.86,g*.99,b*.84));
  sprite('windmill_45',650,rg[650]+7,48,.12);{const bl=tint(IMG.windmill_blades,hzf(.12));g2.drawImage(bl,650-19,rg[650]+7-48*.72-17,36,36)}
  stand(rg,26,[19,27],52,.12,ALLT,x=>Math.abs(x-650)<34);
  rg=layer(-60,270,1150,150,true,(r,g,b)=>[r*.8,g*.96,b*.74]);
  // the creek carries on into the painting as a winding ribbon that thins toward the horizon
  {const P=[[500,384,58],[560,338,38],[470,300,25],[548,268,16],[486,244,10],[532,224,6],[505,208,3.5],[522,196,2]],side=sg=>{const o=[];for(let i=0;i<P.length;i++)o.push([P[i][0]+sg*P[i][2],P[i][1]]);return o},Lf=side(-1),Rt=side(1).reverse();
   g2.beginPath();g2.moveTo(Lf[0][0],Lf[0][1]);for(let i=1;i<Lf.length;i++){const m=[(Lf[i-1][0]+Lf[i][0])/2,(Lf[i-1][1]+Lf[i][1])/2];g2.quadraticCurveTo(Lf[i-1][0],Lf[i-1][1],m[0],m[1])}g2.lineTo(Rt[0][0],Rt[0][1]);
   for(let i=1;i<Rt.length;i++){const m=[(Rt[i-1][0]+Rt[i][0])/2,(Rt[i-1][1]+Rt[i][1])/2];g2.quadraticCurveTo(Rt[i-1][0],Rt[i-1][1],m[0],m[1])}g2.lineTo(Rt[Rt.length-1][0],Rt[Rt.length-1][1]);g2.closePath();
   const gr=g2.createLinearGradient(0,196,0,384);gr.addColorStop(0,'#c9e6ee');gr.addColorStop(.35,'#7fd0d8');gr.addColorStop(1,'#27a9b6');g2.fillStyle=gr;g2.fill();g2.strokeStyle='rgba(255,255,255,.6)';g2.lineWidth=1.5;g2.stroke();
   g2.strokeStyle='rgba(60,110,70,.45)';g2.lineWidth=1;g2.stroke()}
  stand(rg,13,[34,50],60,0,ALLT,x=>Math.abs(x-512)<110);
  for(let i=0;i<12;i++){const x=40+dr()*940;if(Math.abs(x-512)<100)continue;sprite('bush',x,rg[x|0]+24+dr()*56,13+dr()*9)}
  // warm evening grade, a little mist rising at the very bottom, ragged ends
  {const d=g2.getImageData(0,0,W,H),p=d.data;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(p[i+3]<128){p[i+3]=0;continue}const m=sm2((y-352)/32)*.85,e=Math.min(1,x/50,(W-1-x)/50);
      p[i]=lerp(Math.min(255,p[i]*1.07+4),HAZE2[0],m);p[i+1]=lerp(Math.min(255,p[i+1]*1.02),HAZE2[1],m);p[i+2]=lerp(p[i+2]*.93,HAZE2[2],m);p[i+3]=e<.5&&hash2(x,y)>e*2?0:255}g2.putImageData(d,0,0)}
  IMG.ps_backdrop=c;
  const bt=new THREE.CanvasTexture(c);bt.encoding=THREE.sRGBEncoding;bt.magFilter=bt.minFilter=THREE.NearestFilter;bt.generateMipmaps=false;
  const pg=new THREE.CylinderGeometry(155,155,100,24,1,true,PI/2-.92,1.84);const pm=new THREE.Mesh(pg,skyMat(bt,{side:THREE.BackSide}));pm.position.set(0,-1,-111);far.add(pm);z2.backdrop=pm;
}
const mkRng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// sky pieces share one tiny material: a picture times corner colours, able to drown in mist
const SKYU={mist:{value:0},mistC:{value:new THREE.Vector3(MIST2[0]/255,MIST2[1]/255,MIST2[2]/255)}};
function skyMat(map,{side=THREE.BackSide,add=false,vc=false,rep=[1,1]}={}){
  const m=new THREE.ShaderMaterial({side,depthWrite:false,defines:Object.assign({},add?{ADD:1}:{},vc?{VC:1}:{}),uniforms:{map:{value:map},uMist:SKYU.mist,uMistC:SKYU.mistC,uRep:{value:new THREE.Vector2(rep[0],rep[1])},uOff:{value:new THREE.Vector2()}},
    vertexShader:`varying vec2 vU;varying vec3 vC;uniform vec2 uRep;uniform vec2 uOff;
#ifdef VC
attribute vec3 color;
#endif
void main(){vU=uv*uRep+uOff;vC=vec3(1.);
#ifdef VC
vC=color;
#endif
gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform sampler2D map;uniform float uMist;uniform vec3 uMistC;varying vec2 vU;varying vec3 vC;void main(){vec4 t=texture2D(map,vU);
#ifdef ADD
gl_FragColor=vec4(t.rgb*vC*(1.-uMist),1.);
#else
if(t.a<.5)discard;gl_FragColor=vec4(mix(t.rgb*vC,uMistC,uMist),1.);
#endif
}`});
  if(add){m.transparent=true;m.blending=THREE.AdditiveBlending}return m}
/* PS1 sky (Spyro's kind): no picture at all on the dome, just colours painted on its corners: deep blue overhead,
   peach at the horizon, a glow round the sun. His clouds and mountains ride on it, shrunk small and unsmoothed. */
function buildSky2(){
  psSky=new THREE.Group();psSky.visible=false;scene.add(psSky);
  const Rr=380,white=tex('__white'),sd=SUN2,C=(a)=>a.map(v=>v/255);
  // colour stops by height above the horizon (degrees): [sun side, far side]
  const STOPS=[[-9,HAZE2,HAZE2],[0,[255,212,160],[226,204,222]],[4.5,[252,228,198],[214,212,236]],[11,[178,212,236],[150,196,238]],[24,[92,170,238],[84,164,236]],[52,[40,124,222],[36,118,218]],[90,[22,96,200],[22,96,200]]];
  const skyCol=(deg,warm)=>{let k=0;while(k<STOPS.length-2&&deg>STOPS[k+1][0])k++;const a=STOPS[k],b=STOPS[k+1],t=clamp((deg-a[0])/(b[0]-a[0]),0,1);return[0,1,2].map(q=>lerp(lerp(a[2][q],a[1][q],warm),lerp(b[2][q],b[1][q],warm),t)/255)};
  const EL=[-9,-3,0,3,7,12,19,30,50,90],SEG=20,dp=[],col=[],dix=[],GLO=[1,.82,.5];
  EL.forEach((deg,r)=>{const e=deg*PI/180;for(let k=0;k<=SEG;k++){const az=k/SEG*PI*2,x=Math.sin(az)*Math.cos(e),y=Math.sin(e),z=Math.cos(az)*Math.cos(e),hl=Math.hypot(sd.x,sd.z),ca=(Math.sin(az)*sd.x+Math.cos(az)*sd.z)/hl,warm=sm2((ca+.3)/1.3),dot=clamp(x*sd.x+y*sd.y+z*sd.z,0,1);
      let c=skyCol(deg,warm);const gl=Math.pow(dot,5)*.9;c=c.map((v,q)=>1-(1-v)*(1-GLO[q]*gl));dp.push(x*Rr,y*Rr,z*Rr);col.push(...c);
      if(r&&k<SEG){const i0=(r-1)*(SEG+1)+k,i1=r*(SEG+1)+k;dix.push(i0,i0+1,i1,i0+1,i1+1,i1)}}});
  const dg=new THREE.BufferGeometry();dg.setAttribute('position',new THREE.Float32BufferAttribute(dp,3));dg.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(dp.length/3*2),2));dg.setIndex(dix);
  dg.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
  const dome=new THREE.Mesh(dg,skyMat(white,{vc:true,side:THREE.DoubleSide}));dome.renderOrder=-9;psSky.add(dome);
  // the sun: a bright disc and a wide soft glow, both just triangles with corner colours
  {const p=[],c=[],ix=[],u=[],up=new THREE.Vector3(0,1,0),ctr=sd.clone().multiplyScalar(Rr*.97),ax=new THREE.Vector3().crossVectors(up,sd).normalize(),ay=new THREE.Vector3().crossVectors(sd,ax).normalize();
   const ringAt=(r,cc)=>{const k0=p.length/3;for(let k=0;k<14;k++){const a=k/14*PI*2,v=ctr.clone().addScaledVector(ax,Math.cos(a)*r).addScaledVector(ay,Math.sin(a)*r);p.push(v.x,v.y,v.z);c.push(...cc);u.push(0,0)}return k0};
   p.push(ctr.x,ctr.y,ctr.z);c.push(1,.98,.86);u.push(0,0);const r1=ringAt(15,[1,.95,.72]),r2=ringAt(34,[.5,.36,.16]),r3=ringAt(95,[0,0,0]);
   for(let k=0;k<14;k++){const n=(k+1)%14;ix.push(0,r1+k,r1+n,r1+k,r2+k,r1+n,r1+n,r2+k,r2+n,r2+k,r3+k,r2+n,r2+n,r3+k,r3+n)}
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);
   const m=new THREE.Mesh(g,skyMat(white,{vc:true,add:true,side:THREE.DoubleSide}));m.renderOrder=-8;psSky.add(m)}
  // cloud bands: long thin slivers low in the sky, lit peach on the sun side and lilac away from it; plus his cloud pictures
  {const p=[],c=[],u=[],ix=[],dr=mkRng(99),at=(az,el,r)=>[Math.sin(az)*Math.cos(el)*r,Math.sin(el)*r,Math.cos(az)*Math.cos(el)*r],sunAz=Math.atan2(sd.x,sd.z);
   for(let b=0;b<26;b++){const az=dr()*PI*2,el=.06+dr()*.22,len=.16+dr()*.3,th=.01+dr()*.014,w=sm2((Math.cos(az-sunAz)+.5)/1.5),top=[lerp(.93,1,w),lerp(.88,.9,w),lerp(.98,.78,w)],bot=[lerp(.72,1,w),lerp(.7,.7,w),lerp(.9,.56,w)],k0=p.length/3,rr=Rr*.955;
     const P=[at(az-len/2,el,rr),at(az-len*.2,el-th,rr),at(az+len*.25,el-th*.8,rr),at(az+len/2,el,rr),at(az+len*.2,el+th,rr),at(az-len*.25,el+th*.7,rr)];P.forEach((q,n)=>{p.push(...q);u.push(0,0);c.push(...(n===1||n===2?bot:top))});ix.push(k0,k0+1,k0+5,k0+1,k0+4,k0+5,k0+1,k0+2,k0+4,k0+2,k0+3,k0+4)}
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);
   const m=new THREE.Mesh(g,skyMat(white,{vc:true,side:THREE.DoubleSide}));m.renderOrder=-7;psSky.add(m);z2.bands=m;
   const A=z2.AT,p2=[],c2=[],u2=[],i2=[];
   for(let b=0;b<9;b++){const n=b%2?'cloud_1':'cloud_2',r=A[n],az=b/9*PI*2+dr()*.5,el=.14+dr()*.26,hw=.09+dr()*.07,hh=hw/r.asp*.9,w=sm2((Math.cos(az-sunAz)+.5)/1.5),cc=[lerp(.9,1.06,w),lerp(.88,.95,w),lerp(1,.84,w)],k0=p2.length/3,rr=Rr*.94;
     [[az-hw,el-hh,r.u0,r.v0],[az+hw,el-hh,r.u1,r.v0],[az-hw,el+hh,r.u0,r.v1],[az+hw,el+hh,r.u1,r.v1]].forEach(([a,e,uu,vv])=>{p2.push(...at(a,e,rr));u2.push(uu,vv);c2.push(...cc)});i2.push(k0,k0+1,k0+2,k0+1,k0+3,k0+2)}
   const g3=new THREE.BufferGeometry();g3.setAttribute('position',new THREE.Float32BufferAttribute(p2,3));g3.setAttribute('color',new THREE.Float32BufferAttribute(c2,3));g3.setAttribute('uv',new THREE.Float32BufferAttribute(u2,2));g3.setIndex(i2);
   const m3=new THREE.Mesh(g3,skyMat(tex('ps_atlas',{nearest:true}),{vc:true,side:THREE.DoubleSide}));m3.renderOrder=-6;psSky.add(m3);z2.clouds=m3}
  // his mountains, 256 pixels wide, hazed toward the horizon colour; left out to the east, where the painting has its own
  const mc=mk(256,128),mg=mc.getContext('2d');mg.drawImage(IMG.far_mountains,0,0,256,128);
  {const d=mg.getImageData(0,0,256,128),q=d.data;for(let i=0;i<q.length;i+=4){const y=(i/4/256|0)/127,k=clamp(.3+(y-.6)*2.2,.3,1);q[i+3]=q[i+3]>120?255:0;q[i]=lerp(q[i],HAZE2[0],k);q[i+1]=lerp(q[i+1],HAZE2[1],k);q[i+2]=lerp(q[i+2],HAZE2[2]+8,k)}mg.putImageData(d,0,0)}
  const mtx=new THREE.CanvasTexture(mc);mtx.encoding=THREE.sRGBEncoding;mtx.magFilter=mtx.minFilter=THREE.NearestFilter;mtx.generateMipmaps=false;mtx.wrapS=THREE.MirroredRepeatWrapping;
  const ring=new THREE.Mesh(new THREE.CylinderGeometry(Rr*.93,Rr*.93,154,28,1,true,PI/2+.95,PI*2-1.9),skyMat(mtx,{rep:[4,1]}));ring.position.y=65;ring.renderOrder=-5;psSky.add(ring);
}
/* Sprite effects, PS1 style: every firefly, falling leaf, splash and sparkle is a tiny picture on two triangles.
   All of them live in two meshes that are refilled every frame. */
const FX2={add:null,cut:null,parts:[],t:0};
function buildFx2(G){
  const A=mk(128,64),g=A.getContext('2d'),cell=(k)=>[(k%4)*32,Math.floor(k/4)*32];
  {const [x,y]=cell(0),gr=g.createRadialGradient(x+16,y+16,1,x+16,y+16,15);gr.addColorStop(0,'#fff');gr.addColorStop(.3,'#fff3a0');gr.addColorStop(1,'#000');g.fillStyle='#000';g.fillRect(x,y,32,32);g.fillStyle=gr;g.fillRect(x,y,32,32)}
  // leaves cut out of his oak-leaf picture
  for(const k of[1,2]){const [x,y]=cell(k);g.save();g.beginPath();g.translate(x+16,y+16);g.rotate(k*.9);g.moveTo(-12,0);g.quadraticCurveTo(0,-9-k,13,0);g.quadraticCurveTo(0,7+k,-12,0);g.clip();g.drawImage(IMG.sw_leaves_oak,k*40,k*30,64,64,-16,-16,32,32);if(k===2){g.globalCompositeOperation='source-atop';g.fillStyle='rgba(255,170,40,.55)';g.fillRect(-16,-16,32,32)}g.restore()}
  [['splash_1',3],['splash_2',4],['poof_1',5],['sparkle_1',6],['sparkle_2',7]].forEach(([n,k])=>{const [x,y]=cell(k),c=IMG[n],s=Math.min(30/c.width,30/c.height);g.drawImage(c,x+16-c.width*s/2,y+16-c.height*s/2,c.width*s,c.height*s)});
  {const d=g.getImageData(0,0,128,64),p=d.data;for(let i=0;i<p.length;i+=4){const k=(((i/4)%128)>>5)+((i/4/128)>>5)*4;if(k===0||k>=6){const a=p[i+3]/255;p[i]*=a;p[i+1]*=a;p[i+2]*=a;p[i+3]=255}else p[i+3]=p[i+3]>100?255:0}g.putImageData(d,0,0)}
  IMG.ps_fx=A;
  const mkB=(n,mat)=>{const g=new THREE.BufferGeometry(),ix=[];g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*12),3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(n*8),2));g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(n*12),3));
    for(let k=0;k<n;k++)ix.push(k*4,k*4+1,k*4+2,k*4+1,k*4+3,k*4+2);g.setIndex(ix);const m=new THREE.Mesh(g,mat);m.frustumCulled=false;m.renderOrder=4;m.visible=false;G.add(m);return{m,g,n,k:0}};
  FX2.add=mkB(96,ps1('ps_fx',[1,1,1],0,THREE.DoubleSide,{vc:true,baked:true,add:true}));FX2.cut=mkB(64,ps1('ps_fx',[1,1,1],0,THREE.DoubleSide,{vc:true,baked:true}));
  const P=FX2.parts;
  // fireflies drift where the valley is in shade
  for(const [x,z,r,n] of[[-33.5,-133,6,6],[-41,-100,5,5],[-38,-88,5,3],[-36,-116,6,3],[-17.5,-154,2,2],[-40,-146,5,3]])for(let k=0;k<n;k++)P.push({k:'fly',hx:x+R3(-r,r),hz:z+R3(-r,r),hy:R3(.5,2.4),p:R3(0,6),s:R3(.5,1)});
  for(let k=0;k<14;k++)P.push({k:'leaf',x:0,y:-99,z:0,g:0,l:[1,1,1],p:R3(0,6),s:R3(.8,1.2),f:k%3?1:2});
  for(let k=0;k<9;k++)P.push({k:'spray',t:R3(0,.5),d:.5,x:0,z:0});
  for(let k=0;k<5;k++)P.push({k:'mist',t:R3(0,2.4),x:0});
  for(let k=0;k<10;k++)P.push({k:'spark',t:R3(0,1.4),d:1,x:0,z:0,ok:false});
  // light shafts: see-through streaks of warm light slanting over the western cliff into the shade
  const SB={p:[],u:[],c:[],f:[],ix:[]},shaft=(x,z,w,len,a)=>{const y=z2.h2(x,z),px=-SUN2.z,pz=SUN2.x,pl=Math.hypot(px,pz),ex=px/pl*w,ez=pz/pl*w,S=t=>[x+SUN2.x*t,y+SUN2.y*t,z+SUN2.z*t],k0=SB.p.length/3,ts=[0,len*.45,len];
    ts.forEach((t,n)=>{const c=S(t),br=[.25,1,0][n]*a;SB.p.push(c[0]-ex,c[1],c[2]-ez,c[0]+ex,c[1],c[2]+ez);SB.u.push(0,n*.5,1,n*.5);SB.c.push(br,br*.86,br*.5,br,br*.86,br*.5)});for(let n=0;n<2;n++){const q=k0+n*2;SB.ix.push(q,q+1,q+2,q+1,q+3,q+2)}};
  for(const [x,z,w,l,a] of[[-33.5,-133,2.2,17,.6],[-36,-124,1.4,16,.42],[-30,-139,1.2,16,.38],[-34,-110,1.8,17,.46],[-33,-93,1.5,16,.42],[-37,-76,1.6,15,.4],[-31,-83,1.1,16,.32],[-40,-146,1.5,15,.4]])shaft(x,z,w,l,a);
  const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.Float32BufferAttribute(SB.p,3));sg.setAttribute('uv',new THREE.Float32BufferAttribute(SB.u,2));sg.setAttribute('color',new THREE.Float32BufferAttribute(SB.c,3));sg.setIndex(SB.ix);
  const sm=new THREE.Mesh(sg,ps1('tex_shaft',[1,1,1],0,THREE.DoubleSide,{vc:true,baked:true,add:true}));sm.renderOrder=3;G.add(sm);z2.shafts=sm;
  // soft glow sprites round each flame and crystal
  z2.glows=LIGHTS2.map(l=>({x:l.x,y:l.y,z:l.z,c:l.c,r:l.r,p:R3(0,6)}));
}
const camR=new THREE.Vector3(),camU=new THREE.Vector3();
function fxQuad(b,x,y,z,s,cell,r,g,bl,rot=0){
  if(b.k>=b.n)return;const P=b.g.attributes.position.array,U=b.g.attributes.uv.array,C=b.g.attributes.color.array,o=b.k*12,cs=Math.cos(rot)*s,sn=Math.sin(rot)*s,u0=(cell%4)/4,v1=1-Math.floor(cell/4)/2,u1=u0+.25,v0=v1-.5,e=.004;
  const rx=camR.x*cs+camU.x*sn,ry=camR.y*cs+camU.y*sn,rz=camR.z*cs+camU.z*sn,ux=camU.x*cs-camR.x*sn,uy=camU.y*cs-camR.y*sn,uz=camU.z*cs-camR.z*sn;
  P[o]=x-rx-ux;P[o+1]=y-ry-uy;P[o+2]=z-rz-uz;P[o+3]=x+rx-ux;P[o+4]=y+ry-uy;P[o+5]=z+rz-uz;P[o+6]=x-rx+ux;P[o+7]=y-ry+uy;P[o+8]=z-rz+uz;P[o+9]=x+rx+ux;P[o+10]=y+ry+uy;P[o+11]=z+rz+uz;
  const q=b.k*8;U[q]=u0+e;U[q+1]=v0+e;U[q+2]=u1-e;U[q+3]=v0+e;U[q+4]=u0+e;U[q+5]=v1-e;U[q+6]=u1-e;U[q+7]=v1-e;for(let k=0;k<4;k++){C[o+k*3]=r;C[o+k*3+1]=g;C[o+k*3+2]=bl}b.k++}
const PIPL={sv:1,a:[.5,.57,.82]};
function updateZone2(dt){
  PSU.t.value=elapsed;if(!z2)return;
  const M=z2.MAT;M.water.uniforms.uOff.value.set(elapsed*.035,elapsed*.03);M.glint.uniforms.uOff.value.set(-elapsed*.05,elapsed*.022);
  z2.fallM.uniforms.uOff.value.set(0,elapsed*.55);z2.fallA.uniforms.uOff.value.set(.3,elapsed*.9);z2.shafts.material.uniforms.uOff.value.set(Math.sin(elapsed*.3)*.08,0);
  // near chunks get the detailed version, far ones the simple one (with a little slack so they don't flicker at the line)
  const cx=camera.position.x,cz=camera.position.z;
  for(const ch of CH2){const dx=Math.max(ch.x0-cx,0,cx-ch.x0-20),dz=Math.max(cz-ch.z1,0,ch.z1-20-cz),d=Math.hypot(dx,dz);if(ch.near?d>LOD2[1]+5:d<LOD2[1]+2)ch.near=!ch.near;ch.H.visible=ch.near;ch.L.visible=!ch.near}
  const on=zone===1;FX2.add.m.visible=FX2.cut.m.visible=on;if(!on)return;
  // the misty pass: fog closes in as you climb toward the next gate
  const mist=sm2((-140-P.z)/9),hz=HAZE2,ms=MIST2,fc=[0,1,2].map(k=>lerp(hz[k],ms[k],mist)/255),fn=lerp(HAZEN,9,mist),ff=lerp(HAZEF,40,mist);
  scene.fog.color.setRGB(fc[0],fc[1],fc[2]);scene.fog.near=fn;scene.fog.far=ff;PSU.fogN.value=fn;PSU.fogF.value=ff;PSU.fogC.value.set(fc[0],fc[1],fc[2]);SKYU.mist.value=mist;scene.background.setRGB(fc[0],fc[1],fc[2]);
  psSky.position.copy(camera.position);z2.clouds.rotation.y=elapsed*.004;z2.bands.rotation.y=-elapsed*.0025;if(blades3)z2.sails.rotation.z=blades3.rotation.z;
  // Pip takes his light from the painted ground he stands on: sun, shade, torch glow
  {const ins=z2.insAt(P.x,P.z),sv=ins?0:z2.sunVis(P.x,P.y+.9,P.z),k=Math.min(1,dt*6),a=[AMB2[0],AMB2[1],AMB2[2]].map(v=>v*(ins?lerp(.7,.42,ins):1));
    for(const l of LIGHTS2){const d2=(l.x-P.x)**2+(l.y-P.y-.7)**2+(l.z-P.z)**2;if(d2<l.r*l.r*9){const c=1-Math.sqrt(d2)/(l.r*3),w=.8*c*c/(1+d2/(l.r*l.r)*1.4);a[0]+=l.c[0]*w;a[1]+=l.c[1]*w;a[2]+=l.c[2]*w}}
    PIPL.sv=lerp(PIPL.sv,sv,k);PIPL.a=PIPL.a.map((v,q)=>lerp(v,a[q],k));PSU.amb.value.set(PIPL.a[0],PIPL.a[1],PIPL.a[2]);PSU.sun.value.set(Math.max(0,SUNC2[0]*1.18-AMB2[0])*PIPL.sv,Math.max(0,SUNC2[1]*1.18-AMB2[1])*PIPL.sv,Math.max(0,SUNC2[2]*1.1-AMB2[2])*PIPL.sv)}
  for(const e of EN){if(!e.alive||e.z>-61||e.z<GATES[1])continue;const l=z2.LS(e.x,e.y+.5,e.z);e.o.m.material.color.setRGB(Math.min(1,l[0]*.95),Math.min(1,l[1]*.95),Math.min(1,l[2]*.95))}
  // sprites
  camR.setFromMatrixColumn(camera.matrixWorld,0);camU.setFromMatrixColumn(camera.matrixWorld,1);
  const A=FX2.add,Cc=FX2.cut;A.k=Cc.k=0;const F=V2.F,WL=V2.WL;
  for(const g of z2.glows){const near=clamp((Math.hypot(g.x-camera.position.x,g.y-camera.position.y,g.z-camera.position.z)-2.5)/5,0,1),fl=(.8+.2*Math.sin(elapsed*9+g.p)*Math.sin(elapsed*5.3+g.p*2))*near,s=g.r*.34;if(near>.02)fxQuad(A,g.x,g.y+.1,g.z,s,0,g.c[0]*.34*fl,g.c[1]*.34*fl,g.c[2]*.34*fl)}   // glows dim as the camera gets close, so they never wash out the picture
  for(const p of FX2.parts){
    if(p.k==='fly'){const t=elapsed*.5+p.p,b=Math.max(0,Math.sin(elapsed*1.7+p.p*3))*p.s;fxQuad(A,p.hx+Math.sin(t)*1.6+Math.sin(t*2.3)*.5,F+p.hy+Math.sin(t*1.7)*.5,p.hz+Math.cos(t*.8)*1.6,.13+.05*b,0,.75*b,1*b,.3*b)}
    else if(p.k==='leaf'){p.y-=dt*1.15*p.s;p.p+=dt;if(p.y<p.g){const a=R3(0,6.3),r=R3(3,15);p.x=P.x+Math.sin(a)*r;p.z=P.z+Math.cos(a)*r;const t=z2.kind(p.x,p.z);p.g=t<0?-99:z2.h2(p.x,p.z);p.y=t===T.CAVE||t===T.ALC||t<0?-99:p.g+R3(5,9);p.l=z2.LS(p.x,p.g+1,p.z)}
      if(p.y>-90)fxQuad(Cc,p.x+Math.sin(p.p*1.9)*.7,p.y,p.z+Math.cos(p.p*1.3)*.5,.2*p.s,p.f,p.l[0],p.l[1],p.l[2],p.p*2.4)}
    else if(p.k==='spray'){p.t+=dt;if(p.t>p.d){p.t=0;p.d=R3(.3,.5);p.x=-17.5+R3(-2.6,2.6);p.z=-149.3+R3(-.2,.9);p.f=rnd3()<.5?3:4;p.s=R3(.55,.95)}const k=p.t/p.d;fxQuad(Cc,p.x,WL+.25+k*.5*p.s,p.z,p.s*(.6+.5*k),p.f,1,1,1)}
    else if(p.k==='mist'){p.t+=dt;if(p.t>2.4){p.t=0;p.x=-17.5+R3(-2.4,2.4)}const k=p.t/2.4,a=Math.sin(k*PI)*.34;fxQuad(A,p.x,WL+.5+k*2.6,-149.1+k*.8,1.1+k*1.3,5,a,a,a*1.05)}
    else{p.t-=dt;if(p.t<=0){p.t=p.d=R3(.5,.9);p.x=P.x+R3(-12,12);p.z=P.z+R3(-12,12);p.ok=z2.kind(p.x,p.z)===T.WATER&&z2.sunVis(p.x,WL+.2,p.z)>.5;p.f=rnd3()<.5?6:7;p.s=R3(.28,.5)}
      if(p.ok){const a=Math.sin((1-p.t/p.d)*PI);fxQuad(A,p.x,WL+.2,p.z,p.s*a,p.f,a,a,a*.9)}}}
  for(const b of[A,Cc]){b.g.setDrawRange(0,b.k*6);b.g.attributes.position.needsUpdate=b.g.attributes.uv.needsUpdate=b.g.attributes.color.needsUpdate=true}
  if(z2.crys)z2.crys.material.uniforms.uTint.value.setScalar(.92+.1*Math.sin(elapsed*2.2));
}
