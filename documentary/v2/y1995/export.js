// Takes the layout of Region 2 out of the game, once:  node export.js  ->  data/valley.json
// (which sector is what kind of ground, where every grid corner lies, how high, trees, plants, torches, crystals)
const {open}=require('../../film/rig'),fs=require('fs'),path=require('path');
(async()=>{const g=await open({w:320,h:240,log:console.log});
  const r=await g.ev(()=>{const D=__clover.dbg,z=__clover.z2(),V=__clover.V2,N=V.N,o={X0:V.X0,Z0:V.Z0,cs:V.cs,N,F:V.F,WL:V.WL,TT:z.TT,VX:z.VX,VZ:z.VZ,AT:z.AT,OR:Array.from(z.OR)};
    o.hv={};for(let t=0;t<14;t++){const a=[];for(let j=0;j<=N;j++)for(let i=0;i<=N;i++){let h=null;try{h=z.hv(t,i,j)}catch(e){}a.push(h)}o.hv[t]=a}
    o.lights=D.LIGHTS2;o.chunks=D.CH2.map(c=>{const q={hi:{}};for(const k in c.hi){const b=c.hi[k];q.hi[k]={p:b.p,u:b.u,c:b.c,ix:b.ix}}for(const k of['lo','lop','lot','sh'])if(c[k])q[k]={p:c[k].p,u:c[k].u,c:c[k].c,ix:c[k].ix};return q});
    o.solids=D.solids.filter(s=>s.t!=='h').map(s=>{const q={};for(const k in s)if(typeof s[k]!=='function')q[k]=s[k];return q});
    o.en=D.EN.map(e=>{const q={};for(const k in e)if(typeof e[k]==='number')q[k]=e[k];return q});
    return JSON.stringify(o)});
  fs.mkdirSync(path.join(__dirname,'data'),{recursive:true});fs.writeFileSync(path.join(__dirname,'data','valley.json'),r);console.log(r.length);
  await g.close()})().catch(e=>{console.error(e);process.exit(1)});
