import bsdf,numpy as np,json,sys,time
from skimage.measure import marching_cubes
h=float(sys.argv[1]) if len(sys.argv)>1 else .006
hi=len(sys.argv)>2 and sys.argv[2]=='hi'
lo=bsdf.LO;hiB=bsdf.HI;n=np.ceil((hiB-lo)/h).astype(int)+1
xs=[lo[i]+np.arange(n[i])*h for i in range(3)]
G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
t=time.time();d=bsdf.batched(lambda q:bsdf.sdf(q,hi),G).reshape(n);print('eval',time.time()-t,n)
v,f,nn,_=marching_cubes(d,0,spacing=(h,h,h));v+=lo
_,lab=bsdf.batched(lambda q:bsdf.sdf(q,False,True),v.astype(np.float32))
C=[(47,107,58),(242,140,40),(120,100,50),(50,80,45),(255,210,63),(40,70,40),(150,90,70),(130,80,45),(120,72,40),(80,50,30)]
col=np.array([C[int(l)] for l in lab])/255
print('bbox',v.min(0),v.max(0))
json.dump({'pos':np.round(v,4).ravel().tolist(),'idx':f.ravel().tolist() ,'col':np.round(col,3).ravel().tolist()},open('/home/claude/clover/test/bugmesh.json','w'))
print('tris',len(f))
