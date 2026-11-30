# zone 3 Pip: the same Pip, cut down to a few thousand flat triangles (the facets are the style), each facet painted one colour from his textures
import numpy as np,sdf,paint,struct,fast_simplification
from PIL import Image
from skimage.measure import marching_cubes
from export import BONES,weights,smooth,top4
sm=sdf.smin
def furD(D):
    fur=sm(sm(sm(D['head'],D['cheek'],.025),D['tuft'],.03),D['ear'],.035)
    bod=sm(sm(D['body'],D['arm'],.04),D['leg'],.04);bod=sm(bod,D['paw'],.025);bod=sm(bod,D['tail'],.04);return sm(fur,bod,.03)
GROUPS=[('fur',0,furD,1900,.006),('scarf',1,lambda D:D['scarf'],300,.004),('boots',2,lambda D:np.minimum(D['boot'],D['sole']),260,.004),('bag',2,lambda D:D['bag'],110,.004),
        ('strap',2,lambda D:D['strap'],120,.003),('gold',3,lambda D:D['gold'],70,.0025),('nose',4,lambda D:D['nose'],30,.003)]
LO=np.array([-.5,-.01,-.56]);HI=np.array([.5,1.42,.36])
def gsdf(fn,q):return fn(sdf.parts(q))
out=[];allV=[]
for name,mat,fn,target,h in GROUPS:
    # find where this part is (coarse look), then only work there
    hc=.02;nc=np.ceil((HI-LO)/hc).astype(int)+1;xc=[LO[i]+np.arange(nc[i])*hc for i in range(3)]
    Gc=np.stack(np.meshgrid(*xc,indexing='ij'),-1).reshape(-1,3).astype(np.float32);dc=sdf.batched(lambda q:gsdf(fn,q),Gc);inside=Gc[dc<.03]
    lo_=inside.min(0)-.03;hi_=inside.max(0)+.03
    n=np.ceil((hi_-lo_)/h).astype(int)+1;xs=[lo_[i]+np.arange(n[i])*h for i in range(3)]
    G=np.stack(np.meshgrid(*xs,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    d=sdf.batched(lambda q:gsdf(fn,q),G).reshape(n);v,f,_,_=marching_cubes(d,0,spacing=(h,h,h));v=(v+lo_).astype(np.float32)
    import trimesh
    mm=trimesh.Trimesh(v,f);mm=trimesh.util.concatenate([c for c in mm.split(only_watertight=False) if len(c.faces)>150]);v=mm.vertices.astype(np.float32);f=mm.faces
    v2,f2=fast_simplification.simplify(v,f.astype(np.int32),target_count=target,agg=9);v2=v2.astype(np.float32);f2=f2.astype(np.int64)
    if name=='strap':   # a thin ring decimates badly: build it as a band instead (around his body, in the strap's slanted plane)
        nP=sdf.SPN;c0=nP*sdf.SPD;e1=np.cross(nP,[0,0,1.0]);e1/=np.linalg.norm(e1);e2=np.cross(nP,e1);K=28;ring=[]
        for k in range(K):
            a_=2*np.pi*k/K;dr=e1*np.cos(a_)+e2*np.sin(a_);ctr=c0+np.array([0,.47,.02])-nP*(nP@np.array([0,.47,.02]));lo_r,hi_r=0.,.5
            for it in range(30):
                mid=(lo_r+hi_r)/2;pp=(ctr+dr*mid)[None].astype(np.float32);dd=sdf.ellip(pp,sdf.V(0,.47,.02),sdf.V(.252,.275,.21))[0]
                lo_r,hi_r=(mid,hi_r) if dd<0 else (lo_r,mid)
            ring.append(ctr+dr*lo_r)
        ring=np.array(ring);vs=[];fs=[]
        for k in range(K):
            p=ring[k];outn=np.cross(nP,ring[(k+1)%K]-ring[k-1]);outn/=np.linalg.norm(outn)
            if outn@(p-np.array([0,.47,.02]))<0:outn=-outn
            for w in(-.022,.022):
                for t_ in(-.002,.009):vs.append(p+nP*w+outn*t_)
        for k in range(K):
            a0=k*4;a1=((k+1)%K)*4   # 0:(-w,in) 1:(-w,out) 2:(+w,in) 3:(+w,out)
            for (i,j) in((1,3),(3,2),(2,0),(0,1)):fs+=[[a0+i,a1+i,a1+j],[a0+i,a1+j,a0+j]]
        v2=np.array(vs,np.float32);f2=np.array(fs,np.int64)
        if trimesh.Trimesh(v2,f2).volume<0:f2=f2[:,::-1]
    # face colours: paint at each facet's middle, pulled onto the true surface
    c=v2[f2].mean(1);fnrm=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);fnrm/=np.maximum(np.linalg.norm(fnrm,axis=1,keepdims=True),1e-9);fnrm[np.linalg.norm(fnrm,axis=1)<.5]=[0,0,1]
    q=c.copy()
    for it in range(4):q-=fnrm*np.clip(sdf.batched(lambda z:gsdf(fn,z),q),-.01,.01)[:,None]
    _,lab=sdf.batched(lambda z:sdf.sdf(z,False,True),q)
    if name!='fur':lab[:]={'scarf':sdf.LBL['scarf'],'boots':sdf.LBL['boot'],'bag':sdf.LBL['bag'],'strap':sdf.LBL['strap'],'gold':sdf.LBL['gold'],'nose':sdf.LBL['nose']}[name]
    else:
        bad=~np.isin(lab,paint.np.array(sdf.FURL));lab[bad]=sdf.LBL['head']
    # sample a little patch round each facet middle (his textures are busy; one colour per facet is their average)
    acc=np.zeros((len(q),3),np.float32)
    rng=np.random.default_rng(3)
    for s in range(6):
        jit=q+rng.normal(0,.012,q.shape).astype(np.float32);col,_,_=paint.paint(jit,fnrm,lab,face=False);acc+=col
    col=acc/6
    if name=='boots':col[lab==sdf.LBL['boot']]*=1;soles=c[:,1]<.022;col[soles]*=.6
    _,vlab=sdf.batched(lambda z:sdf.sdf(z,False,True),v2)
    if name!='fur':vlab[:]=lab[0]
    W=smooth(weights(v2,vlab),f2,len(v2),3);SI,SW=top4(W)
    print(name,len(v2),len(f2))
    out.append((mat,v2,f2,col,SI,SW))
lo=LO.astype(np.float32);sz=(HI-LO).astype(np.float32)
parts=[b'PIP3',struct.pack('<I',len(out)),lo.astype('<f4').tobytes(),sz.astype('<f4').tobytes()]
for mat,v,f,col,SI,SW in out:
    parts+=[struct.pack('<III',mat,len(v),len(f)),np.round((v-lo)/sz*65535).astype('<u2').tobytes(),f.astype('<u2').tobytes(),np.round(np.clip(col,0,1)*255).astype(np.uint8).tobytes(),SI.tobytes(),SW.tobytes()]
data=b''.join(parts);ck=sum(data)&0xffffffff;data+=struct.pack('<I',ck);data=struct.pack('<I',len(data))+data
W_=256;rows=(len(data)+W_*3-1)//(W_*3);buf=np.zeros(rows*W_*3,np.uint8);buf[:len(data)]=np.frombuffer(data,np.uint8)
Image.fromarray(np.concatenate([buf.reshape(rows,W_,3),np.full((rows,W_,1),255,np.uint8)],2),'RGBA').save('/home/claude/clover/assets/sw/pip3_mesh.png',optimize=True)
print('bytes',len(data),'tris',sum(len(o[2]) for o in out))
