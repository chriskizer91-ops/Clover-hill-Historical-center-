import sdf,numpy as np,json,sys,time
from skimage.measure import marching_cubes
h=float(sys.argv[1]) if len(sys.argv)>1 else .008
hi=len(sys.argv)>2 and sys.argv[2]=='hi'
lo=np.array([-.5,-.01,-.56]);hiB=np.array([.5,1.42,.36])
n=np.ceil((hiB-lo)/h).astype(int)+1
xs=[lo[i]+np.arange(n[i])*h for i in range(3)]
G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
t=time.time();d=sdf.batched(lambda q:sdf.sdf(q,hi),G).reshape(n);print('eval',time.time()-t,n)
v,f,nn,_=marching_cubes(d,0,spacing=(h,h,h));v+=lo
_,lab=sdf.batched(lambda q:sdf.sdf(q,False,True),v.astype(np.float32))
C={0:(240,138,44),1:(240,138,44),2:(240,138,44),3:(240,138,44),4:(90,52,36),5:(240,138,44),6:(122,74,42),7:(70,40,25),8:(220,170,60),9:(31,163,154),10:(130,80,45),11:(110,65,38),12:(40,25,20),13:(30,20,15),14:(230,120,40),15:(251,231,198),16:(240,130,40)}
col=np.array([C[int(l)] for l in lab])/255
json.dump({'pos':np.round(v,4).ravel().tolist(),'idx':f.ravel().tolist() ,'col':np.round(col,3).ravel().tolist()},open('/home/claude/clover/test/mesh.json','w'))
print('tris',len(f))
