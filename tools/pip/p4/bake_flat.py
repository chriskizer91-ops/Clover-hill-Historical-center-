# bake the sculpt onto the game model: colour, normal (bumps) and ambient-occlusion maps
import numpy as np,time,sdf,paint
from PIL import Image
from lowmesh import grad
R=1024
t0=time.time()
L=np.load('low.npz');v0=L['v'];vm=L['vm'];F=L['ind'].astype(np.int64);UV=L['uv'].astype(np.float32)
V=v0[vm].astype(np.float32)
base=lambda q:sdf.sdf(q,False);hi=lambda q:sdf.sdf(q,False)
N=grad(lambda q:sdf.batched(base,q),V)
print('verts',len(V),'tris',len(F))
# --- per-vertex soft shadowing from big shapes (head over scarf, arm against body): rays from each corner
def hemi(n,k):
    rng=np.random.default_rng(7);u=rng.random((k,2));r=np.sqrt(u[:,0]);ph=2*np.pi*u[:,1];d=np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u[:,0])],1).astype(np.float32);return d
D=hemi(None,40)
def vertAO(P,Nn):
    ao=np.zeros(len(P),np.float32)
    up=np.where(np.abs(Nn[:,1:2])<.9,np.array([[0,1,0]],np.float32),np.array([[1,0,0]],np.float32))
    T=np.cross(up,Nn);T/=np.linalg.norm(T,axis=1,keepdims=True);B=np.cross(Nn,T)
    for d in D:
        dirv=T*d[0]+B*d[1]+Nn*d[2];q=P+Nn*.012;tr=np.zeros(len(P),np.float32);hit=np.zeros(len(P),bool);act=np.ones(len(P),bool)
        for s in range(22):
            idx=np.nonzero(act)[0]
            if len(idx)==0:break
            dd=sdf.batched(base,q[idx]+dirv[idx]*tr[idx,None])
            h=dd<.0015;hit[idx[h]]=True;tr[idx]+=np.maximum(dd,.004);act[idx[h|(tr[idx]>.4)]]=False
        ao+=np.where(hit,1-np.clip(tr/.4,0,1)**.5,0)
    return 1-ao/len(D)
aoV=vertAO(V,N);print('vertex AO',time.time()-t0)
# --- which texel belongs to which triangle
tid=np.full((R,R),-1,np.int64);bary=np.zeros((R,R,3),np.float32)
P2=UV*R;P2[:,1]=(1-UV[:,1])*R
for i,(a,b,c) in enumerate(F):
    A,Bp,C=P2[a],P2[b],P2[c];x0=int(np.floor(min(A[0],Bp[0],C[0])-1));x1=int(np.ceil(max(A[0],Bp[0],C[0])+1));y0=int(np.floor(min(A[1],Bp[1],C[1])-1));y1=int(np.ceil(max(A[1],Bp[1],C[1])+1))
    x0=max(x0,0);y0=max(y0,0);x1=min(x1,R-1);y1=min(y1,R-1)
    xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
    den=(Bp[1]-C[1])*(A[0]-C[0])+(C[0]-Bp[0])*(A[1]-C[1])
    if abs(den)<1e-12:continue
    l0=((Bp[1]-C[1])*(xs-C[0])+(C[0]-Bp[0])*(ys-C[1]))/den;l1=((C[1]-A[1])*(xs-C[0])+(A[0]-C[0])*(ys-C[1]))/den;l2=1-l0-l1
    e=-.02;m=(l0>=e)&(l1>=e)&(l2>=e)
    if not m.any():continue
    yy=(ys[m]-.5).astype(int);xx=(xs[m]-.5).astype(int);tid[yy,xx]=i;bary[yy,xx]=np.stack([l0[m],l1[m],l2[m]],1)
print('raster',time.time()-t0,(tid>=0).mean())
ys,xs=np.nonzero(tid>=0);T=tid[ys,xs];W=bary[ys,xs];W=np.clip(W,0,1);W/=W.sum(1,keepdims=True)
fa=F[T];p=np.einsum('ki,kij->kj',W,V[fa]);n=np.einsum('ki,kij->kj',W,N[fa]);n/=np.linalg.norm(n,axis=1,keepdims=True)
ao_lo=np.einsum('ki,ki->k',W,aoV[fa])
# --- find the sculpt's surface along the game model's normal
q=p.copy();tot=np.zeros(len(q),np.float32)
for it in range(6):
    d=sdf.batched(hi,q);d=np.clip(d,-.01,.01);q-=n*d[:,None];tot+=d
ok=np.abs(sdf.batched(hi,q))<.002
q=np.where(ok[:,None],q,p);print('project',time.time()-t0,ok.mean())
nh=grad(lambda z:sdf.batched(hi,z),q,.0006)
_,lab=sdf.batched(lambda z:sdf.sdf(z,False,True),q)
# tiny dents: how buried each spot is among its neighbours
aom=np.ones(len(q),np.float32)
for dl,wt in[(.003,.5),(.006,.3),(.012,.2),(.024,.12)]:
    dd=sdf.batched(hi,q+nh*dl);aom-=wt*np.clip((dl-dd)/dl,0,1)
aom=np.clip(aom,0,1);ao=ao_lo*aom**.8
print('normals+ao',time.time()-t0)
# --- tangent-space normal, written the way three.js reads it (frame from the uv gradients)
pa,pb,pc=V[F[:,0]],V[F[:,1]],V[F[:,2]];ua,ub,uc=UV[F[:,0]],UV[F[:,1]],UV[F[:,2]]
e1=pb-pa;e2=pc-pa;d1=ub-ua;d2=uc-ua;fn=np.cross(e1,e2);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
# surface gradients of u and v on each triangle
G=np.stack([e1,e2],1)  # (t,2,3)
M=np.stack([d1,d2],1)  # (t,2,2): rows = (du,dv) for e1,e2
# p = pa + a*e1 + b*e2 ; [du dv] = [a b] M  -> grad u,v from pseudo-inverse
Gt=np.linalg.pinv(G)    # (t,3,2)
Minv=np.linalg.inv(M+np.eye(2)*1e-12)
J=np.einsum("tij,tjk->tik",Gt,M)  # (t,3,2): columns = grad u, grad v (in plane)
gu=J[T,:,0];gv=J[T,:,1]
Tn=gu-n*np.einsum('ij,ij->i',gu,n)[:,None];Bn=gv-n*np.einsum('ij,ij->i',gv,n)[:,None]
sc=1/np.sqrt(np.maximum(np.einsum('ij,ij->i',Tn,Tn),np.einsum('ij,ij->i',Bn,Bn)))
Mx=np.stack([Tn*sc[:,None],Bn*sc[:,None],n],2)  # columns
m=np.linalg.solve(Mx,nh[:,:,None])[:,:,0];m/=np.linalg.norm(m,axis=1,keepdims=True);m[:,2]=np.maximum(m[:,2],.05);m/=np.linalg.norm(m,axis=1,keepdims=True)
# --- colour
col,rough,metal=paint.paint(q,nh,lab)
print('paint',time.time()-t0)
def img(vals,ch,fill):
    o=np.zeros((R,R,ch),np.float32);o[:]=fill;o[ys,xs]=vals.reshape(len(ys),ch);return o
filled=np.zeros((R,R),bool);filled[ys,xs]=True
def dilate(o,mask,it=12):
    o=o.copy();mk=mask.copy()
    for _ in range(it):
        acc=np.zeros_like(o);cnt=np.zeros(mk.shape,np.float32)
        for dy,dx in[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)]:
            s=np.roll(np.roll(o,dy,0),dx,1);sm=np.roll(np.roll(mk,dy,0),dx,1);acc+=s*sm[:,:,None];cnt+=sm
        new=(~mk)&(cnt>0);o[new]=acc[new]/cnt[new][:,None];mk=mk|new
    return o
C=dilate(img(col,3,0),filled);Nm=dilate(img(m*.5+.5,3,.5),filled);O=dilate(img(np.stack([ao,rough,metal],1),3,1),filled)
Image.fromarray((np.clip(C,0,1)*255+.5).astype(np.uint8)).save('pip4_color.png')
Image.fromarray((np.clip(Nm,0,1)*255+.5).astype(np.uint8)).save('pip4_normal.png')
Image.fromarray((np.clip(O,0,1)*255+.5).astype(np.uint8)).save('pip4_orm.png')
np.savez('baked.npz',V=V,N=N,F=F,UV=UV,aoV=aoV)
print('done',time.time()-t0)
bad=m[:,2]<.8;print('bad frac',bad.mean())
print('dot nh n bad',np.percentile(np.einsum('ij,ij->i',nh[bad],n[bad]),[5,50,95]))
print('dot nh n good',np.percentile(np.einsum('ij,ij->i',nh[~bad],n[~bad]),[5,50,95]))
ff=fn[T];print('dot n fn bad',np.percentile(np.einsum('ij,ij->i',ff[bad],n[bad]),[5,50,95]))
print('det sc bad',np.percentile(sc[bad],[5,50,95]),'good',np.percentile(sc[~bad],[5,50,95]))
tb=np.abs(np.einsum('ij,ij->i',Tn,Bn))/np.linalg.norm(Tn,axis=1)/np.linalg.norm(Bn,axis=1);print('TB cos bad',np.percentile(tb[bad],[5,50,95]),'good',np.percentile(tb[~bad],[5,50,95]))
print('proj ok bad',ok[bad].mean())
