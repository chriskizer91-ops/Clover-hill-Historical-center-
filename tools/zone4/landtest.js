// quick look at the land: node work4/landtest.js -> work4/tmp/land.json (heights + masks) for a python picture
const fs=require('fs');global.window=global;const THREE=require('/home/claude/clover/test/three.min.js');
const PI=Math.PI,GATES=[0,0,-271],lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),smooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const vnoise=(x,z)=>{const h=(i,j)=>{const s=Math.sin(i*127.1+j*311.7)*43758.5453;return s-Math.floor(s)},xi=Math.floor(x),zi=Math.floor(z),fx=x-xi,fz=z-zi,u=fx*fx*(3-2*fx),v=fz*fz*(3-2*fz);return(h(xi,zi)*(1-u)+h(xi+1,zi)*u)*(1-v)+(h(xi,zi+1)*(1-u)+h(xi+1,zi+1)*u)*v};
eval(fs.readFileSync(__dirname+'/src/10_land.js','utf8')+';global.L4=L4;global.land4=land4;global.hv=hv;global.water4=water4');
const curveOf=(pl,sp)=>{const c=new THREE.CatmullRomCurve3(pl.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal');return c.getSpacedPoints(Math.ceil(c.getLength()/sp))};
const t=Date.now();land4(curveOf);console.log('land ms',Date.now()-t,'HS',L4.HS.toFixed(2),'HR',L4.HR.toFixed(2));
let mn=1e9,mx=-1e9;for(const h of L4.HG){mn=Math.min(mn,h);mx=Math.max(mx,h)}console.log('min',mn.toFixed(2),'max',mx.toFixed(2));
const W=[];for(let j=0;j<L4.NV;j++)for(let i=0;i<L4.NX;i++)W.push(water4(L4.X0+i*.5,L4.V0+j*.5)>hv(L4.X0+i*.5,L4.V0+j*.5)?1:0);
fs.writeFileSync(__dirname+'/tmp/land.json',JSON.stringify({NX:L4.NX,NV:L4.NV,H:Array.from(L4.HG).map(h=>+h.toFixed(2)),W,DP:Array.from(L4.DP).map(d=>+d.toFixed(1)),D2:Array.from(L4.D2).map(d=>+d.toFixed(1))}));
for(const [n,x,v] of[['gate',0,1],['bridge',4,50.6],['summit',10,116],['lake',42,27],['pool',-46,99.6],['tarn',-48,126.5],['ruins',50,62],['crag',57,121.5],['outcrop',-50,17],['forest',-40,75],['lip',-46,105.6],['belowlip',-46,102]])console.log(n,hv(x,v).toFixed(2),'water',water4(x,v).toFixed(2));
