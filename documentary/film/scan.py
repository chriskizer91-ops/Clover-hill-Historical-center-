"""Looks at every picture of a film for blanks:  python3 film/scan.py out/film   (a camera inside a rock or a tree gives one flat colour)"""
import sys,os
from multiprocessing import Pool
from PIL import Image, ImageStat
def look(f): s=ImageStat.Stat(Image.open(f).convert('L').resize((64,36))); return f,s.mean[0],s.stddev[0]
if __name__=='__main__':
    d=os.path.join(sys.argv[1],'shots'); fs=[os.path.join(d,s,f) for s in sorted(os.listdir(d)) for f in sorted(os.listdir(os.path.join(d,s))) if f.endswith('.jpg')]
    with Pool(4) as p: r=p.map(look,fs,chunksize=32)
    bad=[x for x in r if x[2]<14 or x[1]<22]; print(len(r),'pictures,',len(bad),'suspicious'); out={}
    for f,m,s in bad: out.setdefault(f.split('/')[-2],[]).append(f.split('/')[-1][:5])
    for k,v in out.items(): print(' ',k,v[0],'to',v[-1],f'({len(v)})')
    sys.exit(1 if bad else 0)
