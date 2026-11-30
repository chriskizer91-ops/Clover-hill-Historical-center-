# Builds index.html = index.v8.html (the published game before the Thornbug models) + the Thornbug models.
# Re-runnable: always starts from index.v8.html. Run from /home/claude/clover:  python3 bugwork/build_bug.py
import sys
B='/home/claude/clover/'
s=open(B+'index.v8.html').read();js=open(B+'bugwork/bug.js').read()
def rep(a,b,count=1):
    global s
    n=s.count(a)
    if n!=count:sys.exit(f'anchor found {n} times (want {count}): {a[:90]}')
    s=s.replace(a,b)
rep('const FOX=[null,null,null,null];',js+'\nconst FOX=[null,null,null,null];')
rep('loadPip4(),loadZ4()','loadPip4(),loadZ4(),loadBug()')
rep("FOX[2]=makeTriPip()||makeFox('cel');","FOX[2]=makeTriPip()||makeFox('cel');makeBugs();")
# the enemy loop: a modelled Thornbug faces its walk and walks; the others keep picking a picture by camera angle
rep("const [dd,mir]=dirPick(e.f,e.x,e.z);setFrame(e.o,`enemy_${dd}_${Math.floor(e.t*5)%2?'walkB':'walkA'}`,mir);e.o.m.position.set(e.x,e.y,e.z);e.sh.position.set(e.x,e.y+.04,e.z);e.sh.visible=e.o.m.parent.visible;",
    "if(e.m)bugAnim(e,dt);else{const [dd,mir]=dirPick(e.f,e.x,e.z);setFrame(e.o,`enemy_${dd}_${Math.floor(e.t*5)%2?'walkB':'walkA'}`,mir)}e.o.m.position.set(e.x,e.y,e.z);e.sh.position.set(e.x,e.y+.04,e.z);e.sh.visible=e.o.m.parent.visible&&!(e.m&&e.m.kind===3);")
rep("if(P.vy<0&&P.y>e.y+.4){e.alive=false;e.o.m.visible=false;e.sh.visible=false;if(zone===2)fx3('poof',e.x,e.y+.6,e.z);else fx(['poof_1','poof_2','poof_3'],e.x,e.y+.6,e.z,1.6,.45);P.vy=8.5}",
    "if(P.vy<0&&P.y>e.y+.4){e.alive=false;e.o.m.visible=false;e.sh.visible=false;bugStomp(e);P.vy=8.5}")
rep('  updateFX(dt);\n','  updateFX(dt);updateBugFX(dt);\n')
rep('const fixed=Z4.shT+rf+Z4.corr,t=Z4.assign(camera,Z4.detail?0:3,(main?Z4.T:5e5)-fixed);Z4.pred=t+Z4.shT+rf;',
    'const bt=main?bugBudget():0,fixed=Z4.shT+rf+Z4.corr+bt,t=Z4.assign(camera,Z4.detail?0:3,(main?Z4.T:5e5)-fixed);Z4.pred=t+Z4.shT+rf+bt;')
rep("for(const e of EN){if(!e.alive||e.z>-61||e.z<GATES[1])continue;const l=z2.LS(","for(const e of EN){if(!e.alive||e.m||e.z>-61||e.z<GATES[1])continue;const l=z2.LS(")
rep('dbg:{Z4,Z4U,','dbg:{BUG,Z4,Z4U,')
open(B+'index.html','w').write(s);print('ok',len(s))
