// zones 3 and 4 must be exactly what they were, 50 further along: compare solids, coins, enemies, tips with the old build
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const out={};
for(const f of ['base.html','index.html']){const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000}).catch(e=>errs.push('timeout'));
 out[f]=await pg.evaluate(()=>{const i=window.__clover.info();return JSON.stringify({solids:i.solids.map(s=>({...s,fn:undefined,wall:undefined})),coins:i.coins,en:i.en,call:i.call,zt:i.zoneTris,fox:i.fox})});if(errs.length)console.log(f,errs.join('\n'));await pg.close()}
const A=JSON.parse(out['base.html']),B=JSON.parse(out['index.html']),ZO=-50,r=v=>Math.round(v*1e4)/1e4;
const zOld=-111;   // old start of zone 3
const sh=(o,keys)=>{const c={...o};for(const k of keys)if(c[k]!==undefined)c[k]=r(c[k]+ZO);return c};
const cmp=(name,a,b)=>{const sa=JSON.stringify(a),sb=JSON.stringify(b);console.log(name,a.length,b.length,sa===sb?'IDENTICAL after shift':'DIFFERENT');if(sa!==sb)for(let i=0;i<Math.max(a.length,b.length);i++)if(JSON.stringify(a[i])!==JSON.stringify(b[i])){console.log('  first diff',i,JSON.stringify(a[i]),JSON.stringify(b[i]));break}};
const rr=o=>JSON.parse(JSON.stringify(o,(k,v)=>typeof v==='number'?r(v):v));
// solids: old ones whose z range lies in zones 3/4 (z1 <= -111)
const oldS=A.solids.filter(s=>(s.t==='cyl'?s.z:s.z1)<=zOld+.71&&(s.t==='cyl'?s.z:s.z0)<zOld-.71||(s.t==='h')).map(s=>sh(s,['z','z0','z1']));
const newS=B.solids.filter(s=>(s.t==='cyl'?s.z:s.z1)<=zOld+ZO+.71&&(s.t==='cyl'?s.z:s.z0)<zOld+ZO-.71||(s.t==='h'&&s.x0===-40));
cmp('solids z3+z4',rr(oldS),rr(newS));
cmp('coins z3+z4',rr(A.coins.filter(c=>c[2]<zOld).map(c=>[c[0],c[1],c[2]+ZO])),rr(B.coins.filter(c=>c[2]<zOld+ZO)));
cmp('enemies z3+z4',rr(A.en.filter(e=>e[0].z<zOld).map(e=>e.map(p=>({x:p.x,z:p.z+ZO})))),rr(B.en.filter(e=>e[0].z<zOld+ZO)));
cmp('tips z3+z4',rr(A.call.filter(c=>c[1]<zOld-1).map(c=>[c[0],c[1]+ZO,c[2]])),rr(B.call.filter(c=>c[1]<zOld+ZO-1)));
cmp('zone 1 coins',rr(A.coins.filter(c=>c[2]>-61)),rr(B.coins.filter(c=>c[2]>-61)));
cmp('zone 1 solids',rr(A.solids.filter(s=>(s.t==='cyl'?s.z:s.z0)>-62&&s.t!=='h')),rr(B.solids.filter(s=>(s.t==='cyl'?s.z:s.z0)>-62&&s.t!=='h')));
console.log('zone tris old',A.zt,'new',B.zt,'fox',A.fox,B.fox);
console.log('totals: coins',A.coins.length,'->',B.coins.length,' enemies',A.en.length,'->',B.en.length,' zone2 coins',B.coins.filter(c=>c[2]<-61&&c[2]>zOld+ZO).length,' zone2 enemies',B.en.filter(e=>e[0].z<-61&&e[0].z>zOld+ZO).length);
await b.close()})();
