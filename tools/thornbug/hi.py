# the high-detail sculpt: marching cubes in chunks, only where the surface is (as pipwork/p4/hi.py)
import bsdf,numpy as np,time,sys
from skimage.measure import marching_cubes
h=float(sys.argv[1]) if len(sys.argv)>1 else .0016
LO=bsdf.LO;HI=bsdf.HI;C=40
n=np.ceil((HI-LO)/h).astype(int)+1;nc=np.ceil(n/C).astype(int)
t=time.time();V=[];Fs=[];off=0;used=0
for i in range(nc[0]):
  for j in range(nc[1]):
    for k in range(nc[2]):
      o=LO+np.array([i,j,k])*C*h;c=o+C*h/2
      if abs(bsdf.sdf(c[None].astype(np.float32))[0])>C*h*.9:continue
      xs=[o[a]+np.arange(C+1)*h for a in range(3)]
      G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
      d=bsdf.batched(lambda q:bsdf.sdf(q,True),G).reshape(C+1,C+1,C+1)
      if d.min()>0 or d.max()<0:continue
      used+=1;v,f,_,_=marching_cubes(d,0,spacing=(h,h,h));V.append((v+o).astype(np.float32));Fs.append((f+off).astype(np.uint32));off+=len(v)
  print(i,'/',nc[0],'chunks',used,'tris',sum(len(f) for f in Fs),round(time.time()-t),flush=True)
V=np.concatenate(V);F=np.concatenate(Fs)
# weld the chunk seams
key=np.round(V*1e5).astype(np.int64);u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
V=V[first];F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
print('DONE verts',len(V),'tris',len(F),'secs',round(time.time()-t))
np.savez('out/hi.npz',V=V,F=F.astype(np.uint32),h=h)
