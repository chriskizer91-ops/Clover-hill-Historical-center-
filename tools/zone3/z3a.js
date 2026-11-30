/* ---------------- Zone 3: Cel-Shaded Pillars ----------------
   A seaside, built the way the best GameCube and PS2 cartoon games were built (Wind Waker, Okami, about 2002-2006):
   - flat-topped grassy land with sheer rock sides; every shape is wrapped in an ink line that swells and thins like a brush stroke
   - a flat blue sea: the wave lines are a sliding picture, and the foam comes from a map of how far each bit of water is from land
   - a drawn sun and painted clouds; the finished picture is shrunk and laid softly back over itself for the far-away blur and the glow
   - flowers that spring up in Pip's footsteps, tall grass that parts around him, puffy smoke, curly wind lines, a face made of swapped drawings
   Places are written as (x, steps north of the zone 2 gate). */
const Z3=GATES[1],WL3=-.8,zv=v=>Z3-v;
const DOFA='1.-smoothstep(30.,125.,1./gl_FragCoord.w)';   // written into the picture's spare channel: 1 = near and sharp, 0 = far and soft
const CEL={fogC:{value:new THREE.Vector3(.8,.93,1)},fogN:{value:60},fogF:{value:300},pip:{value:new THREE.Vector4()},trail:{value:[0,1,2].map(()=>new THREE.Vector4())},
  rip:{value:[0,1,2,3].map(()=>new THREE.Vector4(0,0,-99,0))},sunA:{value:new THREE.Vector2(1,0)},sdf:{value:null},rect:{value:new THREE.Vector4()}};
const CELP=`uniform vec3 uFogC;uniform float uFogN;uniform float uFogF;uniform float uInv;uniform float uExp;
vec3 invTM3(vec3 y){y=min(y,vec3(.9));vec3 A=2.51-2.43*y,B=.03-.59*y;return(-B+sqrt(B*B+.56*A*y))/(2.*A);}
vec3 celOut(vec3 c){if(uInv>.5){vec3 l=pow(max(c,0.),vec3(2.2));l=min(invTM3(l),vec3(1.2))/uExp;c=pow(l,vec3(.4545));}return c;}
`;
const CELT=`gl_FragColor.rgb=mix(celOut(gl_FragColor.rgb),uFogC,smoothstep(uFogN,uFogF,vD));gl_FragColor.a=${DOFA};`;
const celU=o=>Object.assign({uFogC:CEL.fogC,uFogN:CEL.fogN,uFogF:CEL.fogF,uInv:TM.inv,uExp:TM.exp,uT:WIND.t},o);
const CELFOG=new THREE.Color(.8,.93,1);
const rng3=mkRng(31337),Q3=(a,b)=>a+rng3()*(b-a);
let z3=null;
const L3={PL:[],walk:[],wet:[],keep:[]};   // every piece of land; the pieces Pip can walk on; round things standing in the sea; spots scenery must leave clear

// round the corners of a hand-placed outline (a point marked ,1 stays sharp), then roughen it a little
function shape3(pts,it=2,wob=0){
  let A=pts.map(p=>[p[0],p[1],p[2]||0]);
  for(let k=0;k<it;k++){const B=[],n=A.length;
    for(let i=0;i<n;i++){const a=A[(i+n-1)%n],b=A[i],c=A[(i+1)%n];if(b[2]){B.push(b);continue}
      B.push([a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75,0],[c[0]*.25+b[0]*.75,c[1]*.25+b[1]*.75,0])}
    A=B}
  if(wob){const n=A.length,B=A.map((b,i)=>{const a=A[(i+n-1)%n],c=A[(i+1)%n];if(a[2]||b[2]||c[2])return b;const dx=c[0]-a[0],dz=c[1]-a[1],l=Math.hypot(dx,dz)||1,w=(vnoise(b[0]*.55+9,b[1]*.55+4)-.5)*2*wob;return[b[0]+dz/l*w,b[1]-dx/l*w,0]});A=B}
  return A.map(p=>[p[0],zv(p[1])]);
}
function inPoly(p,x,z){let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const a=p[i],b=p[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c}
// a bag of triangles that grows as the level is put together
function GB3(){const o={p:[],n:[],u:[],c:[],i:[],
  v(x,y,z,nx,ny,nz,u=0,v=0,r=1,g=1,b=1){o.p.push(x,y,z);o.n.push(nx,ny,nz);o.u.push(u,v);o.c.push(r,g,b);return o.p.length/3-1},
  tri(a,b,c,nx,ny,nz){const P=o.p,ux=P[b*3]-P[a*3],uy=P[b*3+1]-P[a*3+1],uz=P[b*3+2]-P[a*3+2],vx=P[c*3]-P[a*3],vy=P[c*3+1]-P[a*3+1],vz=P[c*3+2]-P[a*3+2];
    if((uy*vz-uz*vy)*nx+(uz*vx-ux*vz)*ny+(ux*vy-uy*vx)*nz<0)o.i.push(a,c,b);else o.i.push(a,b,c)},
  quad(a,b,c,d,nx,ny,nz){o.tri(a,b,c,nx,ny,nz);o.tri(b,d,c,nx,ny,nz)},
  geo(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(o.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(o.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(o.u,2));g.setAttribute('color',new THREE.Float32BufferAttribute(o.c,3));g.setIndex(o.i);return g}};return o}
// the ink line: the same shape again, blown up along its corners and drawn inside-out in near-black.
// How far it is blown up wobbles from place to place, so the line swells and thins like a brush stroke (Okami), and it grows with distance so far things keep their line.
const INK3={};
function ink3(t=.05){const k=t.toFixed(3);return INK3[k]||(INK3[k]=new THREE.ShaderMaterial({side:THREE.BackSide,defines:{THICK:k},uniforms:celU({}),
  vertexShader:`varying float vD;
void main(){vec3 p=position,n=normal;
#ifdef USE_INSTANCING
p=(instanceMatrix*vec4(p,1.)).xyz;n=mat3(instanceMatrix)*n;
#endif
vec4 w=modelMatrix*vec4(p,1.);vec3 wn=normalize(mat3(modelMatrix)*n);float d=distance(cameraPosition,w.xyz);
float br=.74+.44*sin(w.x*1.31+w.y*2.17+w.z*.63)*sin(w.z*1.73-w.y*1.1+w.x*.41);
w.xyz+=wn*THICK*br*clamp(d*.055,.8,3.6);vec4 mv=viewMatrix*w;vD=-mv.z;gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`uniform vec3 uFogC;uniform float uFogN;uniform float uFogF;varying float vD;
void main(){gl_FragColor=vec4(mix(vec3(.105,.075,.07),uFogC,smoothstep(uFogN,uFogF,vD)*.9),${DOFA});}`}))}
function inkGeo(geo){   // the same shape with the normals of touching corners averaged, so the blown-up copy has no gaps
  const p=geo.attributes.position,nr=geo.attributes.normal,M=new Map(),key=i=>Math.round(p.getX(i)*400)+','+Math.round(p.getY(i)*400)+','+Math.round(p.getZ(i)*400);
  for(let i=0;i<p.count;i++){const q=key(i);let a=M.get(q);if(!a){a=[0,0,0];M.set(q,a)}a[0]+=nr.getX(i);a[1]+=nr.getY(i);a[2]+=nr.getZ(i)}
  const out=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const a=M.get(key(i)),l=Math.hypot(a[0],a[1],a[2])||1;out[i*3]=a[0]/l;out[i*3+1]=a[1]/l;out[i*3+2]=a[2]/l}
  const o=new THREE.BufferGeometry();o.setAttribute('position',p.clone());o.setAttribute('normal',new THREE.Float32BufferAttribute(out,3));if(geo.index)o.setIndex(geo.index.clone());return o}
// scenery that never moves is glued together: one mesh per paint, one for all the ink
// (two lots: scenery up on the terrace, and scenery down by the sea, which zone 4 can switch off when it cannot be seen)
const SB3=[{m:{},ink:{}},{m:{},ink:{}}];
function put3(geo,mat,M4,inkT=.05,tint=null){const B=SB3[M4&&M4.elements[13]>6.4&&M4.elements[14]<zv(68)?1:0];(B.m[mat]||(B.m[mat]=[])).push([geo,M4,tint]);if(inkT)(B.ink[inkT]||(B.ink[inkT]=[])).push([inkGeo(geo),M4])}
const TRS=(x,y,z,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
function merge3(parts,uv=true){const P=[],N=[],U=[],C=[];let col=false;
  for(const [g0,m,t] of parts){const g=g0.index?g0.toNonIndexed():g0.clone();if(m)g.applyMatrix4(m);const n=g.attributes.position.count;P.push(g.attributes.position.array);N.push(g.attributes.normal.array);
    if(uv){U.push(g.attributes.uv.array);const c=new Float32Array(n*3),gc=g0.attributes.color&&(g0.index?g.attributes.color:g0.attributes.color);for(let i=0;i<n;i++){c[i*3]=(t?t[0]:1)*(gc?gc.getX(i):1);c[i*3+1]=(t?t[1]:1)*(gc?gc.getY(i):1);c[i*3+2]=(t?t[2]:1)*(gc?gc.getZ(i):1)}C.push(c);if(t||gc)col=true}}
  const cat=(A,k)=>{let n=0;for(const a of A)n+=a.length;const o=new Float32Array(n);n=0;for(const a of A){o.set(a,n);n+=a.length}return new THREE.BufferAttribute(o,k)};
  const o=new THREE.BufferGeometry();o.setAttribute('position',cat(P,3));o.setAttribute('normal',cat(N,3));if(uv){o.setAttribute('uv',cat(U,2));o.setAttribute('color',cat(C,3))}return o}
// distance from every square of a grid to the nearest filled square (Felzenszwalb's two-sweep method)
function edt3(mask,w,h){const INF=1e20,f=new Float64Array(w*h),n=Math.max(w,h),d=new Float64Array(n),ff=new Float64Array(n),v=new Int32Array(n),z=new Float64Array(n+1);
  for(let i=0;i<w*h;i++)f[i]=mask[i]?0:INF;
  const run=(len)=>{let k=0;v[0]=0;z[0]=-INF;z[1]=INF;
    for(let q=1;q<len;q++){let s;for(;;){const p=v[k];s=((ff[q]+q*q)-(ff[p]+p*p))/(2*q-2*p);if(s<=z[k]&&k>0)k--;else break}k++;v[k]=q;z[k]=s;z[k+1]=INF}
    k=0;for(let q=0;q<len;q++){while(z[k+1]<q)k++;const p=v[k];d[q]=(q-p)*(q-p)+ff[p]}};
  for(let x=0;x<w;x++){for(let y=0;y<h;y++)ff[y]=f[y*w+x];run(h);for(let y=0;y<h;y++)f[y*w+x]=d[y]}
  for(let y=0;y<h;y++){for(let x=0;x<w;x++)ff[x]=f[y*w+x];run(w);for(let x=0;x<w;x++)f[y*w+x]=d[x]}
  const o=new Float32Array(w*h);for(let i=0;i<w*h;i++)o[i]=Math.sqrt(Math.min(f[i],1e9));return o}
function fillPoly3(mask,w,h,p,x0,z0,cs){   // p in world x,z; grid square (i,j) sits at x0+i*cs, z0-j*cs
  for(let j=0;j<h;j++){const z=z0-j*cs,xs=[];for(let a=0,b=p.length-1;a<p.length;b=a++){const A=p[a],B=p[b];if((A[1]>z)!==(B[1]>z))xs.push((B[0]-A[0])*(z-A[1])/(B[1]-A[1])+A[0])}
    xs.sort((a,b)=>a-b);for(let k=0;k+1<xs.length;k+=2){const i0=Math.max(0,Math.ceil((xs[k]-x0)/cs)),i1=Math.min(w-1,Math.floor((xs[k+1]-x0)/cs));for(let i=i0;i<=i1;i++)mask[j*w+i]=1}}}
const SG={x0:-66,v0:-10,cs:.5,n:264,h:null};
function sandH(x,z){const g=SG,fx=clamp((x-g.x0)/g.cs,0,g.n-1.001),fz=clamp((Z3-z-g.v0)/g.cs,0,g.n-1.001),i=fx|0,j=fz|0,u=fx-i,w=fz-j,H=g.h,k=j*g.n+i;return(H[k]*(1-u)+H[k+1]*u)*(1-w)+(H[k+g.n]*(1-u)+H[k+g.n+1]*u)*w}
// the top of the walkable grass under a point (or null)
function grassAt(x,z){let t=null;for(const pl of L3.walk)if(x>=pl.x0&&x<=pl.x1&&z>=pl.z0&&z<=pl.z1&&inPoly(pl.p,x,z)&&(t===null||pl.top>t))t=pl.top;return t}
function solidAt3(x,y,z){for(const pl of L3.PL)if(y<pl.top-.05&&y>pl.bot&&x>=pl.x0&&x<=pl.x1&&z>=pl.z0&&z<=pl.z1&&inPoly(pl.p,x,z))return true;for(const c of L3.tall)if(y<c[3]&&(x-c[0])*(x-c[0])+(z-c[1])*(z-c[1])<c[2]*c[2])return true;return false}
L3.tall=[];

/* one piece of land: a flat top, sheer sides, an ink line round it, and (on grass) a scalloped fringe hanging over the edge */
function plate3(B2,name,side,top,pts,o={}){
  const B=o.up?B2.up:B2.low;
  const p=shape3(pts,o.it===undefined?2:o.it,o.wob||0),n=p.length,bot=o.bot===undefined?-1.3:o.bot;
  let ar=0;for(let i=0;i<n;i++){const a=p[i],b=p[(i+1)%n];ar+=a[0]*b[1]-b[0]*a[1]}const sg=ar>0?1:-1;
  const en=p.map((a,i)=>{const b=p[(i+1)%n],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1;return[sg*dz/l,-sg*dx/l,l]});
  const vn=p.map((a,i)=>{const e0=en[(i+n-1)%n],e1=en[i],x=e0[0]+e1[0],z=e0[1]+e1[1],l=Math.hypot(x,z)||1;return[x/l,z/l]});
  let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const a of p){x0=Math.min(x0,a[0]);x1=Math.max(x1,a[0]);z0=Math.min(z0,a[1]);z1=Math.max(z1,a[1])}
  const pl={name,p,top,bot,x0,x1,z0,z1,side,walk:!!o.walk};L3.PL.push(pl);if(o.walk)L3.walk.push(pl);
  if(!o.ghost)solids.push({t:'poly',p,x0,x1,z0,z1,top,bottom:bot,g:o.walk?1:0});
  // top
  const T=B.top,tc=o.tc||[1,1,1],ti=p.map(a=>T.v(a[0],top,a[1],0,1,0,a[0]/4,-a[1]/4,tc[0],tc[1],tc[2]));
  const faces=THREE.ShapeUtils.triangulateShape(p.map(a=>new THREE.Vector2(a[0],a[1])),[]);for(const f of faces)T.tri(ti[f[0]],ti[f[1]],ti[f[2]],0,1,0);
  // sides: rings of corners from the top edge down; the middle rings are pushed out a little here and there so the rock is not ruler-straight
  const ys=[top];{const hh=top-Math.max(bot,WL3+.5);for(let k=1;k<Math.round(hh/2.5);k++)ys.push(top-hh*k/Math.round(hh/2.5));if(top>WL3+.9&&bot<WL3+.4)ys.push(WL3+.5);ys.push(bot)}
  const Sd=B[side],I=B.ink,rows=[],irows=[];let per=0;const U=[0];for(let i=0;i<n;i++){per+=en[i][2];U.push(per)}
  ys.forEach((y,k)=>{const row=[],ir=[],mid=k>0&&k<ys.length-1&&y>WL3+.6;
    for(let i=0;i<=n;i++){const q=i%n,a=p[q],nn=vn[q],off=mid?(vnoise(q*.41+top*3.1,k*1.7+top)-.25)*.42:0,x=a[0]+nn[0]*off,z=a[1]+nn[1]*off,dk=y<WL3+.4?.6:top-bot>3?lerp(.8,1.08,sm2((y-WL3)/(top-WL3))):1;
      row.push(Sd.v(x,y,z,nn[0],0,nn[1],U[i]/4,y/4,dk,dk,dk*1.04));
      if(i<n){const l=k?1:Math.SQRT2;ir.push(I.v(x,y,z,nn[0]/l,k?0:.7071,nn[1]/l))}}
    ir.push(ir[0]);rows.push(row);irows.push(ir)});
  for(let k=0;k+1<ys.length;k++)for(let i=0;i<n;i++){const e=en[i];Sd.quad(rows[k][i],rows[k][i+1],rows[k+1][i],rows[k+1][i+1],e[0],0,e[1]);I.quad(irows[k][i],irows[k][i+1],irows[k+1][i],irows[k+1][i+1],e[0],0,e[1])}
  for(const f of faces)I.tri(irows[0][f[0]],irows[0][f[1]],irows[0][f[2]],0,1,0);
  if(bot>WL3){const L=ys.length-1,bi=p.map(a=>Sd.v(a[0],bot,a[1],0,-1,0,a[0]/4,-a[1]/4,.55,.55,.6));for(const f of faces){Sd.tri(bi[f[0]],bi[f[1]],bi[f[2]],0,-1,0);I.tri(irows[L][f[0]],irows[L][f[1]],irows[L][f[2]],0,-1,0)}}   // a piece that hangs in the air needs an underside
  // fringe
  if(o.fringe!==0){const F=B.fringe,drop=o.fringe||Math.min(.95,(top-Math.max(bot,WL3))*.5),fr=[];
    for(let i=0;i<=n;i++){const q=i%n,a=p[q],nn=vn[q];fr.push([F.v(a[0]+nn[0]*.05,top+.015,a[1]+nn[1]*.05,0,1,0,U[i]/1.7,1,tc[0],tc[1],tc[2]),F.v(a[0]+nn[0]*.09,top-drop,a[1]+nn[1]*.09,0,1,0,U[i]/1.7,0,tc[0],tc[1],tc[2])])}
    for(let i=0;i<n;i++){const e=en[i];F.quad(fr[i][0],fr[i+1][0],fr[i][1],fr[i+1][1],e[0],0,e[1])}}
  return pl;
}

function buildLand3(G,MT){
  const bag=()=>({top:GB3(),cliff:GB3(),rock:GB3(),ink:GB3(),fringe:GB3()}),B={up:bag(),low:bag()};
  /* --- the lay of the land --- */
  // boundary walls: the mountains the misty pass came through, and the tall bank down the west side
  plate3(B,'south-west wall','cliff',12.6,[[-66,-8,1],[-5,-8,1],[-5,1.2,1],[-9,2.6],[-17,3.4],[-25,2.6],[-33,3.6],[-41,4.6],[-50,7],[-66,7,1]],{wob:.3,tc:[.86,.9,.86]});
  plate3(B,'south-east wall','cliff',11.2,[[5,-8,1],[66,-8,1],[66,5,1],[52,4.4],[42,3],[32,3.8],[22,2.6],[13,2.4],[5,1.2,1]],{wob:.3,tc:[.86,.9,.86]});
  plate3(B,'west bank 1','cliff',9.6,[[-66,3,1],[-46,3.5],[-41.5,8],[-43,16],[-41.5,23],[-45,26.5],[-66,26.5,1]],{wob:.3,tc:[.9,.94,.9]});
  plate3(B,'west bank 2','cliff',7.0,[[-66,22,1],[-46,22.5],[-42,28],[-43.5,36],[-45.5,44],[-44.5,50.5],[-66,50.5,1]],{wob:.3,tc:[.94,.97,.94]});
  plate3(B,'west bank 3','cliff',8.8,[[-66,46,1],[-48,47],[-43,53],[-42,61],[-43,68],[-47,72.5],[-66,72.5,1]],{wob:.3,tc:[.9,.94,.9]});
  // the terrace at the far end (the old zone 3 terrace, now the whole width of the coast)
  plate3(B,'terrace','cliff',7.2,[[-66,68,1],[-45,69.5],[-39,73.4],[-33.5,77.6],[-24,79.2],[-15,78],[-10,77],[-5,77],[0,77],[5,77],[11,77.6],[19,79.4],[26,78.6],[31,75.6],[35,71.6],[39.5,68.6],[44,67.6],[48,70.2],[49.6,78],[48.6,89],[49.8,100],[48.6,107],[48,110.9,1],[-66,110.9,1]],{it:3,walk:1,wob:.12,up:1});
  // a long point of land running east from the terrace's far corner: it closes the bay to the north, so the sea never has to reach round behind zone 4
  plate3(B,'north-east point','cliff',7.2,[[46,103.4],[62,101.6],[95,102.8],[140,100.6],[200,103],[300,101,1],[300,111.5,1],[46,111.5,1]],{wob:.3,tc:[.94,.97,.94],ghost:1,up:1});
  // the two lawns Pip crosses, and the small islands
  plate3(B,'south lawn','cliff',0,[[-47,0,1],[-5,0,1],[5,0,1],[8.5,.6],[11.5,3.4],[13.6,9],[15,16.5],[13.6,24],[15,31],[13,37.6],[8.6,41.4],[3.5,42.6],[-4,42.6],[-8.6,40.6],[-13,38.2],[-20,37.2],[-28,38.4],[-36,40.2],[-47,40.2,1]],{it:3,walk:1,wob:.1,fringe:.34});
  plate3(B,'north green','cliff',0,[[-48,57.4,1],[-37,56.6],[-29,55.4],[-20,57.2],[-11,55.8],[-4,54.4],[2,54.1],[9,55.2],[14.4,58.2],[16.8,63.6],[16,70],[18,75],[22,81,1],[-48,81,1]],{it:3,walk:1,wob:.1,fringe:.34});
  plate3(B,'lagoon islet','rock',.3,[[-25.4,44.6],[-22.6,43.8],[-20.2,45.4],[-19.8,48.2],[-21.6,50.2],[-24.6,50.4],[-26.6,48.6],[-26.9,46.2]],{walk:1,wob:.15,fringe:.3});
  plate3(B,'lighthouse rock','rock',1.3,[[37.1,27.6],[40.1,25.2],[44.1,25.4],[47.1,28.4],[47.5,32.6],[45.7,36],[42.1,37.6],[38.5,36.6],[36.5,33.2],[36.1,30.2]],{walk:1,wob:.2,fringe:.5});
  plate3(B,'lighthouse step','rock',.45,[[33.3,28.8],[35.7,27.6],[37.9,29],[38.1,32.6],[36.1,34.4],[33.7,33.4],[32.7,31]],{walk:1,wob:.12,fringe:.3});
  // ledges up the west cliff behind the hut (a back way onto the terrace)
  plate3(B,'ledge 1','cliff',4.9,[[-43,64.2,1],[-40.4,64],[-38.5,65.4],[-38.3,67.4],[-40,68.6],[-43,68.6,1]],{walk:1,fringe:.5,bot:3.6});
  plate3(B,'ledge 2','cliff',6.1,[[-44,69.6,1],[-41,69.4],[-38.8,70.4],[-38.2,72.2],[-39.6,73.4],[-44,73.6,1]],{walk:1,fringe:.5,bot:4.9});
  // grassy shelves on the face of the terrace cliff (out of reach for now)
  plate3(B,'shelf 1','cliff',3.9,[[-19.4,80,1],[-18.6,77],[-15.6,76.2],[-12.6,76.8],[-11.8,79.6,1]],{walk:1,fringe:.45,bot:3.2});
  plate3(B,'shelf 2','cliff',4.7,[[13.2,79.6,1],[13.8,76.6],[16.8,75.8],[19.8,77.2],[20.6,80.6,1]],{walk:1,fringe:.45,bot:4});
  plate3(B,'shelf 3','cliff',3.3,[[25.8,80,1],[26.6,76.4],[29,74.6],[31.6,73.2],[33.4,75.4,1]],{walk:1,fringe:.45,bot:2.6});

  /* --- sand: wherever a beach is drawn the sand lies just below the grass; away from a beach it slides down under the sea --- */
  const BEACH=[
    [[8,0],[27,0],[28.6,6],[26,14],[26.8,22],[25.4,30],[22.6,37],[17.5,41.6],[12.5,43.2],[8.6,42],[7,38.6],[11,31],[11,9]],                 // east beach
    [[13.5,56.6],[19,55.6],[25.6,58.4],[29,64],[28.6,71],[26,77.4],[21,82],[13,82],[13.5,62]],                                                // north beach
    [[-47,38],[-36,38.4],[-30,40.4],[-32.4,43.6],[-39.6,45],[-47,44.6]],                                                                  // lagoon, south-west corner
    [[-41,53.6],[-34,53],[-30.6,55],[-33,58.2],[-41,58.4]]                                                                                // lagoon, by the hut
  ].map(b=>shape3(b,2,.2));
  {const g=SG,n=g.n,mask=new Uint8Array(n*n);for(const b of BEACH)fillPoly3(mask,n,n,b,g.x0,zv(g.v0),g.cs);
   const d=edt3(mask,n,n);g.h=new Float32Array(n*n);
   for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,dd=d[k]*g.cs,x=g.x0+i*g.cs,z=zv(g.v0)-j*g.cs,dune=(vnoise(x*.33+3,z*.33+7)-.5)*.2*(1-sm2(dd/2.2));
     g.h[k]=(dd<4?-.35-.3*dd:Math.max(-3.4,-1.55-.6*(dd-4)))+dune}}
  solids.push({t:'h',x0:SG.x0+1,x1:SG.x0+(SG.n-1)*SG.cs-1,z0:zv(112),z1:Z3,fn:sandH,sand:1});
  {const S=GB3(),g=SG,N=(g.n-1)>>1,id=new Int32Array((N+1)*(N+1)).fill(-1),hh=(I,J)=>g.h[(2*J)*g.n+2*I],
     vert=(I,J)=>{const k=J*(N+1)+I;if(id[k]>=0)return id[k];const x=g.x0+I,z=zv(g.v0)-J,h=hh(I,J),hx=hh(Math.min(N,I+1),J)-hh(Math.max(0,I-1),J),hz=hh(I,Math.min(N,J+1))-hh(I,Math.max(0,J-1)),l=Math.hypot(hx/2,1,hz/2),
       wet=sm2((WL3+.34-h)/.3),c=[lerp(1,.74,wet),lerp(1,.72,wet),lerp(1,.7,wet)];return id[k]=S.v(x,h,z,-hx/2/l,1/l,hz/2/l,x/3.5,-z/3.5,c[0],c[1],c[2])};
   for(let J=0;J<N;J++)for(let I=0;I<N;I++){if(Math.max(hh(I,J),hh(I+1,J),hh(I,J+1),hh(I+1,J+1))<WL3-.12)continue;S.quad(vert(I,J),vert(I+1,J),vert(I,J+1),vert(I+1,J+1),0,1,0)}
   const m=new THREE.Mesh(S.geo(),MT.sand);z3.low.add(m);z3.sand=m}
  /* --- turn the bags of triangles into meshes --- */
  for(const [b,par] of[[B.up,G],[B.low,z3.low]]){par.add(new THREE.Mesh(b.top.geo(),MT.grass),new THREE.Mesh(b.cliff.geo(),MT.cliff),new THREE.Mesh(b.fringe.geo(),MT.fringe));if(b.rock.i.length)par.add(new THREE.Mesh(b.rock.geo(),MT.rockSide));
    const g=b.ink.geo();g.deleteAttribute('uv');g.deleteAttribute('color');par.add(new THREE.Mesh(g,ink3(.07)))}
}

/* The sea. One flat sheet. Everything on it is worked out per pixel from two small pictures:
   a map of how far each bit of water is from the nearest land or rock (the foam and the pale shallows follow it),
   and a picture of curved strokes that slides across (the wave lines: a stroke shows wherever the picture is brighter than a level that rises and falls). */
function buildSea3(G){
  const N=512,cs=.25,x0=-64,v0=-8,mask=new Uint8Array(N*N);
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const x=x0+i*cs,z=zv(v0)-j*cs;if(sandH(x,z)>WL3+.02)mask[j*N+i]=1}
  for(const pl of L3.PL)if(pl.bot<WL3)fillPoly3(mask,N,N,pl.p,x0,zv(v0),cs);
  for(const [x,z,r] of L3.wet){const i0=Math.floor((x-r-x0)/cs),i1=Math.ceil((x+r-x0)/cs),j0=Math.floor((zv(v0)-z-r)/cs),j1=Math.ceil((zv(v0)-z+r)/cs);
    for(let j=Math.max(0,j0);j<=Math.min(N-1,j1);j++)for(let i=Math.max(0,i0);i<=Math.min(N-1,i1);i++)if(Math.hypot(x0+i*cs-x,zv(v0)-j*cs-z)<=r)mask[j*N+i]=1}
  const d=edt3(mask,N,N),px=new Uint8Array(N*N);for(let i=0;i<N*N;i++)px[i]=Math.min(255,d[i]*cs/8*255);
  const sdf=new THREE.DataTexture(px,N,N,THREE.LuminanceFormat);sdf.minFilter=sdf.magFilter=THREE.LinearFilter;sdf.generateMipmaps=false;sdf.needsUpdate=true;
  CEL.sdf.value=sdf;CEL.rect.value.set(x0,zv(v0),N*cs,-N*cs);z3.sdf={px,N,cs,x0,z0:zv(v0),mask};
  // the stroke picture: crescents that are brightest along their spine, so a rising level makes each one thin out and shorten
  const W=256,wc=mk(W,W),g=wc.getContext('2d'),dr=mkRng(4242);g.fillStyle='#000';g.fillRect(0,0,W,W);g.lineCap='round';
  for(let k=0;k<26;k++){const cx=dr()*W,cy=dr()*W,r=14+dr()*22,a0=dr()*6.3,sp=.7+dr()*.9,sq=.35+dr()*.25;
    for(let pass=0;pass<7;pass++){const t=pass/6,v=Math.round(40+215*t);g.strokeStyle=`rgb(${v},${v},${v})`;g.lineWidth=7.5*(1-t)+1.1;
      for(const ox of[-W,0,W])for(const oy of[-W,0,W]){g.save();g.translate(cx+ox,cy+oy);g.rotate(a0);g.scale(1,sq);g.beginPath();g.arc(0,0,r,-sp*(1-t*.35),sp*(1-t*.35));g.restore();g.stroke()}}}
  const wt=new THREE.CanvasTexture(wc);wt.wrapS=wt.wrapT=THREE.RepeatWrapping;
  posterize('tex_water','tex_cel_water',3,(r,g,b)=>[r*.5+70,g*.62+84,b*.3+178]);const st=tex('tex_cel_water');
  const m=new THREE.ShaderMaterial({uniforms:celU({uSdf:CEL.sdf,uRect:CEL.rect,uWave:{value:wt},uShal:{value:st},uPip:CEL.pip,uRip:CEL.rip,uSunA:CEL.sunA}),
    vertexShader:`varying vec2 vW;varying float vD;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xz;vec4 mv=viewMatrix*w;vD=-mv.z;gl_Position=projectionMatrix*mv;}`,
    fragmentShader:`uniform float uT;uniform sampler2D uSdf;uniform sampler2D uWave;uniform sampler2D uShal;uniform vec4 uRect;uniform vec4 uPip;uniform vec4 uRip[4];uniform vec2 uSunA;
varying vec2 vW;varying float vD;
${CELP}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){vec2 w=vW,s=(w-uRect.xy)/uRect.zw;float d=8.;if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.)d=texture2D(uSdf,s).r*8.;
float wob=sin(w.x*1.9+uT*1.4)*.07+sin(w.y*2.3-uT*1.1)*.07+sin((w.x+w.y)*.9+uT*.7)*.06;
// colour: deep blue, then two paler belts hugging the land
vec3 col=vec3(.075,.42,.86);
col=mix(col,vec3(.13,.58,.92),1.-step(5.2,d+wob*4.));
vec3 sh=texture2D(uShal,w*.09+vec2(uT*.012,uT*.016)).rgb;
col=mix(col,sh,1.-step(2.1,d+wob*2.5));
// wave lines
float nearK=1.-smoothstep(60.,150.,vD);
float a=texture2D(uWave,w*.062+vec2(uT*.017,uT*.023)).r,b=texture2D(uWave,w.yx*.047+vec2(-uT*.013,uT*.018)+.37).r;
float th=.7+.17*sin(uT*.8+w.x*.09+w.y*.06);
float crest=max(step(th,a),step(th+.06,b))*nearK*step(.9,d);
col=mix(col,vec3(.93,.98,1.),crest);
// foam: a solid white edge on everything that touches the water, and rings that pulse outward from it
float e=d+wob,foam=1.-step(.24,e);
float p1=fract(uT*.2),p2=fract(uT*.2+.5);
foam=max(foam,1.-step(.12*(1.-p1),abs(e-.42-p1*1.8)));
foam=max(foam,1.-step(.12*(1.-p2),abs(e-.42-p2*1.8)));
foam*=step(d,7.6);
// Pip, and anything that just splashed, make rings of their own
float pd=distance(w,uPip.xy);foam=max(foam,uPip.z*(1.-step(.08,abs(pd-.44-.05*sin(uT*5.)+wob*.4))));
for(int i=0;i<4;i++){vec4 r=uRip[i];float age=uT-r.z;if(age>0.&&age<1.4){float k=age/1.4;foam=max(foam,1.-step(.1*(1.-k)*r.w,abs(distance(w,r.xy)-.3-age*1.7*r.w+wob*.5)));}}
col=mix(col,vec3(1.),foam);
// sun glitter: little diamonds that blink along the line toward the sun
vec2 dir=normalize(w-cameraPosition.xz);float path=smoothstep(.9,.992,dot(dir,uSunA))*smoothstep(10.,34.,vD)*(1.-smoothstep(150.,280.,vD));
vec2 gc=floor(w*.8),gf=fract(w*.8)-.5;float hh=hash(gc);
col=mix(col,vec3(1.,1.,.9),path*step(.6,hh)*step(.55,fract(hh*7.+uT*(.5+hh)))*(1.-step(.2,abs(gf.x)+abs(gf.y)))*(1.-foam));
gl_FragColor=vec4(col,1.);
${CELT}}`});
  // the sheet stops under the west bank and under the north-east point, so zone 4 keeps the views it always had
  const sea=new THREE.Mesh(new THREE.PlaneGeometry(1780,1810),m);sea.rotation.x=-PI/2;sea.position.set(820,WL3,zv(-797));G.add(sea);z3.sea=sea;
}
