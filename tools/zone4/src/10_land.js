/* ---------------- Zone 4: Real 3D Hilltop, the way games are built today ----------------
   A valley about 150 x 150: meadow, lake, stream and waterfall, old forest, ruins, a rocky outcrop, and the windmill hill.
   Places are written as (x, v): v = steps north of the zone 3 gate.
   - the land is a height grid; everything Pip can stand on reads the same grid the picture is made from
   - plants, rocks and trees are "instanced" (one model, drawn many times) and swap to simpler versions with distance (LOD);
     the furthest trees are flat pictures of the real 3D tree taken from 8 sides (impostors): zone 1's billboard trick again
   - a budget keeps the triangles drawn each frame near 1.55 million, shadows included */
const G4=GATES[2],sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
const L4={X0:-75,V0:-1,ST:.5,NX:301,NV:303,
  path:[[0,-.6],[.5,10],[3,24],[2,38],[4,50.6],[8,61],[21,71],[4,83],[22,94],[6,104],[10,109.5]],
  stream:[[-46,96],[-37,88],[-25,78],[-14,67],[-5,58],[4,50.6],[14,45.5],[24,41],[31,36.5],[35.5,33]],
  brook:[[-47.2,119.5],[-46.6,112],[-46,105.2]],
  side:[[[.5,10],[-14,13],[-30,15],[-42,17]],[[3,24],[14,27],[25,29.5]],[[2,38],[-12,44],[-24,52],[-34,64],[-40,78],[-44,90]],[[8,61],[22,60],[36,61],[44,62]],[[13,116],[26,119],[40,121],[52,121.5]],[[5,116],[-10,117],[-26,116],[-38,119]],[[10,124],[8,134],[2,141]]],
  lake:{x:42,v:27,r:13,L:6.45,d:1.5},pool:{x:-46,v:99.6,r:5,L:10.2,d:.42},tarn:{x:-48,v:126.5,r:7.2,L:22.55,d:.8},
  S:{x:10,v:116},ruins:{x:50,v:62},crag:{x:57,v:121.5},out:{x:-50,v:17},HG:null,DP:null,DS:null,SS:null};
const lakeR=(x,v,o)=>{const a=Math.atan2(v-o.v,x-o.x);return o.r*(1+.17*Math.sin(3*a+1)+.09*Math.sin(5*a+2))};
function land4(curveOf){
  const {X0,V0,ST,NX,NV}=L4,N=NX*NV,HG=L4.HG=new Float32Array(N),DP=L4.DP=new Float32Array(N).fill(99),DS=L4.DS=new Float32Array(N).fill(99),SS=L4.SS=new Float32Array(N),D2=L4.D2=new Float32Array(N).fill(99),PH=new Float32Array(N),DB=L4.DB=new Float32Array(N).fill(99);
  const base=(x,v)=>{const n1=vnoise(x/19+3,v/19+1),n2=vnoise(x/7+9,v/7+4),n3=vnoise(x/2.6,v/2.6+7);
    let h=7.2+2*sstep(6,60,v)+(n1-.5)*3*sstep(8,34,v)+(n2-.5)*.8*sstep(3,16,v)+(n3-.5)*.16*sstep(1,6,v);
    const dS=Math.hypot((x-10)*.9,v-116);h+=26*Math.exp(-dS*dS/1058);
    if(x>10){const t=clamp((x-10)/47,0,1),dr=v-(116+5.5*t),T=35.6-11.2*t-1.2*Math.sin(t*9);h=lerp(h,Math.max(h,T),Math.exp(-dr*dr/90)*(x>57?Math.exp(-(x-57)*(x-57)/30):1))}
    h+=3.2*sstep(-18,-36,x)*sstep(34,50,v)*sstep(103,95,v)*(.6+.8*n1);
    {const k=sstep(102.4,104.6,v+(vnoise(x/5,3)-.5)*2.4)*sstep(-21,-33,x);h=lerp(h,Math.max(h,22.8+(n2-.5)*1.2),k)}
    {const d=Math.hypot(x-L4.out.x,v-L4.out.v);h+=6*smooth(1-d/13)}
    const rim=Math.min(x+75,75-x,150-v,Math.abs(x)>51?v+4:99)+(vnoise(x/8+5,v/8)-.5)*5;
    h+=15*smooth(1-(rim-1)/7)+(rim<9?(vnoise(x/3,v/3)-.5)*2.4*smooth(1-(rim-1)/8):0);
    return v<.6?lerp(7.14,h,sstep(-.2,.6,v)*(Math.abs(x)>48?1:0)+(Math.abs(x)>48?0:sstep(.1,.6,v))):h};
  L4.base=base;
  // distance maps round the path and the streams, splatted onto the grid
  const splat=(pts,rad,D,fn)=>{pts.forEach((p,i)=>{const i0=Math.max(0,Math.floor((p.x-rad-X0)/ST)),i1=Math.min(NX-1,Math.ceil((p.x+rad-X0)/ST)),j0=Math.max(0,Math.floor((p.y-rad-V0)/ST)),j1=Math.min(NV-1,Math.ceil((p.y+rad-V0)/ST));
    for(let j=j0;j<=j1;j++)for(let i2=i0;i2<=i1;i2++){const d=Math.hypot(X0+i2*ST-p.x,V0+j*ST-p.y),k=j*NX+i2;if(d<D[k]){D[k]=d;fn&&fn(k,i,p)}}})};
  const dense=(pl,sp)=>curveOf(pl,sp);
  L4.pathP=dense(L4.path,.5);L4.streamP=dense(L4.stream,.5);L4.brookP=dense(L4.brook,.5);L4.sideP=L4.side.map(s=>dense(s,.6));
  const bench=L4.pathP.map(p=>base(p.x,p.y));for(let k=0;k<3;k++)for(let i=1;i<bench.length-1;i++)bench[i]=(bench[i-1]+bench[i]*2+bench[i+1])/4;
  splat(L4.pathP,9,DP,(k,i)=>{PH[k]=bench[i]});
  for(const s of L4.sideP)splat(s,7,D2);
  const ns=L4.streamP.length;L4.bed=s=>lerp(9.72,6.18,s)-.28*sstep(.27,.3,s)-.28*sstep(.52,.55,s)-.22*sstep(.74,.77,s)+.78*sstep(.27,1,s)*0+.0;
  L4.bedS=s=>9.72-(9.72-6.18)*(.76*s+.08*sstep(.27,.3,s)+.08*sstep(.52,.55,s)+.08*sstep(.74,.77,s));
  splat(L4.streamP,10,DS,(k,i)=>{SS[k]=i/(ns-1)});splat(L4.brookP,6,DB);
  const bowl=(h,x,v,o,shore)=>{const d=Math.hypot(x-o.x,v-o.v),q=d/lakeR(x,v,o);if(q>1.35)return h;const bed=o.L-o.d*smooth(clamp((1-q)/.7,0,1));return lerp(bed,Math.max(h,o.L+shore),sstep(1,1.35,q))};
  const HS=base(L4.S.x,L4.S.v)-.4,HR=base(L4.ruins.x,L4.ruins.v)+.3;L4.HS=HS;L4.HR=HR;
  for(let j=0;j<NV;j++)for(let i=0;i<NX;i++){const x=X0+i*ST,v=V0+j*ST,k=j*NX+i;let h=base(x,v);
    {const d=Math.hypot(x-L4.S.x,v-L4.S.v);h=lerp(h,HS,smooth(1-(d-7)/6))}
    {const d=Math.hypot(x-L4.ruins.x,v-L4.ruins.v);h=lerp(h,HR,smooth(1-(d-8)/7))}
    if(DP[k]<4)h=lerp(h,PH[k],smooth(1-(DP[k]-1.1)/2.4)*sstep(1,8,v));
    if(DS[k]<9){const b=L4.bedS(SS[k]),w=.85;h=lerp(h,b,smooth(1-(DS[k]-w)/(2.6+Math.max(0,h-b-1)*1.3)))}
    if(DB[k]<5)h=lerp(h,22.22,smooth(1-(DB[k]-.7)/1.6)*sstep(104.2,105.6,v));
    h=bowl(h,x,v,L4.lake,.3);h=bowl(h,x,v,L4.pool,.25);h=bowl(h,x,v,L4.tarn,.2);
    {const d=Math.hypot(x-45.5,v-29);h+=2.05*smooth(1-d/3.6)}       // the island in the lake
    HG[k]=h}
}
function grid4(A,x,v){const {X0,V0,ST,NX,NV}=L4;let gx=clamp((x-X0)/ST,0,NX-1.001),gv=clamp((v-V0)/ST,0,NV-1.001);const i=gx|0,j=gv|0,fx=gx-i,fv=gv-j,k=j*NX+i;
  return(A[k]*(1-fx)+A[k+1]*fx)*(1-fv)+(A[k+NX]*(1-fx)+A[k+NX+1]*fx)*fv}
function hf(x,z){return L4.HG?grid4(L4.HG,x,G4-z):7.2}
const hv=(x,v)=>grid4(L4.HG,x,v);
// water: how high the surface stands at a spot (or -99 where there is none)
function water4(x,v){for(const o of[L4.lake,L4.pool,L4.tarn]){const d=Math.hypot(x-o.x,v-o.v);if(d<lakeR(x,v,o)*1.02)return o.L}
  if(grid4(L4.DS,x,v)<3.6){const s=grid4(L4.SS,x,v);return L4.bedS(s)+.27}if(grid4(L4.DB,x,v)<1.4&&v>105.3)return 22.5;return -99}
// outside these lines Pip may not go (the cliffs do the stopping; this is the backstop)
const out4=(x,v)=>x<-71.2||x>71.2||v>146.4||(v<.45&&Math.abs(x)>2.55);
