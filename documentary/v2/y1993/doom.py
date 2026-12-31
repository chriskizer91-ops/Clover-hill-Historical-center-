"""Talks to the engine: Engine().draw() gives one picture of 320 x 200 palette numbers and what it cost."""
import os,json,subprocess,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); META=json.load(open(HERE+'/data/meadow.json')) if os.path.exists(HERE+'/data/meadow.json') else {}
def make():
    e,s=HERE+'/build/engine',HERE+'/engine.cpp'
    if not os.path.exists(e) or os.path.getmtime(e)<os.path.getmtime(s): os.makedirs(HERE+'/build',exist_ok=True); subprocess.run(['g++','-O2','-std=c++17','-o',e,s],check=True)
    w=HERE+'/data/meadow.wad'
    if not os.path.exists(w) or max(os.path.getmtime(HERE+'/'+f) for f in ('build.py','art.py','level.py'))>os.path.getmtime(w):
        subprocess.run(['python3',HERE+'/build.py'],check=True); META.update(json.load(open(HERE+'/data/meadow.json')))
    return e
class Engine:
    def __init__(s):
        s.p=subprocess.Popen([make(),HERE+'/data/meadow.wad'],stdin=subprocess.PIPE,stdout=subprocess.PIPE); w=open(HERE+'/data/meadow.wad','rb').read(); n,o=np.frombuffer(w[4:12],'<i4')
        for i in range(n):
            q=w[o+16*i:o+16*i+16]
            if q[8:15]==b'PLAYPAL': a=int.from_bytes(q[:4],'little'); s.pal=w[a:a+768]
        s.say('anim wall SAIL0 8 6','anim wall SAIR0 8 6','anim flat WATER1 4 8')
    def say(s,*l): s.p.stdin.write(('\n'.join(l)+'\n').encode())
    def level(s,name): s.map=META['maps'][name]; s.say('whole %d'%(not s.map['pines']),'map '+name,'sky '+s.map['sky'])
    def scene(s,tic,cam,things): s.say('tic %d'%tic,'cam %.5f %.5f %.5f %.6f'%tuple(cam),'things',*('t %s %s %.4f %.4f %.4f %.4f %d'%tuple(t) for t in things))
    def draw(s,limit=None,ghost=-1):
        s.say('limit %d %d'%(limit if limit is not None else -1,ghost),'draw'); s.p.stdin.flush(); l=s.p.stdout.readline()
        if not l: raise SystemExit('the engine stopped')
        return np.frombuffer(s.p.stdout.read(64000),np.uint8).reshape(200,320),json.loads(l)
    def close(s): s.p.stdin.close(); s.p.wait()
    def save(s,a,fn): im=Image.fromarray(a); im.putpalette(s.pal); im.save(fn,optimize=False)
def still(l): return [(n,'A',x,y,z,270,0) for n,x,y,z in l]
