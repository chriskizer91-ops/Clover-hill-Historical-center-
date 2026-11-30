# the game model: the sculpt without its fine detail, simplified, then unwrapped for its pictures (as pipwork/p4/lowmesh.py)
import bsdf,numpy as np,time,sys,xatlas,fast_simplification
from skimage.measure import marching_cubes
def grid_mc(fn,lo,hi,h):
    n=np.ceil((hi-lo)/h).astype(int)+1;xs=[lo[i]+np.arange(n[i])*h for i in range(3)]
    G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    d=bsdf.batched(fn,G).reshape(n);v,f,_,_=marching_cubes(d,0,spacing=(h,h,h));return (v+lo).astype(np.float32),f.astype(np.int64)
def grad(fn,p,e=.0006):
    E=np.eye(3,dtype=np.float32)*e;g=np.stack([fn(p+E[i])-fn(p-E[i]) for i in range(3)],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def low(target,h=.0035,eyes=True):
    v,f=grid_mc(lambda q:bsdf.sdf(q,False,eyes=eyes),bsdf.LO,bsdf.HI,h)
    v2,f2=fast_simplification.simplify(v,f.astype(np.int32),target_count=target);return v2.astype(np.float32),f2.astype(np.int64)
if __name__=='__main__':
    t=time.time();v,f=low(int(sys.argv[1]) if len(sys.argv)>1 else 10000);print('low tris',len(f),time.time()-t)
    atlas=xatlas.Atlas();atlas.add_mesh(v,f.astype(np.uint32));co=xatlas.ChartOptions();po=xatlas.PackOptions();po.resolution=1024;po.padding=4;po.bilinear=True
    atlas.generate(co,po);vm,ind,uv=atlas[0];print('xatlas verts',len(vm),time.time()-t)
    np.savez('out/low.npz',v=v,f=f,vm=vm,ind=ind,uv=uv)
