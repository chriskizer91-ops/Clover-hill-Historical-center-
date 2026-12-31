// Takes the hilltop out of the game once: the height grid, where every tree, clump of grass, rock, fern, bush and flower stands,
// every built thing (windmill, ruins, bridge, logs, water) and Pip's fur mask.   node export_valley.js  ->  data/valley.json + data/valley.bin
const {open}=require('../../film/rig'),fs=require('fs'),path=require('path');
(async()=>{const out=path.join(__dirname,'data');fs.mkdirSync(out,{recursive:true});const g=await open({w:320,h:240,log:console.log});
  const r=await g.ev(()=>{const C=__clover,D=C.dbg,T=D.THREE,Z4=D.Z4,L4=D.L4,meta={},chunks=[];let off=0;
    const put=(n,a,shape)=>{if(a instanceof Array)a=Float32Array.from(a);const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength),pad=(4-u.length%4)%4;meta[n]={type:a.constructor.name.replace('Array','').toLowerCase(),offset:off,length:a.length,shape};chunks.push(u,new Uint8Array(pad));off+=u.length+pad};
    const geo=(n,G)=>{const a=G.attributes;for(const [k,q] of Object.entries(a)){if(q.isInstancedBufferAttribute)continue;put(n+'.'+k,Float32Array.from(q.array.subarray(0,q.count*q.itemSize),v=>q.normalized&&q.array instanceof Uint8Array?v/255:v),[q.count,q.itemSize])}if(G.index)put(n+'.tri',Uint32Array.from(G.index.array),[G.index.count/3,3])};
    const matName=m=>{const im=m.map&&m.map.image;let nm='';for(const k in D.IMG)if(D.IMG[k]===im)nm=k;if(!nm&&im&&im.src)nm=im.src.split('/').pop();return{type:m.type,map:nm,color:m.color?m.color.toArray():null,alphaTest:m.alphaTest,transparent:m.transparent,key:m.customProgramCacheKey?String(m.customProgramCacheKey()).slice(0,40):'',defs:m.defines||null}};
    meta.L4={X0:L4.X0,V0:L4.V0,ST:L4.ST,NX:L4.NX,NV:L4.NV,lake:L4.lake,pool:L4.pool,tarn:L4.tarn,S:L4.S,ruins:L4.ruins,crag:L4.crag,out:L4.out,HS:L4.HS,HR:L4.HR,G4:-271};
    for(const k of['HG','DP','DS','SS','D2','DB'])put('L4.'+k,L4[k],[L4.NV,L4.NX]);
    for(const k of['pathP','streamP','brookP'])put('L4.'+k,L4[k].flatMap(p=>[p.x,p.y]),[L4[k].length,2]);L4.sideP.forEach((s,i)=>put('L4.side'+i,s.flatMap(p=>[p.x,p.y]),[s.length,2]));
    // the ground's own colours and which painting goes where
    const NX=L4.NX,NV=L4.NV,COL=new Float32Array(NX*NV*3),SPL=new Float32Array(NX*NV*3);
    for(const ch of Z4.chunks){const a=ch.a.geometry.attributes,p=a.position.array;for(let i=0;i<a.position.count;i++){const x=p[i*3],v=-271-p[i*3+2],ix=Math.round((x-L4.X0)/L4.ST),iv=Math.round((v-L4.V0)/L4.ST),k=(iv*NX+ix)*3;for(let c=0;c<3;c++){COL[k+c]=a.color.array[i*3+c];SPL[k+c]=a.sp.array[i*3+c]}}}
    put('ground.col',COL,[NV,NX,3]);put('ground.spl',SPL,[NV,NX,3]);
    // everything that is one model standing in many places
    meta.scat=Z4.cls.map((c,i)=>{const n=c.it.length,q={n,type:c.type,imp:!!c.imp,cy:c.cy,r:c.r,h:c.h,lods:(c.lods||[]).map(l=>({d:l.d,geo:l.geo.length,mats:l.mat.map(matName)}))};
      put('scat'+i+'.it',c.it.flatMap(t=>[t[0],t[1],t[2],t[3],t[4],t[5]||0,t[6],t[7]||0,t[9]!=null?t[9]:-1]),[n,9]);if(c.M)put('scat'+i+'.M',c.M,[n,16]);if(c.col)put('scat'+i+'.col',c.it.flatMap(t=>t[8]),[n,3]);
      if(c.lods&&c.lods[0])c.lods[0].geo.forEach((G,k)=>geo('scat'+i+'.g'+k,G));return q});
    // grass
    {let n=0;for(const c of Z4.cells)n+=c.n;const M=new Float32Array(n*16),K=new Float32Array(n*3);let o=0;for(const c of Z4.cells){M.set(c.ms[0].instanceMatrix.array.subarray(0,c.n*16),o*16);K.set(c.ms[0].instanceColor.array.subarray(0,c.n*3),o*3);o+=c.n}put('grass.M',M,[n,16]);put('grass.col',K,[n,3]);geo('tuft',Z4.cells[0].ms[0].geometry);meta.blades=Z4.blades}
    // all built things
    meta.set=[];const seen=new Set(Z4.chunks.flatMap(c=>[c.a,c.b,c.s]));D.Z[3].updateMatrixWorld(true);
    D.Z[3].traverse(o=>{if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||seen.has(o)||o.userData.lod)return;if(o.geometry.isInstancedBufferGeometry)return;const i=meta.set.length;meta.set.push({mw:o.matrixWorld.elements.slice(),mat:matName(Array.isArray(o.material)?o.material[0]:o.material),n:o.geometry.attributes.position.count,geoType:o.geometry.type,par:o.geometry.parameters||null,visible:o.visible,water:o.userData.water||0,sails:!!(o.parent&&o.parent.position.z>3.4&&o.parent.position.z<3.5),lake:o===Z4.lake,fall:o===Z4.fall,apron:o===Z4.apron});geo('set'+i,o.geometry)});
    put('impdim',Z4.imp.dim.flatMap(v=>[v.x,v.y,v.z,v.w]),[4,4]);
    // Pip's furry parts: how long the fur is at every corner
    {const sm=[];D.FOX[3].root.traverse(o=>{if(o.isSkinnedMesh&&o.geometry.attributes.fur)sm.push(o)});const a=sm[0].geometry.attributes,n=a.position.count;put('fur.pos',Float32Array.from(a.position.array),[n,3]);put('fur.nrm',Float32Array.from(a.normal.array),[n,3]);put('fur.len',Float32Array.from(a.fur.array,v=>v/255),[n]);put('fur.col',Float32Array.from(a.color.array,v=>v/255),[n,3]);put('fur.bone',Uint8Array.from(a.skinIndex.array),[n,4]);const w=Float32Array.from(a.skinWeight.array,v=>v/255);put('fur.weight',w,[n,4]);put('fur.tri',Uint32Array.from(sm[0].geometry.index.array),[sm[0].geometry.index.count/3,3])}
    meta.pipbones=null;
    let tot=0;for(const c of chunks)tot+=c.length;const all=new Uint8Array(tot);let q=0;for(const c of chunks){all.set(c,q);q+=c.length}window.__ALL=all;return{meta,tot}});
  const fd=fs.openSync(path.join(out,'valley.bin'),'w');for(let o=0;o<r.tot;o+=6e6){const s=await g.ev(o=>{const a=window.__ALL.subarray(o,o+6e6);let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode.apply(null,a.subarray(i,i+32768));return btoa(s)},o);fs.writeSync(fd,Buffer.from(s,'base64'))}fs.closeSync(fd);
  fs.writeFileSync(path.join(out,'valley.json'),JSON.stringify(r.meta));
  console.log(r.tot,'bytes; blades',r.meta.blades);console.log(r.meta.scat.map((s,i)=>i+': n='+s.n+' type='+s.type+' '+s.lods.map(l=>l.mats.map(m=>m.map).join('+')).join('|')).join('\n'));console.log(r.meta.set.map((s,i)=>i+': '+s.n+' '+s.geoType+' '+s.mat.type+' '+s.mat.map+' '+(s.water?'water':'')+(s.sails?' sails':'')+(s.apron?' apron':'')+' at '+s.mw.slice(12,15).map(v=>v.toFixed(1))).join('\n'));await g.close()})().catch(e=>{console.error(e);process.exit(1)});
