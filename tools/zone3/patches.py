# ---------- 4. the game's shared code learns about zone 3 ----------
# instanced batches: a box may be given directly, and a batch can be limited by where Pip is or how far the camera is
rep("const cull=(m,box,nearZ=null)=>{const b=BOXES[box];CULL.push({m,box:new THREE.Box3(new THREE.Vector3(b[0],b[1],b[2]),new THREE.Vector3(b[3],b[4],b[5])),nearZ});return m};",
    "const cull=(m,box,nearZ=null,o=null)=>{const b=Array.isArray(box)?box:BOXES[box];CULL.push(Object.assign({m,box:new THREE.Box3(new THREE.Vector3(b[0],b[1],b[2]),new THREE.Vector3(b[3],b[4],b[5])),nearZ},o||{}));return m};")
rep("function updateCull(){camera.updateMatrixWorld();cullFr.setFromProjectionMatrix(cullPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));\n  for(const c of CULL)c.m.visible=(c.nearZ===null||P.z<c.nearZ)&&cullFr.intersectsBox(c.box)}",
    "// The usual test (is the box outside one side of the view?) lets big boxes through when they sit just behind the camera,\n// so a second test asks the opposite question: is the whole view (the camera and its four far corners) outside one face of the box?\nconst HULL=[0,1,2,3,4].map(()=>new THREE.Vector3());\nfunction seesBox(b){if(!cullFr.intersectsBox(b))return false;const a=b.min,c=b.max;let o=31;for(const p of HULL)o&=(p.x<a.x?1:0)|(p.x>c.x?2:0)|(p.z<a.z?4:0)|(p.z>c.z?8:0)|(p.y>c.y?16:0);return!o}\n"
    "function updateCull(){camera.updateMatrixWorld();cullFr.setFromProjectionMatrix(cullPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));\n  HULL[0].copy(camera.position);for(let k=1;k<5;k++)HULL[k].set(k&1?1:-1,k>2?1:-1,1).unproject(camera);\n"
    "  for(const c of CULL)c.m.visible=(c.nearZ===null||P.z<c.nearZ)&&(c.zLt===undefined||P.z<c.zLt)&&(c.zGe===undefined||P.z>=c.zGe)&&(c.far===undefined||c.box.distanceToPoint(camera.position)<c.far)&&(c.fn===undefined||c.fn())&&seesBox(c.box)}")
rep("const SUN0=new THREE.Vector3(30,52,22).normalize(),SUN3=new THREE.Vector3(.5,.74,.45).normalize(),",
    "const SUN0=new THREE.Vector3(30,52,22).normalize(),SUN3=new THREE.Vector3(.765,.613,-.196).normalize(),")   # zone 3's light now comes from over the sea, where its drawn sun hangs
# ground and walls: land with a free-form outline
rep("  else if(s.t==='cyl'){const dx=x-s.x,dz=z-s.z;inside=dx*dx+dz*dz<=s.r*s.r;top=s.top}\n",
    "  else if(s.t==='cyl'){const dx=x-s.x,dz=z-s.z;inside=dx*dx+dz*dz<=s.r*s.r;top=s.top}\n  else if(s.t==='poly'){inside=x>=s.x0&&x<=s.x1&&z>=s.z0&&z<=s.z1&&inPoly(s.p,x,z);top=s.top}\n")
rep("  if(s.t==='box')inside=x>=s.x0-r&&x<=s.x1+r&&z>=s.z0-r&&z<=s.z1+r;else{const dx=x-s.x,dz=z-s.z,rr=s.r+r;inside=dx*dx+dz*dz<=rr*rr}",
    "  if(s.t==='box')inside=x>=s.x0-r&&x<=s.x1+r&&z>=s.z0-r&&z<=s.z1+r;\n  else if(s.t==='poly')inside=s.top>y+.55&&s.bottom<y+1.2&&x>=s.x0-r&&x<=s.x1+r&&z>=s.z0-r&&z<=s.z1+r&&(inPoly(s.p,x,z)||inPoly(s.p,x+r,z)||inPoly(s.p,x-r,z)||inPoly(s.p,x,z+r)||inPoly(s.p,x,z-r));\n  else{const dx=x-s.x,dz=z-s.z,rr=s.r+r;inside=dx*dx+dz*dz<=rr*rr}")
# toon paint and painted sprites also write "how far" into the picture's spare channel (used only by zone 3's soft-distance step)
rep("m.defines={RIM:rim.toFixed(2)};if(wind)m.defines.WINDK=wind;","m.defines={RIM:rim.toFixed(2),DOFA:1};if(wind)m.defines.WINDK=wind;")
rep(".replace('#include <tonemapping_fragment>','gl_FragColor.rgb+=diffuseColor.rgb*vec3(1.,.93,.76)*step(.68,1.-clamp(dot(normalize(vViewPosition),normal),0.,1.))*smoothstep(-.15,.45,normal.y)*RIM;\\nif(uInv>.5)gl_FragColor.rgb=min(invTM(gl_FragColor.rgb*.58),vec3(1.2))/uExp;\\n#include <tonemapping_fragment>')};return m}",
    ".replace('#include <tonemapping_fragment>','gl_FragColor.rgb+=diffuseColor.rgb*vec3(1.,.93,.76)*step(.68,1.-clamp(dot(normalize(vViewPosition),normal),0.,1.))*smoothstep(-.15,.45,normal.y)*RIM;\\nif(uInv>.5)gl_FragColor.rgb=min(invTM(gl_FragColor.rgb*.58),vec3(1.2))/uExp;\\n#include <tonemapping_fragment>').replace('#include <fog_fragment>',FOGA)};return m}")
rep("function painted(m,glow=1){m.defines=Object.assign(m.defines||{},{GLOW:glow.toFixed(2)});",
    "const FOGA='#include <fog_fragment>\\n#ifdef DOFA\\ngl_FragColor.a=1.-smoothstep(30.,125.,1./gl_FragCoord.w);\\n#endif';\nfunction painted(m,glow=1){m.defines=Object.assign(m.defines||{},{GLOW:glow.toFixed(2)});if(!m.transparent)m.defines.DOFA=1;")
rep(".replace('#include <tonemapping_fragment>','if(uInv>.5)gl_FragColor.rgb=min(invTM(gl_FragColor.rgb),vec3(1.2))*GLOW/uExp;\\n#include <tonemapping_fragment>')};return m}",
    ".replace('#include <tonemapping_fragment>','if(uInv>.5)gl_FragColor.rgb=min(invTM(gl_FragColor.rgb),vec3(1.2))*GLOW/uExp;\\n#include <tonemapping_fragment>').replace('#include <fog_fragment>',FOGA)};return m}")
# picture pipeline: zone 3 draws through the same off-screen picture zone 4 uses, with its own finishing steps
rep("  else if(zone===3)sizeHDR(bw,bh);\n};","  else if(zone>=2)sizeHDR(bw,bh);\n};")
rep("  else if(zone===3&&HDR.rt)renderHDR();","  else if(zone===3&&HDR.rt)renderHDR();\n  else if(zone===2&&HDR.rt&&CELPOST)renderCel();")
# zone switch: zone 3 has its own sky and haze; zone 2's valley is hidden once Pip is through the misty pass
rep("  scene.fog.color.copy(lo?HAZEC:hi?FOG4:SKYFOG);scene.fog.near=lo?HAZEN:hi?30:70;scene.fog.far=lo?HAZEF:hi?340:360;\n  BG2.copy(HAZEC);scene.background=lo?BG2:null;skyG.visible=!lo;psSky.visible=lo;",
    "  const ce=z===2;scene.fog.color.copy(lo?HAZEC:hi?FOG4:ce?CELFOG:SKYFOG);scene.fog.near=lo?HAZEN:hi?30:ce?50:70;scene.fog.far=lo?HAZEF:hi?340:ce?330:360;\n  CEL.fogC.value.set(scene.fog.color.r,scene.fog.color.g,scene.fog.color.b);CEL.fogN.value=scene.fog.near;CEL.fogF.value=scene.fog.far;\n  BG2.copy(HAZEC);scene.background=lo?BG2:null;skyG.visible=!lo&&!ce;psSky.visible=lo;if(celSky)celSky.visible=ce;Z[1].visible=z<=1;")
# from zone 1 nothing of zones 3 and 4 can be seen past zone 2's cliffs (a few dozen pixels through the far gate), so they are not drawn there
rep("  z2far.visible=lo;Z[2].visible=Z[3].visible=!lo;","  z2far.visible=lo;Z[2].visible=Z[3].visible=z>=2;")
# moving about
rep("P.dust=.22;fx(['dust_1','dust_2','dust_3'],P.x,P.y+.15,P.z,.5,.45,{rise:.3})}","P.dust=.22;if(zone===2)fx3('run',P.x,P.y,P.z);else fx(['dust_1','dust_2','dust_3'],P.x,P.y+.15,P.z,.5,.45,{rise:.3})}")
rep("if(s&&s.bounce){P.vy=15.5;P.ground=false;fx(['dust_1','dust_2','dust_3'],P.x,P.y+.3,P.z,1,.4)}else{if(!wasG)fx(['dust_1','dust_2','dust_3'],P.x,P.y+.2,P.z,.7,.35);P.vy=0;P.ground=true;P.coy=.12}",
    "if(s&&s.bounce){P.vy=15.5;P.ground=false;if(zone===2)fx3('bounce',P.x,P.y,P.z);else fx(['dust_1','dust_2','dust_3'],P.x,P.y+.3,P.z,1,.4)}else{if(!wasG){if(zone===2)fx3('land',P.x,P.y,P.z);else fx(['dust_1','dust_2','dust_3'],P.x,P.y+.2,P.z,.7,.35)}P.vy=0;P.ground=true;P.coy=.12}")
rep("    if(P.y<-8)respawn();\n","    if(zone===2&&z3)water3(dt);\n    if(P.y<-8)respawn();\n")
rep("fx(['poof_1','poof_2','poof_3'],e.x,e.y+.6,e.z,1.6,.45);P.vy=8.5}","if(zone===2)fx3('poof',e.x,e.y+.6,e.z);else fx(['poof_1','poof_2','poof_3'],e.x,e.y+.6,e.z,1.6,.45);P.vy=8.5}")
rep("  updateZone2(dt);WIND.t.value=elapsed;updateSwirls(dt);","  updateZone2(dt);WIND.t.value=elapsed;updateZone3(dt);")
rep("  if(zone===1&&z2){const cp=Math.cos(pitch),sx=Math.sin(Y)*cp,sy=Math.sin(pitch),sz=Math.cos(Y)*cp;let free=dist;for(let t=1;t<=dist+.3;t+=.35)if(z2.solidAt(camT.x+sx*t,camT.y+sy*t,camT.z+sz*t)){free=Math.max(2.3,t-.6);break}",
    "  const solidAt=zone===1&&z2?z2.solidAt:zone===2&&z3?solidAt3:null;   // the camera is pulled in rather than pushed through a cliff\n  if(solidAt){const cp=Math.cos(pitch),sx=Math.sin(Y)*cp,sy=Math.sin(pitch),sz=Math.cos(Y)*cp;let free=dist;for(let t=1;t<=dist+.3;t+=.35)if(solidAt(camT.x+sx*t,camT.y+sy*t,camT.z+sz*t)){free=Math.max(2.3,t-.6);break}")
rep("coinsGot++;$('#coinN').textContent=`${coinsGot} / ${COINS.length}`;","coinsGot++;FACE3.happy=.6;$('#coinN').textContent=`${coinsGot} / ${COINS.length}`;")
# cel Pip's face: drawings instead of modelled eyes
rep("part(sph,FC.cream,head,sg*.21,.13,.13,.17,.12,.15);part(sph,FC.ink,head,sg*.125,.28,.275,.052,.076,.032);part(sph,FC.white,head,sg*.125+.016,.31,.3,.017,.021,.012)}",
    "part(sph,FC.cream,head,sg*.21,.13,.13,.17,.12,.15);if(style!=='cel'){part(sph,FC.ink,head,sg*.125,.28,.275,.052,.076,.032);part(sph,FC.white,head,sg*.125+.016,.31,.3,.017,.021,.012)}}")
rep("  const tail=new THREE.Group();tail.position.set(0,.45,-.25);rig.add(tail);",
    "  if(style==='cel'){   // cel Pip's eyes are flat drawings on a patch of his head, swapped to make him blink and glance about (see faceTex3)\n    FACE3.tex=faceTex3();const fg=new THREE.SphereGeometry(1,14,10,PI/2-.8,1.6,.55,1.45);\n    const fm=new THREE.Mesh(fg,painted(new THREE.MeshBasicMaterial({map:FACE3.tex,alphaTest:.5,clippingPlanes:[ink],polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})));fm.position.set(0,.24,0);fm.scale.set(.366,.316,.327);head.add(fm);FACE3.mesh=fm;count+=tris(fg)}\n  const tail=new THREE.Group();tail.position.set(0,.45,-.25);rig.add(tail);")
# test hooks
rep(",HIDE_SPOTS,z2:()=>z2,ZO,GATES,V2,",",HIDE_SPOTS,z2:()=>z2,ZO,ZO4,Z3,WL3,GATES,V2,z3:()=>z3,L3,FX3,FACE3,faceSet,CEL,st:()=>({zone,style:pipStyle,yaw,pitch,elapsed}),tip:()=>curTip&&curTip.t,")
rep("dbg:{scene,renderer,camera,THREE,Z,CH2,render,groundAt,blocked,setZone,zoneOf,COINS,EN,CALL,LIGHTS2,IMG,PSU,solids}","dbg:{scene,renderer,camera,THREE,Z,CH2,render,groundAt,blocked,setZone,zoneOf,COINS,EN,CALL,LIGHTS2,IMG,PSU,solids,grassAt,sandH,solidAt3,CULL,HDR,M_CFIN,SAFE,say}")

# ---------- 5. zone 4 seen from zone 3: a simple stand-in until Pip is nearly at the gate ----------
rep("G.add(cull(canopy,'hill'),cull(trunks,'hill'))}","G.add(cull(canopy,'hill'),cull(trunks,'hill'));G.userData.canopy=canopy;G.userData.trunks=trunks}")
rep("  for(let i=0;i<6;i++){const p=pts[12+i*22];coin(p.x,hf(p.x,p.z)+.95,p.z,G)}",
"""  // From down by the sea in zone 3 only the hill's outline shows, so a plain copy stands in until Pip is nearly at the gate:
  // the same ground with far fewer corners and the same trees as simple lumps. Nothing here changes what zone 4 itself looks like.
  {const hi=new THREE.Group(),lo=new THREE.Group();for(const c of G.children.slice())if(c!==W&&c!==G.userData.trunks)hi.add(c);G.add(hi,lo);
   const lt=new THREE.PlaneGeometry(80,76,20,19);lt.rotateX(-PI/2);lt.translate(0,0,ZO4-212);const lp=lt.attributes.position,lc=[];
   for(let i=0;i<lp.count;i++){const x=lp.getX(i),z=lp.getZ(i);lp.setY(i,vy(x,z));const c=groundCol(x,z);lc.push(c[0],c[1],c[2])}
   const luv=lt.attributes.uv;for(let i=0;i<luv.count;i++)luv.setXY(i,luv.getX(i)*20,luv.getY(i)*19);lt.setAttribute('color',new THREE.Float32BufferAttribute(lc,3));lt.computeVertexNormals();
   const lm=new THREE.Mesh(lt,terr.material);lm.userData.lod=true;lo.add(lm);
   const cg=scaleUV(new THREE.SphereGeometry(1.25,7,5),3,2),cp=cg.attributes.position,cc=[];for(let i=0;i<cp.count;i++){const sh=lerp(.42,1.08,smooth(cp.getY(i)/1.25*.62+.52));cp.setY(i,cp.getY(i)*.86);cc.push(sh,sh,sh*.96)}cg.setAttribute('color',new THREE.Float32BufferAttribute(cc,3));
   const can=G.userData.canopy,cl=new THREE.InstancedMesh(cg,can.material,can.count);cl.instanceMatrix=can.instanceMatrix;cl.instanceColor=can.instanceColor;cl.userData.lod=true;lo.add(cl);
   z4lod=detail=>{if(detail&&!hi.visible)sun.shadow.needsUpdate=true;hi.visible=detail;lo.visible=!detail};z4lod(true)}
  for(let i=0;i<6;i++){const p=pts[12+i*22];coin(p.x,hf(p.x,p.z)+.95,p.z,G)}""")
rep("let pondMat=null,envT=null;","let pondMat=null,envT=null,z4lod=null;")
