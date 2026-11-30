import numpy as np,bsdf,paint,json,time
from lowmesh import grad
t=time.time();L=np.load('out/low.npz');v=L['v'];f=L['f']
P=paint.Painter(v,f);print('views',time.time()-t)
# denser test points: subdivide by using a finer MC
from lowmesh import grid_mc
vv,ff=grid_mc(lambda q:bsdf.sdf(q,False),bsdf.LO,bsdf.HI,.004)
n=grad(lambda q:bsdf.batched(lambda z:bsdf.sdf(z,False),q),vv)
_,lab=bsdf.batched(lambda q:bsdf.sdf(q,False,True),vv)
c,r,co=paint.paint(P,vv,n,lab);print('paint',time.time()-t)
json.dump({'pos':np.round(vv,4).ravel().tolist(),'idx':ff.ravel().tolist(),'col':np.round(paint.s2l(c),3).ravel().tolist()},open('/home/claude/clover/test/bugmesh.json','w'))
