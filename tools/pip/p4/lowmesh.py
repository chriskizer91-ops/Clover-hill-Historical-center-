import sdf,numpy as np,time,sys,xatlas,fast_simplification
from skimage.measure import marching_cubes
def grid_mc(fn,lo,hi,h):
    n=np.ceil((hi-lo)/h).astype(int)+1
    xs=[lo[i]+np.arange(n[i])*h for i in range(3)]
    G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    d=sdf.batched(fn,G).reshape(n);v,f,_,_=marching_cubes(d,0,spacing=(h,h,h));return (v+lo).astype(np.float32),f.astype(np.int64)
LO=np.array([-.5,-.01,-.56]);HI=np.array([.5,1.42,.36])
def low(target=30000,h=.0045):
    t=time.time();v,f=grid_mc(lambda q:sdf.sdf(q,False),LO,HI,h);print('mc',len(f),time.time()-t)
    v2,f2=fast_simplification.simplify(v,f.astype(np.int32),target_count=target);print('simplified',len(f2),time.time()-t)
    return v2.astype(np.float32),f2.astype(np.int64)
def grad(fn,p,e=.0006):
    E=np.eye(3,dtype=np.float32)*e;g=np.stack([fn(p+E[i])-fn(p-E[i]) for i in range(3)],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
if __name__=='__main__':
    v,f=low(int(sys.argv[1]) if len(sys.argv)>1 else 30000)
    # area
    a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).sum()/2;print('area',a)
    t=time.time();atlas=xatlas.Atlas();atlas.add_mesh(v,f.astype(np.uint32));co=xatlas.ChartOptions();po=xatlas.PackOptions();po.resolution=1024;po.padding=4;po.bilinear=True
    atlas.generate(co,po);vm,ind,uv=atlas[0];print('xatlas',time.time()-t,len(vm),atlas.utilization if hasattr(atlas,'utilization') else '')
    np.savez('low.npz',v=v,f=f,vm=vm,ind=ind,uv=uv)
