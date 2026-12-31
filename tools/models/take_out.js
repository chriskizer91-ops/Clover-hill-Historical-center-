// Takes the 3D models out of the running game, just as the game builds them:   node take_out.js folder
//   -> folder/parts.json + parts.bin (corners, colours, skeletons) and the small pictures the game paints for itself
const {open}=require('../../documentary/film/rig'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2]||path.join(__dirname,'data');fs.mkdirSync(out,{recursive:true});const g=await open({w:320,h:240,log:console.log});
  const r=await g.ev(()=>{const C=__clover,D=C.dbg,T=D.THREE,meta={},chunks=[],pics={};let off=0;
    const put=(n,a,shape)=>{if(Array.isArray(a))a=Float32Array.from(a);const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength),pad=(4-u.length%4)%4;meta[n]={type:a.constructor.name.replace('Array','').toLowerCase(),offset:off,length:a.length,shape};chunks.push(u.slice(),new Uint8Array(pad));off+=u.length+pad};
    const geo=(n,G)=>{for(const [k,q] of Object.entries(G.attributes)){if(q.isInstancedBufferAttribute)continue;put(n+'.'+k,k==='skinIndex'?Uint8Array.from(q.array):Float32Array.from(q.array,v=>q.normalized&&q.array instanceof Uint8Array?v/255:v),[q.count,q.itemSize])}
      if(G.index)put(n+'.tri',Uint32Array.from(G.index.array),[G.index.count/3,3]);if(G.groups.length)meta[n+'.groups']=G.groups.map(q=>[q.start/3,q.count/3,q.materialIndex])};
    const pic=(n,c)=>{pics[n]=c.toDataURL('image/png')};
    const skin=root=>{const m=[];root.traverse(o=>{if(o.isSkinnedMesh)m.push(o)});return m[0]};
    // where every bone sits when nothing is bent
    const bones=(n,m)=>{const B=m.skeleton.bones;put(n+'.rest',B.flatMap((b,i)=>{const e=new T.Matrix4().copy(m.skeleton.boneInverses[i]).invert().elements;return[e[12],e[13],e[14]]}),[B.length,3]);meta[n+'.parent']=B.map(b=>B.indexOf(b.parent))};
    // Pip, three times
    const F4=skin(D.FOX[3].root),F3=skin(D.FOX[2].root);geo('pip',F4.geometry);bones('pip',F4);geo('pipfacet',F3.geometry);
    const eyes=C.FACE3.mesh,mouth=eyes.parent.children.find(o=>o.isMesh&&o!==eyes&&!o.isSkinnedMesh);geo('pipeyes',eyes.geometry);geo('pipmouth',mouth.geometry);pic('pip_eyes',C.FACE3.tex.image);pic('pip_mouth',mouth.material.map.image);
    for(const k of['g_fur','g_scarf','g_boot'])pic(k,D.IMG[k]);
    for(const p of['idle','runA','runB','jump'])geo('pipblock_'+p,D.FOX[1].fr[p].M.g);meta.pipblock_size=D.FOX[1].fr.idle.M.s;meta.pipblocks=D.FOX[1].vox;
    // the Thornbug, three times (the game shows it 1.2 times as large)
    const B=D.BUG;meta.bug_scale=B.k;const e4=D.EN.find(e=>e.m&&e.m.kind===3),e3=D.EN.find(e=>e.m&&e.m.kind===2);geo('bug',e4.m.body.geometry);bones('bug',e4.m.body);geo('bugfacet',e3.m.body.geometry);geo('bugeyes',B.t3.eg);pic('bug_eyes',B.t3.face);
    for(const p of['walkA','walkB']){const v=B.vox[p];put('bugblock_'+p,v.surf.flat(),[v.surf.length,9]);meta.bugblock_size=v.s;meta.bugblocks=v.vox}
    // the windmill: every piece where it stands inside the mill; the sails apart, because they turn
    const W=D.Z4.mill;W.updateMatrixWorld(true);meta.mill=[];const inv=new T.Matrix4().copy(W.matrixWorld).invert();
    W.traverse(o=>{if(!o.isMesh)return;const sails=o.parent!==W,i=meta.mill.length,M=new T.Matrix4();if(sails)M.identity();else M.copy(inv).multiply(o.matrixWorld);meta.mill.push({sails,m:M.elements.slice(),two:o.material.side===T.DoubleSide,hub:sails?o.parent.position.toArray():null});geo('mill'+i,o.geometry)});
    let tot=0;for(const c of chunks)tot+=c.length;const all=new Uint8Array(tot);let q=0;for(const c of chunks){all.set(c,q);q+=c.length}window.__ALL=all;return{meta,tot,pics}});
  const fd=fs.openSync(path.join(out,'parts.bin'),'w');for(let o=0;o<r.tot;o+=6e6){const s=await g.ev(o=>{const a=window.__ALL.subarray(o,o+6e6);let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode.apply(null,a.subarray(i,i+32768));return btoa(s)},o);fs.writeSync(fd,Buffer.from(s,'base64'))}fs.closeSync(fd);
  fs.writeFileSync(path.join(out,'parts.json'),JSON.stringify(r.meta));for(const [n,d] of Object.entries(r.pics))fs.writeFileSync(path.join(out,n+'.png'),Buffer.from(d.split(',')[1],'base64'));
  console.log(r.tot,'bytes');for(const [k,v] of Object.entries(r.meta))console.log(k,v&&v.shape?v.type+' '+v.shape.join('x'):JSON.stringify(v).slice(0,160));await g.close()})().catch(e=>{console.error(e);process.exit(1)});
