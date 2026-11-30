// zone 4 must be exactly what it was, 46.5 further along; zones 1 and 2 must be untouched: compare solids, coins, enemies, tips with the previous build
const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const out={};
for(const f of ['v5.html','index.html']){const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8765/'+f);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000}).catch(e=>errs.push('timeout'));
 out[f]=await pg.evaluate(()=>{const C=window.__clover,i=C.info();return JSON.stringify({solids:i.solids.map(s=>({...s,fn:undefined,wall:undefined,p:undefined})),coins:i.coins,en:i.en,call:i.call,zt:i.zoneTris,fox:i.fox,hide:C.HIDE_SPOTS,gates:C.GATES,hf:[[0,-215],[4.5,-212],[-12,-199],[10,-189],[0,-176],[30,-240]].map(([x,z])=>{const zz=z+(C.ZO4!==undefined?C.ZO4:C.ZO);const s=i.solids.find(s=>s.t==='h'&&s.x0===-40);return +s.fn(x,zz).toFixed(4)})})});if(errs.length)console.log(f,errs.join('\n'));await pg.close()}
const A=JSON.parse(out['v5.html']),B=JSON.parse(out['index.html']),D=-46.5,r=v=>Math.round(v*1e4)/1e4;
const g4a=A.gates[2],g4b=B.gates[2];
const rr=o=>JSON.parse(JSON.stringify(o,(k,v)=>typeof v==='number'?r(v):v));
const sh=(o,keys)=>{const c={...o};for(const k of keys)if(c[k]!==undefined)c[k]=r(c[k]+D);return c};
const cmp=(name,a,b)=>{const sa=JSON.stringify(a),sb=JSON.stringify(b);console.log((sa===sb?'IDENTICAL  ':'DIFFERENT  ')+name+' ('+a.length+' / '+b.length+')');if(sa!==sb)for(let i=0;i<Math.max(a.length,b.length);i++)if(JSON.stringify(a[i])!==JSON.stringify(b[i])){console.log('    first difference at',i,JSON.stringify(a[i]),JSON.stringify(b[i]));break}};
const zc=s=>s.t==='cyl'?s.z:(s.z0+s.z1)/2;
cmp('zone 4 solids (shifted 46.5)',rr(A.solids.filter(s=>zc(s)<g4a-.8||(s.t==='h'&&s.x0===-40)).map(s=>sh(s,['z','z0','z1']))),rr(B.solids.filter(s=>zc(s)<g4b-.8||(s.t==='h'&&s.x0===-40))));
cmp('zone 4 ground heights at 6 spots',A.hf,B.hf);
cmp('zone 4 coins (shifted)',rr(A.coins.filter(c=>c[2]<g4a).map(c=>[c[0],c[1],c[2]+D])),rr(B.coins.filter(c=>c[2]<g4b)));
cmp('zone 4 tips (shifted)',rr(A.call.filter(c=>c[1]<g4a-1).map(c=>[c[0],c[1]+D,c[2]])),rr(B.call.filter(c=>c[1]<g4b-1)));
cmp('old zone 3 coins kept (pillars, mushrooms, terrace; shifted)',rr(A.coins.filter(c=>c[2]<A.gates[1]&&c[2]>g4a).map(c=>[c[0],c[1],c[2]+D]).sort()),rr(B.coins.filter(c=>c[2]<B.gates[1]&&c[2]>g4b).filter(c=>A.coins.some(a=>Math.abs(a[0]-c[0])<1e-6&&Math.abs(a[1]-c[1])<1e-6&&Math.abs(a[2]+D-c[2])<1e-6)).sort()));
cmp('old zone 3 tips kept (shifted)',rr(A.call.filter(c=>c[1]<A.gates[1]-1&&c[1]>g4a+1).map(c=>[c[0],c[1]+D,c[2]])),rr(B.call.filter(c=>c[1]<B.gates[1]-1&&c[1]>g4b+1).filter(c=>A.call.some(a=>Math.abs(a[0]-c[0])<1e-6&&Math.abs(a[1]+D-c[1])<1e-6))));
cmp('zone 1 coins',rr(A.coins.filter(c=>c[2]>-61)),rr(B.coins.filter(c=>c[2]>-61)));
cmp('zone 1 solids',rr(A.solids.filter(s=>zc(s)>-61.8&&s.t!=='h')),rr(B.solids.filter(s=>zc(s)>-61.8&&s.t!=='h')));
cmp('zone 1 + 2 enemies',rr(A.en.filter(e=>e[0].z>A.gates[1])),rr(B.en.filter(e=>e[0].z>B.gates[1])));
cmp('zone 2 coins',rr(A.coins.filter(c=>c[2]<-61&&c[2]>A.gates[1])),rr(B.coins.filter(c=>c[2]<-61&&c[2]>B.gates[1])));
cmp('zone 2 solids',rr(A.solids.filter(s=>zc(s)<-61.8&&zc(s)>A.gates[1]-.8&&s.t!=='h')),rr(B.solids.filter(s=>zc(s)<-61.8&&zc(s)>B.gates[1]-.8&&s.t!=='h'&&s.t!=='poly')));
cmp('zone 1 + 2 tips',rr(A.call.filter(c=>c[1]>A.gates[1])),rr(B.call.filter(c=>c[1]>B.gates[1])));
cmp('zone 2 hide spots (first 12)',rr(A.hide),rr(B.hide.slice(0,12)));
console.log('zone triangles  old',A.zt,' new',B.zt,' | Pip models old',A.fox,'new',B.fox);
console.log('totals: coins',A.coins.length,'->',B.coins.length,'(zone 3:',B.coins.filter(c=>c[2]<B.gates[1]&&c[2]>g4b).length+')',' Thornbugs',A.en.length,'->',B.en.length,'(zone 3:',B.en.filter(e=>e[0].z<B.gates[1]&&e[0].z>g4b).length+')',' hide spots',A.hide.length,'->',B.hide.length);
await b.close()})();
