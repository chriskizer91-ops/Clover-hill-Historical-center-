/* ---------------- Zone 2 Pip: a voxel model carved out of his own pictures ----------------
   Each pose (stand, run A, run B, jump) is a little 3D block model: start with a solid box of blocks, cut away every block that falls
   outside Pip's outline in his front, side and back pictures (and, more gently, the four in-between views), then colour each outer face
   from the picture that looks most squarely at it. Only the outside faces are drawn. The game swaps the four models like his flipbook. */
const VOX={ROWS:40};
function voxGrid(n,COLS,ROWS){   // a picture boiled down to one cell per block: how solid, and its average colour
  const c=IMG[n],w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,A=new Float32Array(COLS*ROWS),C=new Float32Array(COLS*ROWS*3),pv=h/ROWS;
  for(let y=0;y<h;y++){const r=Math.min(ROWS-1,Math.floor(y/pv));for(let x=0;x<w;x++){const cc=Math.min(COLS-1,Math.floor(x/pv)),k=(y*w+x)*4,a=d[k+3]/255,j=r*COLS+cc;A[j]+=a;C[j*3]+=d[k]*a;C[j*3+1]+=d[k+1]*a;C[j*3+2]+=d[k+2]*a}}
  const area=pv*pv;for(let j=0;j<COLS*ROWS;j++){const a=A[j];if(a>0){C[j*3]/=a;C[j*3+1]/=a;C[j*3+2]/=a}A[j]=a/area}
  return {A,C}}
function voxAxis(n,COLS,ROWS){   // where the middle of his head is in this picture (the turning axis)
  const g=VOX.g[n]||voxGrid(n,COLS,ROWS);let top=ROWS;for(let r=0;r<ROWS&&top===ROWS;r++)for(let c=0;c<COLS;c++)if(g.A[r*COLS+c]>.5){top=r;break}
  let lo=1e9,hi=-1;for(let r=top;r<Math.min(ROWS,top+Math.round(ROWS*.38));r++)for(let c=0;c<COLS;c++)if(g.A[r*COLS+c]>.5){lo=Math.min(lo,c);hi=Math.max(hi,c)}
  return (lo+hi+1)/2}
function voxModel(pose){
  const ROWS=VOX.ROWS,c0=IMG['player_front_idle'],pv=c0.height/ROWS,COLS=Math.ceil(c0.width/pv);
  VOX.g=VOX.g||{};const G=n=>VOX.g[n]||(VOX.g[n]=voxGrid(n,COLS,ROWS));
  VOX.axis=VOX.axis||{};DIRS.forEach(dd=>{if(VOX.axis[dd]==null)VOX.axis[dd]=voxAxis(`player_${dd}_idle`,COLS,ROWS)});
  // eight cameras round him: the five pictures, and three of them flipped for the other side (like the billboard does)
  const VIEWS=[[0,'front',0],[PI/4,'frontside',0],[PI/2,'side',0],[3*PI/4,'backside',0],[PI,'back',0],[-PI/4,'frontside',1],[-PI/2,'side',1],[-3*PI/4,'backside',1]].map(([a,dd,mir])=>({a,mir,g:G(`player_${dd}_${pose}`),ax:VOX.axis[dd],dx:Math.sin(a),dz:Math.cos(a)}));
  const NX=Math.ceil(COLS/2)+2,SX=NX*2,SY=ROWS,idx=(i,j,k)=>(j*SX+k)*SX+i,fill=new Uint8Array(SX*SX*SY);
  const at=(v,x,z,row,dil=0)=>{const u=x*Math.cos(v.a)-z*Math.sin(v.a),col=v.mir?v.ax-u:v.ax+u;let best=0;for(let o=-dil;o<=dil;o++){const c=Math.floor(col+o);if(c<0||c>=COLS)continue;best=Math.max(best,v.g.A[row*COLS+c])}return best};
  for(let j=0;j<SY;j++){const row=ROWS-1-j;for(let k=0;k<SX;k++)for(let i=0;i<SX;i++){const x=i-NX+.5,z=k-NX+.5;
    if(at(VIEWS[0],x,z,row)<.5||at(VIEWS[2],x,z,row)<.5||at(VIEWS[6],x,z,row)<.5)continue;   // front and both sides must agree
    let n=0;for(const q of[1,3,5,7])if(at(VIEWS[q],x,z,row,1)>=.5)n++;if(at(VIEWS[4],x,z,row,1)>=.5)n++;
    if(n>=4)fill[idx(i,j,k)]=1}}
  const F=(i,j,k)=>i>=0&&j>=0&&k>=0&&i<SX&&j<SY&&k<SX&&fill[idx(i,j,k)];
  // which blocks each camera can actually see (the nearest one along its line of sight)
  for(const v of VIEWS){v.depth=new Map();for(let j=0;j<SY;j++)for(let k=0;k<SX;k++)for(let i=0;i<SX;i++)if(fill[idx(i,j,k)]){const x=i-NX+.5,z=k-NX+.5,u=x*Math.cos(v.a)-z*Math.sin(v.a),key=j*1000+Math.round(u*1.4),d=x*v.dx+z*v.dz;if(!(v.depth.get(key)>=d))v.depth.set(key,d)}}
  const colAt=(i,j,k,nx,nz)=>{const x=i-NX+.5,z=k-NX+.5,row=ROWS-1-j;let best=null,bw=-1;
    for(const v of VIEWS){const w=(nx*v.dx+nz*v.dz)+(nx||nz?0:.001);if(w<=bw-1e-6&&best)continue;const u=x*Math.cos(v.a)-z*Math.sin(v.a),dp=x*v.dx+z*v.dz;if(dp<(v.depth.get(j*1000+Math.round(u*1.4))??1e9)-1.2)continue;
      const col=Math.floor(v.mir?v.ax-u:v.ax+u);if(col<0||col>=COLS)continue;const cell=row*COLS+col;if(v.g.A[cell]<.35)continue;if(w>bw){bw=w;best=[v.g.C[cell*3],v.g.C[cell*3+1],v.g.C[cell*3+2]]}}
    return best};
  const pos=[],col=[],nor=[],s=1.3/ROWS,FACES=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],lin=c=>c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4);
  const colors=new Map();let count=0;
  for(let j=0;j<SY;j++)for(let k=0;k<SX;k++)for(let i=0;i<SX;i++){if(!fill[idx(i,j,k)])continue;
    for(const [nx,ny,nz] of FACES){if(F(i+nx,j+ny,k+nz))continue;
      let c=ny?null:colAt(i,j,k,nx,nz);
      if(!c){for(const [ax,az] of[[0,1],[1,0],[-1,0],[0,-1],[.7,.7],[-.7,.7],[.7,-.7],[-.7,-.7]]){c=colAt(i,j,k,ax,az);if(c)break}}
      if(!c)c=[200,110,40];
      const x=(i-NX)*s,y=j*s,z=(k-NX)*s,cr=[lin(c[0]/255),lin(c[1]/255),lin(c[2]/255)];
      // the square for this face: two triangles
      const q=[];const a=nx?0:ny?1:2,b=(a+1)%3,cc=(a+2)%3,o=[x,y,z],side=(nx+ny+nz)>0?1:0;
      for(const [p,r] of[[0,0],[1,0],[1,1],[0,1]]){const v=o.slice();v[a]+=side*s;v[b]+=p*s;v[cc]+=r*s;q.push(v)}
      const ord=(nx+ny+nz)>0?[0,1,2,0,2,3]:[0,2,1,0,3,2];for(const t of ord){pos.push(...q[t]);col.push(...cr);nor.push(nx,ny,nz)}count++}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));
  g.translate(-((VOX.axis.front)-COLS/2)*0,0,0);
  let nvox=0;for(let q=0;q<fill.length;q++)nvox+=fill[q];
  return {g,faces:count,tris:count*2,vox:nvox,fill,SX,SY,NX,s}}
function makeVoxFox(){
  const clip=new THREE.Plane(new THREE.Vector3(0,-1,0),1e6),m=ps1('__white',[1,1,1],8,THREE.FrontSide,{vc:true});m.clipping=true;m.clippingPlanes=[clip];
  const root=new THREE.Group();scene.add(root);const fr={};let tris=0,vox=0;
  for(const p of['idle','runA','runB','jump']){const M=voxModel(p),mesh=new THREE.Mesh(M.g,m);mesh.visible=p==='idle';root.add(mesh);fr[p]={mesh,M};tris=Math.max(tris,M.tris);vox=Math.max(vox,M.vox)}
  root.visible=false;let cur='idle';
  return {root,tris,vox,fr,style:'vox',mat:m,height:fr.idle.M.SY,
    reveal(L){clip.normal.set(0,-1,0);clip.constant=L},vanish(L){clip.normal.set(0,1,0);clip.constant=-L},full(){this.reveal(1e6)},
    anim(){const spd=Math.hypot(P.vx,P.vz),pose=!P.ground?'jump':spd>.8?(Math.floor(P.anim*1.5)%2?'runB':'runA'):'idle';
      if(pose!==cur){fr[cur].mesh.visible=false;fr[pose].mesh.visible=true;cur=pose}root.position.set(P.x,P.y,P.z);root.rotation.y=P.f}};
}
