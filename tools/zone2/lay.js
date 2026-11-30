// layout prototype: prints the terrace map as text
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const vnoise=(x,z)=>{const h=(i,j)=>{const s=Math.sin(i*127.1+j*311.7)*43758.5453;return s-Math.floor(s)},xi=Math.floor(x),zi=Math.floor(z),fx=x-xi,fz=z-zi,u=fx*fx*(3-2*fx),v=fz*fz*(3-2*fz);return(h(xi,zi)*(1-u)+h(xi+1,zi)*u)*(1-v)+(h(xi,zi+1)*(1-u)+h(xi+1,zi+1)*u)*v};
const V2={X0:-50,Z0:-61,cs:2.5,N:40,F:-5,WL:-5.85};
const T={CLIFF:0,FLOOR:1,WATER:2,PORCH:3,RAMP:4,PASS:5,LEDGE:6,LOOK:7,CAVE:8,ALC:9,CRAG:10,ISLE:11,CHAN:12,UP:13};
function waterAt(x,z){
  const seg=(ax,az,bx,bz,w)=>{const dx=bx-ax,dz=bz-az,t=clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1);return Math.hypot(x-ax-dx*t,z-az-dz*t)<w};
  const ell=(cx,cz,rx,rz)=>((x-cx)/rx)**2+((z-cz)/rz)**2<1;
  return ell(-17.5,-146.5,7,6)||seg(-17.5,-146,-18.5,-136,3)||seg(-18.5,-136,-17.5,-126,2.9)||seg(-17.5,-126,-10,-117,3.3)||ell(0,-113.5,13,7.6)||seg(10,-113,19,-110.5,3.6)||ell(30,-108.5,11.6,10.2);
}
function terrOf(i,j){
  const x=V2.X0+(i+.5)*2.5,z=V2.Z0-(j+.5)*2.5,B=(a,b,c,d)=>i>=a&&i<=b&&j>=c&&j<=d;
  if(B(18,21,32,39))return T.PASS;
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
  if(j>=36)return T.CLIFF;
  const ell=(cx,cz,rx,rz)=>((x-cx)/rx)**2+((z-cz)/rz)**2<1;
  const u=Math.abs(x)/45.5,v=Math.abs(z+109.5)/43.5,w=(vnoise(x*.16+3,z*.16+1)-.5)*.95;
  if(Math.pow(u,5)+Math.pow(v,5)>1+w)return T.CLIFF;
  if(ell(42,-93.5,6.5,3.2)||ell(-23,-79,4.4,3.6)||ell(21,-149,4.5,5)||ell(-42,-121,5,3))return T.CLIFF;
  if(waterAt(x,z))return T.WATER;
  if(B(27,34,26,31)||B(29,34,25,25))return T.UP;
  return T.FLOOR;
}
const ch='#.~P/^=O@a%I-u';
for(let j=39;j>=0;j--){let s='';for(let i=0;i<40;i++)s+=ch[terrOf(i,j)];console.log(String(j).padStart(2),s,(V2.Z0-(j+.5)*2.5).toFixed(1))}
let s='   ';for(let i=0;i<40;i++)s+=(i%10);console.log(s);
const cnt={};for(let j=0;j<40;j++)for(let i=0;i<40;i++){const t=terrOf(i,j);cnt[t]=(cnt[t]||0)+1}console.log(cnt);
