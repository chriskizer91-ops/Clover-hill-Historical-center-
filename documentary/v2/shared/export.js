// Takes the shared actors and paintings out of the game, so that every engine works from the same things:
//   node export.js            ->  data/actors.json + data/actors.bin, data/tex/*.png
// actors.json says where each list lies in actors.bin: {name:{type,offset,length,shape}}. All little-endian.
const {open}=require('../../film/rig'),fs=require('fs'),path=require('path');
(async()=>{const out=path.join(__dirname,'data');fs.mkdirSync(path.join(out,'tex'),{recursive:true});
  const g=await open({w:320,h:240,log:console.log});
  // paintings, cut out and cropped the way the game uses them
  const names=await g.ev(()=>Object.keys(__clover.dbg.IMG));
  for(const n of names){const d=await g.ev(n=>{try{return __clover.dbg.IMG[n].toDataURL('image/png')}catch(e){return ''}},n);if(d.length>200)fs.writeFileSync(path.join(out,'tex',n+'.png'),Buffer.from(d.split(',')[1],'base64'))}
  console.log(names.length,'paintings');
  const r=await g.ev(()=>{const C=__clover,D=C.dbg,T=D.THREE,L={},meta={},chunks=[];let off=0;
    const put=(n,a,shape)=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength),pad=(4-u.length%4)%4;meta[n]={type:a.constructor.name.replace('Array','').toLowerCase(),offset:off,length:a.length,shape};chunks.push(u,new Uint8Array(pad));off+=u.length+pad};
    const skinned=(root)=>{const m=[];root.traverse(o=>{if(o.isSkinnedMesh)m.push(o)});return m};
    const NAMES='root hips spine chest head earL earR armL handL armR handR legL shinL footL legR shinR footR tail0 tail1 tail2 tail3 tail4 scarf bag'.split(' ');
    // Pip: the smooth 30,000 triangle body (one skin, pictures pip4_*.jpg) and the faceted one (colour per corner, linear light)
    const dump=(pre,mesh)=>{const a=mesh.geometry.attributes,n=a.position.count,f=x=>x instanceof Float32Array?x:Float32Array.from(x);
      put(pre+'_pos',f(a.position.array),[n,3]);if(a.normal)put(pre+'_nrm',f(a.normal.array),[n,3]);if(a.uv)put(pre+'_uv',f(a.uv.array),[n,2]);if(a.color)put(pre+'_col',f(a.color.array),[n,3]);
      const si=Uint8Array.from(a.skinIndex.array),w=Float32Array.from(a.skinWeight.array,v=>v>1||a.skinWeight.normalized?v/255:v);for(let i=0;i<n;i++){let s=0;for(let k=0;k<4;k++)s+=w[i*4+k];for(let k=0;k<4;k++)w[i*4+k]/=s||1}
      put(pre+'_bone',si,[n,4]);put(pre+'_weight',w,[n,4]);const ix=mesh.geometry.index?Uint32Array.from(mesh.geometry.index.array):Uint32Array.from({length:n},(_,i)=>i);put(pre+'_tri',ix,[ix.length/3,3]);
      if(mesh.geometry.groups.length)meta[pre+'_groups']=mesh.geometry.groups.map(q=>[q.start/3,q.count/3,q.materialIndex])};
    const F4=skinned(D.FOX[3].root)[0],F3=skinned(D.FOX[2].root)[0];dump('pip',F4);dump('pipfacet',F3);
    meta.pip_bones=F4.skeleton.bones.map((b,i)=>({name:NAMES[i],parent:F4.skeleton.bones.indexOf(b.parent)}));
    // rest pose, inverse; and movements: for every moment one 3x4 matrix (row by row) per bone that takes a corner from rest to pose, Pip at 0,0,0 looking at +z
    const P=C.P,rel=(fox,mesh)=>{const o=new Float32Array(24*12),inv=new T.Matrix4(),m=new T.Matrix4(),R=fox.root;R.updateMatrixWorld(true);inv.copy(mesh.matrixWorld).invert();
      mesh.skeleton.bones.forEach((b,i)=>{m.copy(inv).multiply(b.matrixWorld).multiply(mesh.skeleton.boneInverses[i]).multiply(mesh.bindMatrix);const e=m.elements;for(let r=0;r<3;r++)for(let c=0;c<4;c++)o[i*12+r*4+c]=e[c*4+r]});return o};
    D.setZone(3);C.setStyle(3);const spd=6.4;
    const film=(n,set)=>{const a=new Float32Array(n*24*12);for(let k=0;k<n;k++){set(k);C.tick(0);a.set(rel(D.FOX[3],F4),k*288)}return a};
    const gz=-300,gy=D.groundAt(2,gz,60,0)[0];const still=()=>{P.x=2;P.z=gz;P.y=gy;P.vy=0;P.ground=true;P.f=0;P.knock=0;P.inv=0};
    // stand: 8 seconds at 30 a second
    still();P.vx=P.vz=0;for(let i=0;i<60;i++){still();P.vx=P.vz=0;C.tick(1/30)}
    {const n=240,a=new Float32Array(n*288);for(let k=0;k<n;k++){still();P.vx=P.vz=0;C.tick(1/30);a.set(rel(D.FOX[3],F4),k*288)}put('pip_stand',a,[n,24,3,4])}
    // run: one whole stride in 48 steps. One stride covers 2.793 units (P.anim*2.25 = 2 pi)
    {const n=48,a=new Float32Array(n*288),A=D.FOX[3];P.vz=spd;for(let i=0;i<40;i++){still();P.vx=0;P.vz=spd;P.anim=0;C.tick(1/30)}
      for(let k=0;k<n;k++){still();P.vx=0;P.vz=spd;P.anim=(k/n)*2*Math.PI/2.25;P.vx=0;P.vz=spd;A.anim();a.set(rel(A,F4),k*288)}put('pip_run',a,[n,24,3,4]);meta.pip_stride=2*Math.PI/2.25;meta.pip_speed=spd}
    // jump, held in the air
    {const A=D.FOX[3];for(let i=0;i<40;i++){still();P.vx=P.vz=0;P.ground=false;P.y=gy+1.5;P.vy=0;C.tick(1/60);P.ground=false}P.ground=false;A.anim();put('pip_jump',rel(A,F4),[1,24,3,4])}
    // the Thornbug: sculpted model, faceted model, and one trot in 32 steps. The game shows it 1.2 times as large
    const e=D.EN.find(e=>e.m&&e.m.kind===3),e2=D.EN.find(e=>e.m&&e.m.kind===2),B4=e.m.body,B3=e2.m.body;dump('bug',B4);dump('bugfacet',B3);meta.bug_scale=1.2;
    const BN='root body head pinL pinR legFL shinFL legFR shinFR legBL shinBL legBR shinBR'.split(' ');meta.bug_bones=B4.skeleton.bones.map((b,i)=>({name:BN[i],parent:B4.skeleton.bones.indexOf(b.parent)}));
    {const n=32,nb=13,a=new Float32Array(n*nb*12),m=new T.Matrix4(),inv=new T.Matrix4();const keep=[e.t,e.alive];for(let k=0;k<n;k++){e.t=k/n/2.4;C.tick(0);e.m.root.updateMatrixWorld(true);inv.copy(B4.matrixWorld).invert();
        B4.skeleton.bones.forEach((b,i)=>{m.copy(inv).multiply(b.matrixWorld).multiply(B4.skeleton.boneInverses[i]).multiply(B4.bindMatrix);const q=m.elements;for(let r=0;r<3;r++)for(let c=0;c<4;c++)a[(k*nb+i)*12+r*4+c]=q[c*4+r]})}put('bug_walk',a,[n,nb,3,4]);meta.bug_walk_per_second=2.4;meta.bug_speed=1.6}
    let tot=0;for(const c of chunks)tot+=c.length;const all=new Uint8Array(tot);let q=0;for(const c of chunks){all.set(c,q);q+=c.length}let s='';for(let i=0;i<all.length;i+=32768)s+=String.fromCharCode.apply(null,all.subarray(i,i+32768));
    return{meta,data:btoa(s)}});
  fs.writeFileSync(path.join(out,'actors.json'),JSON.stringify(r.meta));fs.writeFileSync(path.join(out,'actors.bin'),Buffer.from(r.data,'base64'));
  console.log(Object.entries(r.meta).filter(([k,v])=>v&&v.shape).map(([k,v])=>k+' '+v.type+' '+v.shape.join('x')).join('\n'));await g.close()})().catch(e=>{console.error(e);process.exit(1)});
