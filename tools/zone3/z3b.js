// paint tones of a flattened picture, darkest first
function tones3(n){const c=IMG[n],d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,m=new Map();for(let i=0;i<d.length;i+=16){if(d[i+3]<200)continue;const k=d[i]<<16|d[i+1]<<8|d[i+2];m.set(k,(m.get(k)||0)+1)}
  return[...m.entries()].sort((a,b)=>b[1]-a[1]).slice(0,6).map(e=>[e[0]>>16&255,e[0]>>8&255,e[0]&255]).sort((a,b)=>(a[0]*.3+a[1]*.59+a[2]*.11)-(b[0]*.3+b[1]*.59+b[2]*.11))}
// like posterize, but for his cut-out pictures: only the painted part is flattened, and the edge is made crisp
function posterA(src,dst,levels,fn){const c=IMG[src],w=c.width,h=c.height,o=mk(w,h),g=o.getContext('2d');g.drawImage(c,0,0);const d=g.getImageData(0,0,w,h),p=d.data,L=[];
  for(let i=0;i<p.length;i+=4)if(p[i+3]>110)L.push(p[i]*.3+p[i+1]*.59+p[i+2]*.11);L.sort((a,b)=>a-b);const th=[];for(let k=1;k<levels;k++)th.push(L[Math.floor(L.length*k/levels)]);
  const sum=Array.from({length:levels},()=>[0,0,0,0]),bin=new Uint8Array(w*h);for(let i=0;i<w*h;i++){if(p[i*4+3]<=110)continue;const l=p[i*4]*.3+p[i*4+1]*.59+p[i*4+2]*.11;let b=0;while(b<levels-1&&l>th[b])b++;bin[i]=b;const q=sum[b];q[0]+=p[i*4];q[1]+=p[i*4+1];q[2]+=p[i*4+2];q[3]++}
  const pal=sum.map(q=>{const v=[q[0]/(q[3]||1),q[1]/(q[3]||1),q[2]/(q[3]||1)];return fn?fn(...v):v});
  for(let i=0;i<w*h;i++){if(p[i*4+3]<=110){p[i*4+3]=0;continue}const v=pal[bin[i]];p[i*4]=v[0];p[i*4+1]=v[1];p[i*4+2]=v[2];p[i*4+3]=255}g.putImageData(d,0,0);o._real=c._real;IMG[dst]=o;return o}

function buildZone3(){
  const G=Z[2],GL=new THREE.Group(),t0=performance.now();z3={low:GL};G.add(GL);   // GL: things down by the sea that cannot be seen from most of zone 4
  const M=new THREE.Matrix4(),V=new THREE.Vector3();
  /* ---- paint: his pictures flattened into a few flat tones each ---- */
  posterize('tex_grass','tex_cel_grass',3,(r,g,b)=>[r*.7,g*.86,b+g*.2]);posterize('tex_cliff','tex_cel_cliff',5);posterize('tex_stone_side','tex_cel_stone',5);posterize('sw_leaves_pine','sw_cel_pine',4);posterize('sw_leaves_oak','sw_cel_oak',4);posterize('sw_bark','sw_cel_bark',4);
  posterize('tex_dirt','tex_cel_sand',3,(r,g,b)=>[r*.36+166,g*.42+150,b*.5+112]);posterize('tex_dirt','tex_cel_dirt',3,(r,g,b)=>[r*.9+16,g*.86+14,b*.8+16]);posterize('tex_stone_top','tex_cel_slab',4);posterize('sw_rock','sw_cel_rock',4,(r,g,b)=>[r*1.04+6,g*1.02+6,b*1.02+8]);
  posterize('tex_planks','tex_cel_planks',4);posterize('sw_roof','sw_cel_roof',4);
  // the scalloped edge of the grass where it hangs over a cliff: drawn here from the grass picture's own tones
  {const t=tones3('tex_cel_grass'),dk=t[0],md=t[Math.min(1,t.length-1)],c=mk(256,64),g=c.getContext('2d'),css=v=>`rgb(${v[0]|0},${v[1]|0},${v[2]|0})`,dr=mkRng(77);
   const tongue=(x,w,len,grow)=>{g.beginPath();g.moveTo(x-w-grow,-2);g.lineTo(x-w-grow,len*.45);g.quadraticCurveTo(x-w*.9-grow,len+grow,x,len+grow);g.quadraticCurveTo(x+w*.9+grow,len+grow,x+w+grow,len*.45);g.lineTo(x+w+grow,-2);g.closePath();g.fill()};
   for(const ox of[-256,0,256])for(let k=0;k<5;k++){const x=ox+k*51.2+25,len=30+((k*37)%5)*6.5,w=27;g.fillStyle='#1c1512';tongue(x,w,len,2.6);g.fillStyle=css(dk);tongue(x,w,len,0);g.fillStyle=css(md);tongue(x,w-2,len-8,0)}
   IMG.tex_cel_fringe=c}
  const MT={grass:toon(0xffffff,'tex_cel_grass',{rim:0,vc:true}),cliff:toon(0xffffff,'tex_cel_cliff',{rim:.22,vc:true}),rockSide:toon(0xffffff,'sw_cel_rock',{rim:.3,vc:true}),sand:toon(0xffffff,'tex_cel_sand',{rim:0,vc:true}),
    fringe:toon(0xffffff,'tex_cel_fringe',{rim:0,vc:true}),stone:toon(0xf2f2f6,'tex_cel_stone',{vc:true}),slab:toon(0xffffff,'tex_cel_slab',{vc:true}),rock:toon(0xffffff,'sw_cel_rock',{vc:true}),leaf:toon(0xffffff,'sw_cel_oak',{vc:true}),
    bark:toon(0xffffff,'sw_cel_bark',{vc:true}),planks:toon(0xffffff,'tex_cel_planks',{vc:true}),roof:toon(0xffffff,'sw_cel_roof',{vc:true}),cap:toon(0xffffff,'sw_mushcap',{vc:true}),cream:toon(0xffffff,'sw_cream',{vc:true}),
    flat:toon(0xffffff,null,{vc:true}),flat2:toon(0xffffff,null,{vc:true,rim:0}),dirt:toon(0xffffff,'tex_cel_dirt',{rim:0,vc:true}),door:toon(0xffffff,'sw_door',{rim:0,vc:true})};
  MT.fringe.alphaTest=.5;MT.flat2.side=THREE.DoubleSide;MT.dirt.polygonOffset=true;MT.dirt.polygonOffsetFactor=-2;MT.dirt.polygonOffsetUnits=-2;
  const lc=h=>{const c=lin(h);return[c.r,c.g,c.b]};
  buildLand3(G,MT);

  /* ---- small builders ---- */
  const cyl=(r0,r1,h,seg,open=false)=>{const g=new THREE.CylinderGeometry(r0,r1,h,seg,1,open);g.translate(0,h/2,0);return g};
  const SH=[];const shadow=(x,y,z,rx,rz=rx,h=1)=>SH.push([x-.5-h*.2,y,z+.14+h*.06,rx,rz]);
  const keep=(x,z,r)=>L3.keep.push([x,z,r]);
  // boulders: a ball of 80 flat faces, dented at random
  const rockG=(()=>{const g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){V.fromBufferAttribute(p,i);const n=.78+.44*vnoise(V.x*1.7+V.y*2.3+4,V.z*1.7-V.y*1.3+9);p.setXYZ(i,V.x*n,V.y*n*.82,V.z*n)}g.computeVertexNormals();return g})();
  const rock=(x,y,z,s,ry=0,sy=1,mat='rock',tint=null)=>{put3(rockG,mat,TRS(x,y+s*.3*sy,z,ry,s,s*sy,s),.05,tint);if(s>.6){SC(x,z,s*.8,y+s*.95*sy,y-1);L3.tall.push([x,z,s*.8,y+s*.9*sy])}shadow(x,y,z,s*1.05,s*.9,s*.5);keep(x,z,s+.2);if(y<WL3+.3)L3.wet.push([x,z,s*.82])};
  const leafG=(()=>{const g=new THREE.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){V.fromBufferAttribute(p,i);const n=.9+.22*vnoise(V.x*2.1+V.y*1.7+1,V.z*2.1+V.y*2+3);p.setXYZ(i,V.x*n,V.y*n*.86,V.z*n)}scaleUV(g,2,1.5);g.computeVertexNormals();
    const q=g.attributes.position,nr=g.attributes.normal;for(let i=0;i<q.count;i++){V.fromBufferAttribute(q,i).normalize();nr.setXYZ(i,V.x,V.y,V.z)}return g})();   // round normals: the shade steps wrap smoothly round the leaf ball
  const bush=(x,y,z,s,tint=null)=>{put3(leafG,'leaf',TRS(x,y+s*.55,z,x*3,s,s*.8,s),.05,tint);shadow(x,y,z,s*.95,s*.85,.3);keep(x,z,s)};
  const tree=(x,y,z,s,ry=0)=>{const tg=new THREE.CylinderGeometry(.2*s,.34*s,2.3*s,8);tg.translate(0,1.15*s,0);scaleUV(tg,2,1.6);put3(tg,'bark',TRS(x,y,z,ry),.05);
    for(const [ox,oy,oz,r,t] of[[0,3.2,0,1.55,[1,1,1]],[1.05,2.55,.35,1.05,[.93,.98,.9]],[-.95,2.6,-.5,1.1,[.96,1,.92]],[.1,2.5,-1.05,.95,[.9,.96,.88]],[-.2,2.45,1,.9,[1,1.02,.94]]])put3(leafG,'leaf',TRS(x+(ox*Math.cos(ry)+oz*Math.sin(ry))*s,y+oy*s,z+(-ox*Math.sin(ry)+oz*Math.cos(ry))*s,ry+ox,r*s),.06,t);
    SC(x,z,.42*s,y+3*s,y-1);shadow(x,y,z,1.9*s,1.6*s,1.4);keep(x,z,1.1)};
  // palms: a bent trunk and seven drooping fronds
  const palm=(x,y,z,s,ry,lean=.9)=>{const cv=new THREE.CatmullRomCurve3([[0,-.3,0],[.12*lean,1.2,0],[.5*lean,2.5,0],[1.1*lean,3.7,0]].map(a=>new THREE.Vector3(a[0]*s,a[1]*s,a[2]*s)));
    const tg=new THREE.TubeGeometry(cv,7,.17*s,7,false);scaleUV(tg,3,1);put3(tg,'bark',TRS(x,y,z,ry),.045,[1.25,1.12,.95]);
    const F=GB3(),tx=1.1*lean*s,ty=3.7*s;for(let f=0;f<7;f++){const a=f/7*PI*2+.3,ca=Math.cos(a),sa=Math.sin(a),L=(2.1+(f%3)*.25)*s,rows=[];
      for(let k=0;k<=5;k++){const t=k/5,out=L*t,up=.55*s*Math.sin(t*2.2)-1.25*s*t*t,w=[.05,.36,.42,.36,.24,.02][k]*s,px=tx+ca*out,pz=sa*out,py=ty+up,g1=[.1,.36,.1],g2=[.2,.56,.12];
        rows.push([F.v(px-sa*w,py-.05*s,pz+ca*w,0,1,0,0,0,g1[0],g1[1],g1[2]),F.v(px,py+.06*s,pz,0,1,0,0,0,g2[0],g2[1],g2[2]),F.v(px+sa*w,py-.05*s,pz-ca*w,0,1,0,0,0,g1[0],g1[1],g1[2])])}
      for(let k=0;k<5;k++){F.quad(rows[k][0],rows[k][1],rows[k+1][0],rows[k+1][1],0,1,0);F.quad(rows[k][1],rows[k][2],rows[k+1][1],rows[k+1][2],0,1,0)}}
    put3(F.geo(),'flat2',TRS(x,y,z,ry),0);for(let k=0;k<3;k++)put3(new THREE.SphereGeometry(.2*s,8,6),'flat',TRS(x+(tx+Math.cos(k*2.1)*.22*s)*Math.cos(ry),y+ty-.22*s,z-(tx+Math.cos(k*2.1)*.22*s)*Math.sin(ry)+Math.sin(k*2.1)*.22*s),.03,[.42,.26,.14]);
    SC(x,z,.3,y+3,y-1);shadow(x+Math.cos(ry)*tx,y,z-Math.sin(ry)*tx,1.7*s,1.5*s,1.2);keep(x,z,.8)};
  const stone=(x,v,r,top,seg=11)=>{const h=top+1.5,g=new THREE.CylinderGeometry(r*.94,r*1.06,h,seg);scaleUV(g,2,.6);put3(g,'slab',TRS(x,top-h/2,zv(v),x*1.7),.05);SC(x,zv(v),r*.95,top,-1.6);L3.wet.push([x,zv(v),r*1.02])};
  const crate=(x,v,y,s=1.1,ry=0)=>{put3(boxGeo(s,s,s,s),'planks',TRS(x,y+s/2,zv(v),ry),.04,[1.12,1.02,.86]);S(x-s/2,x+s/2,zv(v-s/2),zv(v+s/2),y+s,y);if(y<.5)shadow(x,y,zv(v),s*.8,s*.7,.5);keep(x,zv(v),s)};
  const mush=(x,z,y)=>{const capG=new THREE.SphereGeometry(1.25,24,12,0,PI*2,0,PI/2),stemG=new THREE.CylinderGeometry(.5,.6,1,16);scaleUV(capG,2,1);put3(stemG,'cream',TRS(x,y+.5,z),.05);put3(capG,'cap',TRS(x,y+.95,z),.06);SC(x,z,1.25,y+1.4,y,{bounce:true});shadow(x,y,z,1.35,1.2,.4);keep(x,z,1.5)};

  /* ---- the way in: an arch on this side of the gate, and the misty pass seen through it ---- */
  {const pg=boxGeo(1.4,5,1.4,2);put3(pg,'stone',TRS(-3.3,2.5,Z3),.07);put3(pg,'stone',TRS(3.3,2.5,Z3),.07);put3(boxGeo(9,1.2,1.6,2),'stone',TRS(0,5.6,Z3),.07);
   const sm=painted(new THREE.MeshBasicMaterial({map:gateSign('CEL-SHADED · 2002'),side:THREE.DoubleSide})),sp=new THREE.Mesh(new THREE.PlaneGeometry(6,1.1),sm);sp.position.set(0,5.6,Z3-.83);sp.rotation.y=PI;G.add(sp);const s2=sp.clone();s2.position.z=Z3+.83;s2.rotation.y=0;G.add(s2);
   const fg=planeUV(10,6.5,4);fg.setAttribute('color',new THREE.Float32BufferAttribute(new Float32Array(12).fill(1),3));const fl=new THREE.Mesh(fg,MT.dirt);fl.position.set(0,0,Z3+3.25);G.add(fl);
   // the pass behind the arch is full of mist: a grey-green wall of it at the back, and two sheets of drifting wisps in front
   {const bc=mk(128,128),bg=bc.getContext('2d'),gr=bg.createLinearGradient(0,0,0,128);gr.addColorStop(0,'#d2deda');gr.addColorStop(.5,'#b4c6c4');gr.addColorStop(1,'#8fa6a8');bg.fillStyle=gr;bg.fillRect(0,0,128,128);
    // a little painted backdrop: the walls of the pass fading away into the mist, and the dirt floor running into it
    for(const [k,c] of[[0,'#9db0b0'],[1,'#869c9e']]){bg.fillStyle=c;const w=34-k*12;bg.beginPath();bg.moveTo(0,128);bg.lineTo(0,18+k*22);bg.lineTo(w*.5,26+k*24);bg.lineTo(w,60+k*16);bg.lineTo(w+7,128);bg.fill();bg.beginPath();bg.moveTo(128,128);bg.lineTo(128,10+k*26);bg.lineTo(128-w*.6,22+k*26);bg.lineTo(128-w,56+k*18);bg.lineTo(128-w-6,128);bg.fill()}
    {const g3=bg.createLinearGradient(0,128,0,84);g3.addColorStop(0,'rgba(196,140,84,.85)');g3.addColorStop(1,'rgba(180,190,180,0)');bg.fillStyle=g3;bg.beginPath();bg.moveTo(30,128);bg.lineTo(52,84);bg.lineTo(76,84);bg.lineTo(98,128);bg.fill()}
    const bt=new THREE.CanvasTexture(bc);bt.encoding=THREE.sRGBEncoding;const back=new THREE.Mesh(new THREE.PlaneGeometry(10,14),new THREE.MeshBasicMaterial({map:bt,fog:false}));back.position.set(0,7,Z3+5);back.rotation.y=PI;G.add(back);
    const wc=mk(256,128),wg=wc.getContext('2d'),dr=mkRng(31);for(let k=0;k<26;k++){const x=dr()*256,y=20+dr()*100,r=22+dr()*30;for(const ox of[-256,0,256]){const g2=wg.createRadialGradient(x+ox,y,2,x+ox,y,r);g2.addColorStop(0,'rgba(214,226,223,.42)');g2.addColorStop(1,'rgba(214,226,223,0)');wg.fillStyle=g2;wg.fillRect(x+ox-r,y-r,r*2,r*2)}}
    z3.mist=[1.4,3.1].map((dz,i)=>{const t=new THREE.CanvasTexture(wc);t.encoding=THREE.sRGBEncoding;t.wrapS=THREE.RepeatWrapping;t.repeat.set(1.3,1);const m=new THREE.Mesh(new THREE.PlaneGeometry(10,14),new THREE.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,fog:false,opacity:.9}));m.position.set(0,7,Z3+dz);m.rotation.y=PI;m.renderOrder=2;G.add(m);return t})}
   keep(0,Z3,5)}
  /* ---- the path ---- */
  {const D=GB3(),run=(pts,w0)=>{let A=pts;for(let k=0;k<3;k++){const B=[A[0]];for(let i=0;i+1<A.length;i++){const a=A[i],b=A[i+1];B.push([a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25],[a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75])}B.push(A[A.length-1]);A=B}
     let len=0;const rows=A.map((a,i)=>{const p=A[Math.max(0,i-1)],q=A[Math.min(A.length-1,i+1)],dx=q[0]-p[0],dv=q[1]-p[1],l=Math.hypot(dx,dv)||1,nx=dv/l,nv=-dx/l;if(i)len+=Math.hypot(a[0]-A[i-1][0],a[1]-A[i-1][1]);
       const wl=w0*(.86+.34*vnoise(a[0]*.5+2,a[1]*.5)),wr=w0*(.86+.34*vnoise(a[0]*.5+7,a[1]*.5+3)),y=(grassAt(a[0],zv(a[1]))||0)+.03;z3.path.push([a[0],zv(a[1])]);
       return[D.v(a[0]-nx*wl,y,zv(a[1]-nv*wl),0,1,0,0,len/3,.84,.8,.76),D.v(a[0],y,zv(a[1]),0,1,0,.5,len/3),D.v(a[0]+nx*wr,y,zv(a[1]+nv*wr),0,1,0,1,len/3,.84,.8,.76)]});
     for(let i=0;i+1<rows.length;i++){D.quad(rows[i][0],rows[i][1],rows[i+1][0],rows[i+1][1],0,1,0);D.quad(rows[i][1],rows[i][2],rows[i+1][1],rows[i+1][2],0,1,0)}};
   z3.path=[];run([[0,-.2],[0,6],[.9,13],[1.5,20],[.6,28],[-.2,35],[0,42.5]],1.5);run([[-.6,54.3],[-.4,57],[0,60.2]],1.5);
   const m=new THREE.Mesh(D.geo(),MT.dirt);m.renderOrder=1;G.add(m)}
  const nearPath=(x,z,r)=>z3.path.some(q=>Math.hypot(q[0]-x,q[1]-z)<r);

  /* ---- the old zone 3, kept: the spiral of five stone pillars, the torch, the ring of 60 pines, the two mushrooms ---- */
  const PIL=[[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]].map(([x,z,h])=>[x,z+ZO4,h]);
  PIL.forEach(([x,z,h])=>{put3(scaleUV(new THREE.CylinderGeometry(1.6,1.75,h,24),2.5,h/2.5),'stone',TRS(x,h/2,z),.07);SC(x,z,1.6,h,0);L3.tall.push([x,z,1.6,h]);coin(x,h+.9,z,G);put3(new THREE.SphereGeometry(.55,16,10),'leaf',TRS(x+1.05,h+.3,z+.4),.05);shadow(x,0,z,1.9,1.75,h);keep(x,z,2.3)});
  put3(new THREE.CylinderGeometry(.18,.22,2,10),'bark',TRS(-6.5,8.2,ZO4-143.4),.05);put3(new THREE.CylinderGeometry(.5,.3,.4,12),'flat',TRS(-6.5,9.3,ZO4-143.4),.05,lc(0x333333));shadow(-6.5,7.2,ZO4-143.4,.5,.45,.4);keep(-6.5,ZO4-143.4,.9);
  FLIPS.push({o:bb('flame_1',-6.5,9.45,ZO4-143.4,1.0,{soft:true,G}),frames:['flame_1','flame_2','flame_3'],fps:9});
  // pines: three stacked cones and a trunk. The 60 in the ring are round and smooth up close (and swapped for plainer ones from far away); the walls of pines along the edges are always the plain kind.
  const pineGeo=seg=>{const c1=new THREE.ConeGeometry(1.6,2.4,seg,1),c2=new THREE.ConeGeometry(1.25,2.1,seg,1),c3=new THREE.ConeGeometry(.85,1.8,seg,1),tr=new THREE.CylinderGeometry(.22,.3,1.4,Math.max(5,seg>>1),1,seg<=8);
    [c1,c2,c3].forEach(g=>scaleUV(g,3,1));scaleUV(tr,1.5,1);c1.translate(0,2.6,0);c2.translate(0,3.9,0);c3.translate(0,5.1,0);tr.translate(0,.7,0);
    const fol=merge3([[c1,null,lc(0xd8ead8)],[c2,null,lc(0xe6f2e2)],[c3,null,lc(0xf2faf0)]]),ink=merge3(seg>8?[[inkGeo(c1)],[inkGeo(c2)],[inkGeo(c3)],[inkGeo(tr)]]:[[inkGeo(c1)],[inkGeo(c2)],[inkGeo(c3)]],false);return{fol,tr,ink,n:tris(c1)+tris(c2)+tris(c3)+tris(tr)}};
  const pineM=toon(0xffffff,'sw_cel_pine',{vc:true}),barkM=toon(0xffffff,'sw_cel_bark');
  const pines=(spots,geo,box,o,G=Z[2])=>{const a=new THREE.InstancedMesh(geo.fol,pineM,spots.length),b=new THREE.InstancedMesh(geo.tr,barkM,spots.length),c=new THREE.InstancedMesh(geo.ink,ink3(.06),spots.length);
    spots.forEach(([x,z,s,y],i)=>{M.makeScale(s,s,s);M.setPosition(x,y,z);a.setMatrixAt(i,M);b.setMatrixAt(i,M);c.setMatrixAt(i,M)});for(const m of[a,b,c]){if(o&&o.lod)m.userData.lod=true;G.add(cull(m,box,null,o))}};
  const spots=[],cx=0,cz=ZO4-158;
  for(const [r,n,off] of [[10.2,34,0],[12.4,40,.08]])for(let i=0;i<n;i++){const a=i/n*PI*2+off;const near=x=>Math.abs(angDiff(a,x))<.36;if(near(0)||near(PI))continue;spots.push([cx+Math.sin(a)*r,cz+Math.cos(a)*r])}
  spots.length=Math.min(60,spots.length);spots.forEach((q,i)=>{q[2]=.9+((i*37)%10)/25;q[3]=7.2;SC(q[0],q[1],.45,14,7.2);shadow(q[0],7.2,q[1],1.55*q[2],1.3*q[2],.2);keep(q[0],q[1],.7)});
  const pHi=pineGeo(32),pLo=pineGeo(8),pWall=pineGeo(5);ringTris=pHi.n*2*spots.length;ringBillboardTris=spots.length*2;
  const ringNear=()=>P.z<zv(58)&&P.z>GATES[2]-8;pines(spots,pHi,'pines',{fn:ringNear});pines(spots,pLo,'pines',{fn:()=>!ringNear(),lod:1});   // the smooth ones show only while Pip is near them
  // walls of pines: the far edge of the terrace (either side of the gate), its west end, and the tops of the boundary cliffs
  {let wall=[];const dr=mkRng(515),add=(x,v,y,s)=>{wall.push([x,zv(v),s,y])};
   for(let x=-46;x<=47;x+=2.5){if(Math.abs(x)<6.2)continue;add(x+dr()*.8,106.6+dr()*1.1,7.2,1.05+dr()*.45);add(x+1.25+dr()*.8,109.3+dr()*.9,7.2,1.3+dr()*.5);if(dr()<.4)add(x+.6+dr(),108+dr()*.6,7.2,1.6+dr()*.4)}
   for(let v=73.5;v<105;v+=2.6){add(-46.6+dr()*.8,v+dr(),7.2,1.05+dr()*.45);add(-49.2+dr(),v+1.1+dr(),7.2,1.3+dr()*.5)}
   for(const [x,v] of[[-40.5,84],[-37.6,95.4],[-41.2,99.6],[-35.5,101.8],[-42,89.5],[-30.5,104.2]]){add(x,v,7.2,1.1+dr()*.4);SC(x,zv(v),.45,14,7.2);shadow(x,7.2,zv(v),1.6,1.35,.2);keep(x,zv(v),.8)}
   pines(wall,pWall,[-52,7,zv(112),50,24,zv(70)],{});z3.wallPines=wall.length;wall=[];
   for(let x=50;x<126;x+=4.2){add(x+dr()*1.5,104.6+dr()*1.6,7.2,1.2+dr()*.6);add(x+1.6+dr()*1.5,108.4+dr()*1.6,7.2,1.4+dr()*.6)}pines(wall,pWall,[48,7,zv(112),132,24,zv(100)],{});z3.wallPines+=wall.length;wall=[];
   for(let k=0;k<17;k++){const x=-60+dr()*52,v=-5+dr()*7;if(x>-7)continue;add(x,v,12.6,1.3+dr()*.8)}for(let k=0;k<15;k++){const x=8+dr()*52,v=-5+dr()*6.6;add(x,v,11.2,1.3+dr()*.8)}
   for(const [v0,v1,h,xe] of[[5,25,9.6,-45.5],[24,49,7,-47],[48,71,8.8,-46.5]])for(let k=0;k<8;k++)add(xe-1-dr()*11,v0+dr()*(v1-v0),h,1.25+dr()*.8);
   pines(wall,pWall,[-66,6,zv(74),66,26,zv(-8)],{},GL);z3.wallPines+=wall.length;
   S(-50,-6.2,zv(105.4),zv(109.2),24,7.2);S(6.2,50,zv(105.4),zv(109.2),24,7.2);S(-50,-4,zv(109.2),zv(110.7),24,7.2);S(4,50,zv(109.2),zv(110.7),24,7.2);S(-50,-45.6,zv(72),zv(105.4),24,7.2)}   // the pines are too thick to push through
  mush(-4.5,ZO4-156,7.2);mush(4.5,ZO4-161,7.2);[[-4.5,ZO4-156],[4.5,ZO4-161]].forEach(([x,z])=>{for(const k of[3,4.2,5.4])coin(x,8.6+k,z,G)});
  for(const [x,z] of[[0,-150.5],[-3,-163],[3,-155],[0,-166],[6,-152]])coin(x,8.1,z+ZO4,G);
  enemy(-5,ZO4-152,5,ZO4-152,G);
  gate(GATES[2],7.2,'REAL 3D · TODAY',G);keep(0,GATES[2],5);

  /* ---- the crossing: a jetty and two stepping stones over the channel; more stones out to the lagoon islet ---- */
  {put3(boxGeo(2.3,.2,4.3,1.2),'planks',TRS(0,-.04,zv(44.5)),.04);S(-1.15,1.15,zv(42.3),zv(46.65),.06,-.3);
   for(const [x,v] of[[-1,43.4],[1,43.4],[-1,46.3],[1,46.3]]){put3(cyl(.15,.17,2,7),'bark',TRS(x,-1.6,zv(v)),.04);L3.wet.push([x,zv(v),.34])}
   stone(.9,48.6,1.35,-.28);stone(-.7,51.5,1.35,-.28);stone(-16.4,40.3,1.15,-.28);stone(-18.9,43.1,1.15,-.28)}
  /* ---- the lighthouse rock, out in the bay: wade, two stones, a step, then a mushroom up to the lamp gallery ---- */
  const LH={x:42,z:zv(31.2),y:1.3};
  {stone(28.9,29.2,1.2,-.28);stone(31.2,30.6,1.15,-.28);
   const band=(y0,y1,tint)=>{const pr=[];for(let k=0;k<=4;k++){const y=lerp(y0,y1,k/4),r=y<.5?lerp(2.45,2.3,y/.5):y<2.6?lerp(2.3,2.05,(y-.5)/2.1):lerp(2.05,1.85,(y-2.6)/2.6);pr.push(new THREE.Vector2(r,y))}
     put3(scaleUV(new THREE.LatheGeometry(pr,22),6,(y1-y0)/2.4),'stone',TRS(LH.x,LH.y,LH.z),.07,tint)};
   band(0,1.5,lc(0xfff4e2));band(1.5,2.9,lc(0xe8553f));band(2.9,4.3,lc(0xfff4e2));band(4.3,5.2,lc(0xe8553f));
   put3(new THREE.CylinderGeometry(3.3,3.05,.36,24),'planks',TRS(LH.x,LH.y+5.02,LH.z),.06,[.8,.72,.66]);
   const rail=new THREE.TorusGeometry(3.18,.06,5,28);rail.rotateX(PI/2);put3(rail,'flat',TRS(LH.x,LH.y+5.95,LH.z),.03,lc(0x6a4a30));for(let k=0;k<14;k++){const a=k/14*PI*2;put3(boxGeo(.1,.8,.1,1),'flat',TRS(LH.x+Math.cos(a)*3.18,LH.y+5.58,LH.z+Math.sin(a)*3.18,-a),0,lc(0x6a4a30))}
   put3(new THREE.CylinderGeometry(1.5,1.6,.4,16),'stone',TRS(LH.x,LH.y+5.4,LH.z),.05,lc(0xfff4e2));
   const lamp=new THREE.Mesh(new THREE.CylinderGeometry(1.32,1.32,1.5,16,1,true),painted(new THREE.MeshBasicMaterial({color:0xffe98a}),1.6));lamp.position.set(LH.x,LH.y+6.35,LH.z);GL.add(lamp);z3.lamp=lamp;
   z3.glint=bb('sparkle_1',LH.x,LH.y+6.4,LH.z,3,{kind:'full',soft:true,center:true,G:GL,glow:2});
   for(let k=0;k<8;k++){const a=k/8*PI*2;put3(boxGeo(.1,1.5,.1,1),'flat',TRS(LH.x+Math.cos(a)*1.36,LH.y+6.35,LH.z+Math.sin(a)*1.36,-a),0,lc(0x4a3626))}
   put3(scaleUV(new THREE.ConeGeometry(2.1,2,20,1),4,1),'roof',TRS(LH.x,LH.y+8.1,LH.z),.07);put3(new THREE.SphereGeometry(.24,10,8),'flat',TRS(LH.x,LH.y+9.25,LH.z),.04,lc(0xffd23f));
   const dm=new THREE.Mesh(boxGeo(1.3,2.1,.3,1),[MT.stone,MT.stone,MT.stone,MT.stone,MT.door,MT.stone]);dm.geometry.setAttribute('color',new THREE.Float32BufferAttribute(new Float32Array(72).fill(1),3));
   {const uv=dm.geometry.attributes.uv;for(let i=16;i<20;i++)uv.setXY(i,uv.getX(i)>.01?1:0,uv.getY(i)>.01?1:0)}
   const da=-1.32;dm.position.set(LH.x+Math.sin(da)*2.3,LH.y+1.05,LH.z+Math.cos(da)*2.3);dm.rotation.y=da;GL.add(dm);
   for(const [a,y,r] of[[.9,3.3,1.99],[4.2,2.2,2.09],[2.6,3.6,1.97]])put3(boxGeo(.5,.7,.2,1),'flat',TRS(LH.x+Math.sin(a)*r,LH.y+y,LH.z+Math.cos(a)*r,a),.04,lc(0x3d6fb0));
   SC(LH.x,LH.z,2.25,LH.y+4.9,LH.y);SC(LH.x,LH.z,3.3,LH.y+5.2,LH.y+4.84);SC(LH.x,LH.z,1.55,LH.y+9,LH.y+5.2);L3.tall.push([LH.x,LH.z,2.3,LH.y+9]);shadow(LH.x,LH.y,LH.z,3,2.6,2.4);keep(LH.x,LH.z,3.2);
   mush(38.3,zv(33.5),LH.y);for(const k of[2.3,3.6])coin(38.3,LH.y+1.4+k,zv(33.5),G);
   for(const a of[-.5,.25,1,1.75,2.5])coin(LH.x+Math.sin(a)*2.6,LH.y+6.1,LH.z+Math.cos(a)*2.6,G);
   palm(44.8,LH.y,zv(34.4),.9,2.2);rock(36.9,LH.y,zv(28.6),.7,1);rock(46,LH.y,zv(29.8),.85,2.4);rock(44.6,LH.y,zv(27.2),.6,.7);bush(40.2,LH.y,zv(36.3),.7);
   coin(28.9,.62,zv(29.2),G);coin(31.2,.62,zv(30.6),G);coin(34,1.35,zv(31),G)}
  /* ---- the hut by the lagoon: crates up to the roof, and from the roof a back way up the cliff ---- */
  const HUT={x0:-36,x1:-30,v0:63,v1:68,wall:2.6,eave:2.5,ridge:4.3};
  {const h=HUT,xm=(h.x0+h.x1)/2,vm=(h.v0+h.v1)/2,ov=.45;
   put3(boxGeo(6,h.wall,5,2),'planks',TRS(xm,h.wall/2,zv(vm)),.06,[1.2,1.1,.92]);
   for(const [x,v] of[[h.x0,h.v0],[h.x1,h.v0],[h.x0,h.v1],[h.x1,h.v1]])put3(boxGeo(.3,h.wall+.1,.3,1),'bark',TRS(x,h.wall/2,zv(v)),.03,[.8,.7,.62]);
   const Rf=GB3(),xa=h.x0-ov,xb=h.x1+ov,va=h.v0-ov,vb=h.v1+ov,e=h.eave,r=h.ridge,sl=Math.hypot(vm-va,r-e);
   {const a=Rf.v(xa,e,zv(va),0,.8,.6,0,0),b=Rf.v(xb,e,zv(va),0,.8,.6,3,0),c=Rf.v(xa,r,zv(vm),0,.8,.6,0,sl/2),d=Rf.v(xb,r,zv(vm),0,.8,.6,3,sl/2);Rf.quad(a,b,c,d,0,.8,.6)}
   {const a=Rf.v(xa,e,zv(vb),0,.8,-.6,0,0),b=Rf.v(xb,e,zv(vb),0,.8,-.6,3,0),c=Rf.v(xa,r,zv(vm),0,.8,-.6,0,sl/2),d=Rf.v(xb,r,zv(vm),0,.8,-.6,3,sl/2);Rf.quad(a,b,c,d,0,.8,-.6)}
   for(const [x,nx] of[[xa,-1],[xb,1]]){const a=Rf.v(x,e,zv(va),nx,0,0,0,0),b=Rf.v(x,e,zv(vb),nx,0,0,2,0),c=Rf.v(x,r,zv(vm),nx,0,0,1,1);Rf.tri(a,b,c,nx,0,0)}
   {const a=Rf.v(xa,e,zv(va),0,-1,0),b=Rf.v(xb,e,zv(va),0,-1,0),c=Rf.v(xa,e,zv(vb),0,-1,0),d=Rf.v(xb,e,zv(vb),0,-1,0);Rf.quad(a,b,c,d,0,-1,0)}
   put3(Rf.geo(),'roof',null,.07);
   for(const x of[h.x0+.02,h.x1-.02]){const Gb=GB3(),nx=x<xm?-1:1,a=Gb.v(x,h.wall,zv(h.v0),nx,0,0,0,0),b=Gb.v(x,h.wall,zv(h.v1),nx,0,0,1.25,0),c=Gb.v(x,r-.15,zv(vm),nx,0,0,.62,.42);Gb.tri(a,b,c,nx,0,0);put3(Gb.geo(),'planks',null,0,[1.2,1.1,.92])}
   const dm=new THREE.Mesh(boxGeo(1.25,2,.16,1),[MT.planks,MT.planks,MT.planks,MT.planks,MT.door,MT.planks]);dm.geometry.setAttribute('color',new THREE.Float32BufferAttribute(new Float32Array(72).fill(1),3));
   {const uv=dm.geometry.attributes.uv;for(let i=16;i<20;i++)uv.setXY(i,uv.getX(i)>.01?1:0,uv.getY(i)>.01?1:0)}dm.position.set(xm-.9,1,zv(h.v0)+.05);GL.add(dm);
   put3(boxGeo(1,.9,.14,1),'flat',TRS(xm+1.7,1.5,zv(h.v0)+.03),.04,lc(0x3d6fb0));put3(boxGeo(.14,.9,1,1),'flat',TRS(h.x1+.03,1.5,zv(vm+.4)),.04,lc(0x3d6fb0));
   put3(boxGeo(.9,2.3,.9,1.2),'stone',TRS(-31.3,3.95,zv(66.7)),.05);S(-31.75,-30.85,zv(66.25),zv(67.15),5.1,3);
   solids.push({t:'h',x0:xa,x1:xb,z0:zv(vb),z1:zv(va),fn:(x,z)=>e+(r-e)*(1-Math.abs(Z3-z-vm)/(vm-va)),wall:true,roof:1});L3.tall.push([xm,zv(vm),3.6,r-.3]);
   crate(-28.5,61.9,0,1.1,.2);crate(-30.9,61.9,0,1.15,0);crate(-30.9,61.9,1.15,1.15,.5);crate(-27.4,66.8,0,.9,.6);
   put3(cyl(.5,.44,1.15,10),'planks',TRS(-29.2,0,zv(68.6)),.04,[.95,.8,.7]);SC(-29.2,zv(68.6),.5,1.15,0);
   shadow(xm,0,zv(vm),4.4,3.6,1.6);keep(xm,zv(vm),4.8);keep(-30,zv(62),2);
   // a little landing stage on the lagoon in front of the hut, with a rowboat
   put3(boxGeo(1.8,.18,3.8,1.2),'planks',TRS(-25,-.03,zv(54.8)),.04);S(-25.9,-24.1,zv(52.9),zv(56.7),.06,-.3);for(const [x,v] of[[-25.8,53.2],[-24.2,53.2]]){put3(cyl(.14,.16,1.8,7),'bark',TRS(x,-1.5,zv(v)),.04);L3.wet.push([x,zv(v),.32])}
   coin(-30.9,3.2,zv(61.9),G);coin(-33,5.2,zv(65.5),G);coin(-40.7,5.8,zv(66.3),G);coin(-41.2,7,zv(71.6),G)}
  z3.hut=HUT;
  // a rowboat: half a ball, stretched
  const boat=(x,y,z,ry,tilt=0)=>{const hull=new THREE.SphereGeometry(1,14,7,0,PI*2,PI/2,PI/2);put3(hull,'planks',TRS(x,y+.62,z,ry,2,.62,.84,0,tilt),.05,[1.1,.92,.78]);
    const deck=new THREE.CircleGeometry(1,14);deck.rotateX(-PI/2);put3(deck,'flat2',TRS(x,y+.5,z,ry,1.9,1,.76,0,tilt),0,[.34,.22,.15]);put3(boxGeo(.3,.08,1.5,1),'planks',TRS(x,y+.6,z,ry,1,1,1,0,tilt),0);put3(boxGeo(.3,.08,1.3,1),'planks',TRS(x+Math.cos(ry)*.9,y+.6,z-Math.sin(ry)*.9,ry,1,1,1,0,tilt),0);
    L3.tall.push([x,z,1.2,y+.7]);keep(x,z,2.2)};
  boat(20.4,-.42,zv(34.6),.7,.16);S(19.3,21.5,zv(35.5),zv(33.7),.2,-1);shadow(20.4,-.36,zv(34.6),2,1.2,.3);
  boat(-22.6,WL3-.2,zv(52.6),1.45,0);L3.wet.push([-22.6,zv(52.6),1.05]);S(-23.4,-21.8,zv(54.3),zv(50.9),-.18,-1.2);

  /* ---- sea stacks off the north beach: a stone, a broad stack with a mushroom, then a tall one level with the terrace ---- */
  {stone(33.2,62.6,1.2,-.28);
   const A=[37.2,zv(63.4)],Bk=[41.5,zv(65.1)];
   put3(scaleUV(new THREE.CylinderGeometry(2.3,2.6,2.6,14),3,.8),'rock',TRS(A[0],-.4,A[1],.4),.07);SC(A[0],A[1],2.3,.9,-1.7);L3.wet.push([A[0],A[1],2.5]);
   put3(scaleUV(new THREE.CylinderGeometry(1.7,2.1,7.6,12),3,2.4),'rock',TRS(Bk[0],2.1,Bk[1],1.1),.07);SC(Bk[0],Bk[1],1.7,5.9,-1.7);L3.wet.push([Bk[0],Bk[1],2]);L3.tall.push([Bk[0],Bk[1],1.8,5.9]);
   put3(scaleUV(new THREE.CylinderGeometry(1.1,1.45,4.4,10),2,1.4),'rock',TRS(45.6,1.2,zv(60.4),2),.07);SC(45.6,zv(60.4),1.2,3.4,-1.7);L3.wet.push([45.6,zv(60.4),1.4]);
   put3(scaleUV(new THREE.CylinderGeometry(.8,1.1,2.6,9),2,1),'rock',TRS(40.4,.3,zv(57.6),.7),.06);SC(40.4,zv(57.6),.85,1.6,-1.7);L3.wet.push([40.4,zv(57.6),1.05]);
   mush(37.6,zv(63.6),.9);for(const k of[2.3,3.7])coin(37.6,2.3+k,zv(63.6),G);
   coin(33.2,.62,zv(62.6),G);coin(Bk[0],6.8,Bk[1],G);coin(43.2,8.1,zv(70.8),G);
   bush(Bk[0]+.5,5.9,Bk[1]-.4,.5);bush(45.6,3.4,zv(60.4),.5)}

  /* ---- trees, palms, rocks, bushes ---- */
  for(const [x,v,s,r] of[[19,7.5,1,.5],[23.6,16.6,1.12,2.2],[18.6,25.5,.95,4],[22.4,39.6,1.05,1.2],[21.8,59.4,1,3.4],[25,73.6,1.1,5.2]])palm(x,sandH(x,zv(v)),zv(v),s,r);
  for(const [x,v,s,r] of[[9,5.6,1.1,.4],[-9.5,5.4,1,2],[-38.6,7.4,1.15,1],[-12.5,62.6,1.1,3],[10.6,62,1,.7],[-20.4,75.2,1.15,2.2],[12.8,74.2,1,4.4],[-26.2,71.4,.95,5]])tree(x,0,zv(v),s,r);
  tree(-23.6,.3,zv(47.3),.95,1.3);
  // the stone circle hidden in the tall grass
  const RING={x:-25,z:zv(22),r:3.3};
  {for(let k=0;k<6;k++){const a=k/6*PI*2+.3,h=1.5+(k%3)*.35;put3(scaleUV(new THREE.CylinderGeometry(.34,.5,h,5),1,.6),'rock',TRS(RING.x+Math.sin(a)*2.5,h/2,RING.z+Math.cos(a)*2.5,a),.05);SC(RING.x+Math.sin(a)*2.5,RING.z+Math.cos(a)*2.5,.45,h,0);shadow(RING.x+Math.sin(a)*2.5,0,RING.z+Math.cos(a)*2.5,.6,.5,h*.5)}
   put3(scaleUV(new THREE.CylinderGeometry(1.1,1.2,.36,9),1.5,.3),'slab',TRS(RING.x,.18,RING.z,.3),.05);SC(RING.x,RING.z,1.1,.36,0);coin(RING.x,1.3,RING.z,G);keep(RING.x,RING.z,3.4)}
  for(const [x,v,s,ry,sy] of[[6.4,3.2,1.25,.3,1],[4.9,21.4,1.2,2.2,1.05],[-7.2,2.8,.95,1.4,1.1],[11.4,12.6,.7,2,1],[-42.6,12.4,1.3,.5,1.2],[-41.6,31,1.1,2.6,1],[4.6,58.6,1.05,1.1,1],[-16.6,69.8,.8,.2,1],[14.2,67.4,.9,2.9,1],[-6.8,75.4,1.2,.9,1.25],[9.4,75.8,1,2.2,1.1],[-40.2,59.2,1.2,1.2,1.2]])rock(x,0,zv(v),s,ry,sy);
  for(const [x,v,s,ry,sy] of[[23.4,4.6,1.5,.4,1.1],[26.8,6.2,1.1,2,1],[14.6,48.2,.8,1,1],[24.8,49.8,.6,3,1],[26.6,62.8,.75,.3,1],[23.2,79.4,1.3,1.7,1.2],[16.8,78.6,.9,2.5,1]])rock(x,sandH(x,zv(v)),zv(v),s,ry,sy);
  for(const [x,v,s,ry,sy] of[[20.6,49.6,1.15,.6,1],[33.8,44.8,1.3,2.1,1.2],[-31.6,48.4,.95,1,1],[47.6,45.4,1.5,.2,1.3],[-10.4,47.8,.8,2.4,1],[36.8,13.6,1.6,1.3,1.3],[31.4,52.6,.7,.9,1],[44.4,12,1.1,3,1]])rock(x,WL3-.25,zv(v),s,ry,sy);
  for(const [x,v,s] of[[-5.6,3.2,.8],[-15.4,4.6,.9],[12.2,4.2,.75],[-40.4,20.4,.95],[-41.4,34.4,.85],[11.6,35.6,.7],[-9.4,70.6,.85],[7.6,72.4,.8],[-33.6,60.8,.7],[-44.4,75.2,.8],[15.4,60.8,.7],[-2.6,76,.7],[5.4,76.2,.6],[-13.6,76.6,.9],[-27.4,76.8,.85]])bush(x,0,zv(v),s);
  for(const [x,v,s,ry,sy] of[[-38.4,92.4,1.7,.4,1.25],[45.4,71.6,1.1,1.3,1.1],[30.6,81.4,.9,2,1],[-22.4,82.6,1,.7,1],[40.8,100.6,1.3,2.8,1.1],[-28.6,96.4,.8,1,1]])rock(x,7.2,zv(v),s,ry,sy);
  for(const [x,v,s] of[[20.4,82.6,.85],[34.4,88.6,.8],[-16.2,81.4,.8],[-31.4,86.8,.9],[26.4,98.2,.9],[44.6,84.4,.75],[38.4,76.2,.7],[-36.8,80.4,.7]])bush(x,7.2,zv(v),s);
  bush(-15.6,3.9,zv(77.6),.6);bush(16.8,4.7,zv(77.2),.65);bush(28.6,3.3,zv(76.2),.55);bush(30.4,3.3,zv(75),.4);
  tree(33.4,7.2,zv(93.6),1.15,1);tree(-25.4,7.2,zv(90.2),1.1,2.6);tree(22.6,7.2,zv(102),1,4);
  // lily pads and reeds on the lagoon: his pictures, flattened to a few tones
  {posterA('lilypad','cel_lilypad',4);posterA('reeds','cel_reeds',4);
   const lm=painted(new THREE.MeshBasicMaterial({map:tex('cel_lilypad'),alphaTest:.5,side:THREE.DoubleSide})),lg=new THREE.PlaneGeometry(1.25,1.25);lg.rotateX(-PI/2);
   [[-29.4,46.2],[-31.2,50.4],[-14.4,49.8],[-27.6,42.2],[-17.2,52.6],[-12.2,44.4],[-33.6,47.4]].forEach(([x,v],i)=>{const l=new THREE.Mesh(lg,lm);l.position.set(x,WL3+.03,zv(v));l.rotation.y=i*1.3;l.scale.setScalar(.8+(i%3)*.25);GL.add(l);L3.wet.push([x,zv(v),.45*(.8+(i%3)*.25)])});
   const rm=painted(new THREE.MeshBasicMaterial({map:tex('cel_reeds'),alphaTest:.5,side:THREE.DoubleSide})),ra=asp('cel_reeds'),Rg=GB3();
   [[-40.6,42.8],[-36.4,43.9],[-43.2,41.2],[-33.6,54.4],[-36.2,54],[-38.4,45.2],[-20.6,55.2],[-27.8,50.2]].forEach(([x,v],i)=>{const h=1.5+(i%3)*.3,w=h*ra/2,y=Math.max(sandH(x,zv(v)),WL3-.3)-.05,z=zv(v);for(const a of[i*.7,i*.7+PI/2]){const c=Math.cos(a)*w,s=Math.sin(a)*w;Rg.quad(Rg.v(x-c,y,z-s,0,1,0,0,0),Rg.v(x+c,y,z+s,0,1,0,1,0),Rg.v(x-c,y+h,z-s,0,1,0,0,1),Rg.v(x+c,y+h,z+s,0,1,0,1,1),0,0,1)}});
   GL.add(new THREE.Mesh(Rg.geo(),rm))}

  /* ---- glue all the fixed scenery together ---- */
  SB3.forEach((B,up)=>{for(const k in B.m)(up?G:GL).add(new THREE.Mesh(merge3(B.m[k]),MT[k]));for(const k in B.ink)(up?G:GL).add(new THREE.Mesh(merge3(B.ink[k],false),ink3(+k)))});
  buildSea3(G);
  celDecor3(G,GL,MT,SH,nearPath,RING);
  buildSky3();buildFx3(G,GL);

  /* ---- coins, Thornbugs, tips ---- */
  for(const [x,v,y] of[[0,7,.9],[.6,11.5,.9],[1.3,16,.9],[-14,14,1.3],[-21.6,31,1.3],[-33.4,26.4,1.3],[-17.4,22.4,1.3],[0,45.8,.9],[.9,48.6,.62],[-.7,51.5,.62],[-16.4,40.3,.62],[-18.9,43.1,.62],[-22.2,45.6,1.2],[-24.8,48.9,1.2],
    [18.4,10.4,.56],[22.2,20.4,.56],[19.6,29.4,.56],[-8,58.4,.9],[8.2,60,.9],[22.4,66.6,.56],[-36,88,8.1],[-41.4,96.4,8.1],[40.4,90.4,8.1]])coin(x,y,zv(v),G);
  enemy(-31,zv(15.6),-12,zv(27.5),G);enemy(18.6,zv(12),21.6,zv(30),G);enemy(-11,zv(59.6),9,zv(59.6),G);
  // Good hiding places for the collectables that come next. Nothing is placed in them yet.
  {const hs=(x,v,note)=>HIDE_SPOTS.push({x,y:+groundAt(x,zv(v),40,0)[0].toFixed(2),z:+zv(v).toFixed(2),note});
   hs(44.41,30.53,'Lighthouse gallery, on the seaward side behind the lamp (bounce up from the mushroom)');
   hs(45.4,31.8,'Behind the lighthouse at ground level, between the tower and the rocks');
   hs(-31.3,67.75,'On the hut roof, tucked behind the chimney (climb the crates)');
   hs(-37.4,66,'The narrow gap behind the hut, against the cliff and under the ledge');
   hs(-23.2,49.3,'On the lagoon islet, behind the tree (hop the two stones)');
   hs(41.5,65.1,'Top of the tall sea stack off the north beach (bounce from the mushroom stack)');
   hs(25.3,4.3,'South end of the beach: the nook between the two boulders and the cliff');
   hs(-26.1,23.2,'Inside the ring of standing stones hidden in the tall grass');
   hs(20.4,34.6,'In the rowboat pulled up on the beach');
   hs(47.4,72.6,'Tip of the terrace overlook, behind the rock at the cliff edge');
   hs(-41.6,71.4,'Upper ledge of the cliff path behind the hut');
   hs(-40.9,92.6,'West end of the terrace, between the big boulder and the wall of pines')}
  callout(0,ZO4-125,3.5,'Those black outlines? Each shape is drawn twice: once normally, then a bit bigger, black and inside-out behind it.');
  callout(-5,ZO4-142,4,'The torch flame is still a 3-picture flipbook. Old tricks stick around.');
  callout(0,ZO4-158,5,()=>`These ${spots.length} trees are real 3D: ${ringTris.toLocaleString()} triangles. As billboards they'd be ${ringBillboardTris}.`,()=>showTri(12));
  callout(-20,zv(22),7.5,'Tall grass, bending out of Pip\'s way. Each blade checks how close Pip is, then leans away. Wind Waker\'s grass did this.');
  callout(0,zv(44.5),3.2,'The sea is one flat blue sheet. The waves are a picture sliding across it, and the white foam rings follow a hidden map of how far the water is from land.');
  callout(0,zv(57),3.6,'Far things look soft and the bright sky glows. The game shrinks the finished picture, blurs it and lays it back on top, then tints the colours. Wind Waker did this.');
  callout(-31,zv(60.5),5.5,'The chimney smoke is flat puff drawings that grow, drift and pop. The dust at Pip\'s feet is the same puffs.');
  callout(1,zv(31),3.4,'Look out to sea. The sun is a flat drawing with spinning rays, and the clouds are flat paintings. No real light comes from them.');
  z3.buildMs=Math.round(performance.now()-t0);
  callout(3.2,zv(21),3.2,'Look at the line round this rock. It swells and thins like a brush stroke. Okami drew its whole world this way.');
}
