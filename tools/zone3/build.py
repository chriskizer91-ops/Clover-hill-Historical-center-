#!/usr/bin/env python3
# Zone 3 pass. Builds index.html from index.v5.html (the game as it stood after the zone 2 pass)
# + work3/z3a.js, z3b.js, z3c.js (the new zone 3) + the patches below. Never touches work2/.
import re,sys,subprocess
ROOT='/home/claude/clover/'
s=open(ROOT+'index.v5.html').read()
z3=''.join(open(ROOT+'work3/'+f).read() for f in ['z3a.js','z3b.js','z3c.js'])
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    assert n==cnt,('patch target count',n,a[:110])
    s=s.replace(a,b)
def between(a,b,new):
    global s
    assert s.count(a)==1,('between start',s.count(a),a[:80])
    i=s.index(a);j=s.index(b,i)
    s=s[:i]+new+s[j:]
def section(a,b):
    i=s.index(a);j=s.index(b,i);return i,j

# ---------- 1. zone 4 gets its own offset ----------
rep("// Zone 2 grew from 50 to 100 long, so everything in zones 3 and 4 sits ZO further along. Change ZO and they all move together.\nconst ZO=-50;\n","// Zone 2 grew from 50 to 100 long, so zone 3 starts ZO further along.\nconst ZO=-50;\n// Zone 3 then grew from 63.5 to 110 long, so zone 4 (and zone 3's old terrace, which leads into it) sits another 46.5 beyond that. Change ZO4 and they move together.\nconst ZO4=ZO-46.5;\n")
rep("sun.position.set(30,60,ZO-190);sun.target.position.set(0,8,ZO-212);","sun.position.set(30,60,ZO4-190);sun.target.position.set(0,8,ZO4-212);")
rep("const CHECK=[[0,0,8],[0,0,-64],[0,0,ZO-114],[0,0,ZO-178]];","const CHECK=[[0,0,8],[0,0,-64],[0,0,ZO-114],[0,0,ZO4-178]];")
rep("const GATES=[-61,ZO-111,ZO-174.5];","const GATES=[-61,ZO-111,ZO4-174.5];")
rep("const BOUNDS=[[-21,21],[-47.2,47.2],[-21,21],[-38,38]]","const BOUNDS=[[-21,21],[-47.2,47.2],[-47,49.6],[-38,38]]")
rep("const HC={x:0,z:ZO-215},PD={x:-12,z:ZO-199,r:5};","const HC={x:0,z:ZO4-215},PD={x:-12,z:ZO4-199,r:5};")
# the whole zone 4 section: every ZO becomes ZO4
i,j=section("/* ---------------- Zone 4: Real 3D Hilltop ---------------- */","/* ---------------- sky ---------------- */")
z4=s[i:j]
n_before=len(re.findall(r'\bZO\b',z4))
z4=re.sub(r'\bZO\b','ZO4',z4)
s=s[:i]+z4+s[j:]
print('zone 4 section: ZO -> ZO4 in',n_before,'places')
rep("const BOXES={pines:[-15,7,ZO4-172,15,15,ZO4-144],cel:[-22,0,ZO4-175,22,8.5,ZO4-111],hill:[-40,6,ZO4-250,40,26,ZO4-174]};",
    "const BOXES={pines:[-15,7,ZO4-172,15,16,ZO4-144],hill:[-40,6,ZO4-250,40,26,ZO4-174]};")
# the dice: zone 4 always started its rolls from these two numbers (they used to be left over from zone 3's rolls)
rep("function buildZone4(){\n","function buildZone4(){\n  seed=1456357957;seed2=-676706014;   // the dice start where they always started here, so zone 4 comes out exactly as before\n")
rep("P.z=clamp(P.z,ZO-247,11)}","P.z=clamp(P.z,ZO4-247,11)}")
rep("star.m.position.y=hf(4.5,ZO-212)+1.8","star.m.position.y=hf(4.5,ZO4-212)+1.8")

# ---------- 2. zone 2's far-away stand-in for zones 3 and 4 follows the new layout ----------
a="   bx(-22,22,ZO-111,ZO-141.5,0,-2,g1,r1);bx(-22,22,ZO-141.5,ZO-174.5,7.2,0,hazeMix(g1,.1),hazeMix(r1,.1));\n"
b="""   bx(-22,14,ZO-111,ZO-153,0,-2,g1,r1);bx(-22,17,ZO-165,ZO4-141.5,0,-2,g1,r1);bx(-22,22,ZO4-141.5,ZO4-174.5,7.2,0,hazeMix(g1,.1),hazeMix(r1,.1));
   {const w0=hazeMix([.16,.5,.86],.1),y=-.8;quad([-22,y,ZO-111],[22,y,ZO-111],[-22,y,ZO4-141.5],[22,y,ZO4-141.5],w0,w0,w0,w0)}   // the sea between them
"""
rep(a,b)
i,j=section("   for(const [x,z,h] of[[0,-126,1.2],[3.5,-129.5,2.4]","  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(B.p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(B.u,2));g.setAttribute('color',new THREE.Float32BufferAttribute(B.c,3));g.setIndex(B.ix);\n  const lom=")
blk=s[i:j];n2=len(re.findall(r'\bZO\b',blk));blk=re.sub(r'\bZO\b','ZO4',blk);s=s[:i]+blk+s[j:]
print('zone 2 far stand-in: ZO -> ZO4 in',n2,'places')
rep("const m=new THREE.Mesh(gg,lom);m.position.set(0,z2.millY,ZO-218+2.9);far.add(m);z2.sails=m}","const m=new THREE.Mesh(gg,lom);m.position.set(0,z2.millY,ZO4-218+2.9);far.add(m);z2.sails=m}")

# ---------- 3. the new zone 3 ----------
between("/* ---------------- Zone 3: Cel-Shaded Pillars ---------------- */","/* ---------------- Zone 4: Real 3D Hilltop ---------------- */",z3)

exec(open(ROOT+'work3/patches.py').read())

left=[m.start() for m in re.finditer(r'\bZO\b',s)]
print('ZO still used in',len(left),'places:',sorted(set(s[max(0,p-28):p+12].replace('\n',' ') for p in left))[:40])
open(ROOT+'index.html','w').write(s)
print('index.html',len(s),'bytes')
subprocess.run(['sh',ROOT+'refresh.sh'],check=True)
