# Builds index.html from the published base (work4/index.base.html) + the zone 4 source in work4/src. Never touches zones 1-3 code beyond the few shared hooks listed here.
import re,sys
B='/home/claude/clover/work4/';s=open(B+'index.base.html').read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    if c<1 or (n and c!=n):raise SystemExit(f'PATCH FAILED ({c} matches): {a[:90]}')
    s=s.replace(a,b)
src=''.join(open(B+'src/'+f).read()+'\n' for f in ['10_land.js','20_mat.js','30_veg.js','40_build.js','45_set.js','50_frame.js'])
a=s.index('function buildZone4(){');b=s.index('// light for each zone:');s=s[:a]+src+s[b:]
# the old little hill lives on only as zone 2's far-away PS1 stand-in
rep('function hf(x,z){let h=baseH(x,z);','function hfOld(x,z){let h=baseH(x,z);')
a=s.index("// the hill, from the same height formula zone 4 really uses");b=s.index("z2.millY=wy+6.7}");s=s[:a]+s[a:b].replace('hf(','hfOld(')+s[b:]
rep('SUN4=new THREE.Vector3(.74,.58,.34).normalize()','SUN4=new THREE.Vector3(.78,.47,.36).normalize()')
rep("const FOGA='#include <fog_fragment>\\n#ifdef DOFA\\ngl_FragColor.a=1.-smoothstep(30.,125.,1./gl_FragCoord.w);\\n#endif';","const FOGA='#include <fog_fragment>\\n#ifdef DOFA\\ngl_FragColor.a=uInv>.5?1./(1.+.125/gl_FragCoord.w):1.-smoothstep(30.,125.,1./gl_FragCoord.w);\\n#endif';")
rep('const BOUNDS=[[-21,21],[-47.2,47.2],[-47,49.6],[-38,38]]','const BOUNDS=[[-21,21],[-47.2,47.2],[-47,49.6],[-72,72]]')
rep('P.z=clamp(P.z,ZO4-247,11)','P.z=clamp(P.z,GATES[2]-147,11)')
rep('if(s.fn(x,z)>t||s.fn(x+q,z)>t||s.fn(x-q,z)>t||s.fn(x,z+q)>t||s.fn(x,z-q)>t)return true','const f=s.wfn||s.fn;if(f(x,z)>t||f(x+q,z)>t||f(x-q,z)>t||f(x,z+q)>t||f(x,z-q)>t)return true')
rep("const m=z===3,c=z===2,d=m?SUN4:c?SUN3:SUN0,ctr=[0,8,ZO4-212],half=43,","const m=z===3,c=z===2,d=m?SUN4:c?SUN3:SUN0,ctr=[0,9,GATES[2]-34],half=40,")
rep("lights(3);pond.visible=false;","lights(3);Z4.tick(0);Z4.assign(cubeCam,2,0);pond.visible=false;Z4.noShadow=false;")
rep("()=>`Zone 4, Real 3D Hilltop. Real light, soft shadows and a reflecting pond: about ${zoneTris[3].toLocaleString()} triangles.`","()=>`Zone 4, Real 3D Hilltop. This is how games are built today: about ${Math.round(zoneTris[3]/1e6)} million triangles stand in this valley, and the game picks about 1.5 million of them to draw each frame.`")
rep("['Real 3D Hilltop','Real light, shadows and reflections',zoneTris[3]]","['Real 3D Hilltop','Real light, real reflections, and far trees that are pictures again',zoneTris[3]]")
rep("star.m.position.y=hf(4.5,ZO4-212)+1.8+Math.sin(elapsed*2)*.15","star.m.position.y=Z4.star.y+Math.sin(elapsed*2)*.15")
rep("skyG.position.set(camera.position.x,0,camera.position.z);updateCull();","skyG.position.set(camera.position.x,0,camera.position.z);updateCull();Z4.tick(dt);")
rep("function render(){\n  renderer.info.reset();","function render(){\n  Z4.last=renderer.info.render.triangles;renderer.info.reset();Z4.pre();")
rep("else if(zone===3&&HDR.rt)renderHDR();","else if(zone===3&&HDR.rt)renderHDR4();")
rep(".concat([loadPip4()])",".concat([loadPip4(),loadZ4()])")
rep("Z.forEach((g,i)=>zoneTris[i]=countZone(g));","Z.forEach((g,i)=>zoneTris[i]=countZone(g));zoneTris[3]=Z4.held;")
rep("dbg:{UNST,","dbg:{Z4,Z4U,L4,water4,hv,UNST,")
rep("const HC={x:0,z:ZO4-215},PD={x:-12,z:ZO4-199,r:5};","const HC={x:0,z:ZO4-215},PD={x:-12,z:ZO4-199,r:5};   // the old zone 4 hill, kept for zone 2's far view of it")
open('/home/claude/clover/index.html','w').write(s);print('built',len(s))
