# bake the sculpt onto the game model: colour, normal (bumps) and occlusion/roughness/clear-coat maps (as pipwork/p4/bake.py)
import numpy as np,time,bsdf,paint,sys
from PIL import Image
from lowmesh import grad
R=int(sys.argv[1]) if len(sys.argv)>1 else 1024
t0=time.time()
L=np.load('out/low.npz');v0=L['v'];f0=L['f'];vm=L['vm'];F=L['ind'].astype(np.int64);UV=L['uv'].astype(np.float32)
V=v0[vm].astype(np.float32)
base=lambda q:bsdf.sdf(q,False);hi=lambda q:bsdf.sdf(q,True)
N=grad(lambda q:bsdf.batched(base,q),V)
print('verts',len(V),'tris',len(F))
def hemi(k):
    rng=np.random.default_rng(7);u=rng.random((k,2));r=np.sqrt(u[:,0]);ph=2*np.pi*u[:,1];return np.stack([r*np.cos(ph),r*np.sin(ph),np.sqrt(1-u[:,0])],1).astype(np.float32)
D=hemi(48)
def vertAO(P,Nn):   # soft shadowing from the big shapes (shell over legs and face): rays from each corner
    ao=np.zeros(len(P),np.float32);up=np.where(np.abs(Nn[:,1:2])<.9,np.array([[0,1,0]],np.float32),np.array([[1,0,0]],np.float32))
    T=np.cross(up,Nn);T/=np.linalg.norm(T,axis=1,keepdims=True);B=np.cross(Nn,T)
    for d in D:
        dirv=T*d[0]+B*d[1]+Nn*d[2];q=P+Nn*.008;tr=np.zeros(len(P),np.float32);hit=np.zeros(len(P),bool);act=np.ones(len(P),bool)
        for s in range(24):
            idx=np.nonzero(act)[0]
            if len(idx)==0:break
            dd=bsdf.batched(base,q[idx]+dirv[idx]*tr[idx,None]);h=dd<.0012;hit[idx[h]]=True;tr[idx]+=np.maximum(dd,.003);act[idx[h|(tr[idx]>.3)]]=False
        # the ground under it shades too
        gt=np.where(dirv[:,1]<-.01,-(q[:,1])/np.minimum(dirv[:,1],-.01),9);gh=(gt<.3)&~hit;hit|=gh;tr=np.where(gh,gt,tr)
        ao+=np.where(hit,1-np.clip(tr/.3,0,1)**.5,0)
    return 1-ao/len(D)
aoV=vertAO(V,N);print('vertex AO',time.time()-t0)
tid=np.full((R,R),-1,np.int64);bary=np.zeros((R,R,3),np.float32);P2=UV*R;P2[:,1]=(1-UV[:,1])*R
for i,(a,b,c) in enumerate(F):
    A,Bp,C=P2[a],P2[b],P2[c];x0=max(int(np.floor(min(A[0],Bp[0],C[0])-1)),0);x1=min(int(np.ceil(max(A[0],Bp[0],C[0])+1)),R-1);y0=max(int(np.floor(min(A[1],Bp[1],C[1])-1)),0);y1=min(int(np.ceil(max(A[1],Bp[1],C[1])+1)),R-1)
    xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);den=(Bp[1]-C[1])*(A[0]-C[0])+(C[0]-Bp[0])*(A[1]-C[1])
    if abs(den)<1e-12:continue
    l0=((Bp[1]-C[1])*(xs-C[0])+(C[0]-Bp[0])*(ys-C[1]))/den;l1=((C[1]-A[1])*(xs-C[0])+(A[0]-C[0])*(ys-C[1]))/den;l2=1-l0-l1
    e=-.02;m=(l0>=e)&(l1>=e)&(l2>=e)
    if not m.any():continue
    yy=(ys[m]-.5).astype(int);xx=(xs[m]-.5).astype(int);tid[yy,xx]=i;bary[yy,xx]=np.stack([l0[m],l1[m],l2[m]],1)
print('raster',time.time()-t0,(tid>=0).mean())
ys,xs=np.nonzero(tid>=0);T=tid[ys,xs];W=bary[ys,xs];W=np.clip(W,0,1);W/=W.sum(1,keepdims=True)
fa=F[T];p=np.einsum('ki,kij->kj',W,V[fa]);n=np.einsum('ki,kij->kj',W,N[fa]);n/=np.linalg.norm(n,axis=1,keepdims=True)
ao_lo=np.einsum('ki,ki->k',W,aoV[fa])
q=p.copy()
for it in range(6):d=bsdf.batched(hi,q);d=np.clip(d,-.01,.01);q-=n*d[:,None]
ok=np.abs(bsdf.batched(hi,q))<.002;q=np.where(ok[:,None],q,p);print('project',time.time()-t0,ok.mean())
nh=grad(lambda z:bsdf.batched(hi,z),q,.0005)
_,lab=bsdf.batched(lambda z:bsdf.sdf(z,False,True),q)
aom=np.ones(len(q),np.float32)
for dl,wt in[(.002,.5),(.004,.3),(.008,.2),(.016,.12)]:
    dd=bsdf.batched(hi,q+nh*dl);aom-=wt*np.clip((dl-dd)/dl,0,1)
aom=np.clip(aom,0,1);ao=ao_lo*aom**.8
print('normals+ao',time.time()-t0)
pa,pb,pc=V[F[:,0]],V[F[:,1]],V[F[:,2]];ua,ub,uc=UV[F[:,0]],UV[F[:,1]],UV[F[:,2]]
G=np.stack([pb-pa,pc-pa],1);M=np.stack([ub-ua,uc-ua],1);J=np.einsum("tij,tjk->tik",np.linalg.pinv(G),M)
gu=J[T,:,0];gv=J[T,:,1]
Tn=gu-n*np.einsum('ij,ij->i',gu,n)[:,None];Bn=gv-n*np.einsum('ij,ij->i',gv,n)[:,None]
sc=1/np.sqrt(np.maximum(np.einsum('ij,ij->i',Tn,Tn),np.einsum('ij,ij->i',Bn,Bn)))
Mx=np.stack([Tn*sc[:,None],Bn*sc[:,None],n],2)
m=np.linalg.solve(Mx,nh[:,:,None])[:,:,0];m/=np.linalg.norm(m,axis=1,keepdims=True);m[:,2]=np.maximum(m[:,2],.05);m/=np.linalg.norm(m,axis=1,keepdims=True)
P=paint.Painter(v0,f0);col,rough,coat=paint.paint(P,q,nh,lab)
# the plate lines are inked into the paint too, like his drawings
sh=lab==bsdf.LBL['shell']
if sh.any():
    ink=np.zeros(sh.sum(),np.float32)
    for gd,mk in bsdf.grooves(q[sh]):ink=np.maximum(ink,mk*np.exp(-(gd/.006)**2))
    col[sh]*=(1-.45*ink)[:,None];rough[sh]+=.15*ink
print('paint',time.time()-t0)
def img(vals,ch,fill):
    o=np.zeros((R,R,ch),np.float32);o[:]=fill;o[ys,xs]=vals.reshape(len(ys),ch);return o
filled=np.zeros((R,R),bool);filled[ys,xs]=True
def dilate(o,mask,it=10):
    o=o.copy();mk=mask.copy()
    for _ in range(it):
        acc=np.zeros_like(o);cnt=np.zeros(mk.shape,np.float32)
        for dy,dx in[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)]:
            s=np.roll(np.roll(o,dy,0),dx,1);sm=np.roll(np.roll(mk,dy,0),dx,1);acc+=s*sm[:,:,None];cnt+=sm
        new=(~mk)&(cnt>0);o[new]=acc[new]/cnt[new][:,None];mk=mk|new
    return o
C=dilate(img(col,3,0),filled);Nm=dilate(img(m*.5+.5,3,.5),filled);O=dilate(img(np.stack([ao,rough,coat],1),3,1),filled)
Image.fromarray((np.clip(C,0,1)*255+.5).astype(np.uint8)).save('out/bug4_color.png')
Image.fromarray((np.clip(Nm,0,1)*255+.5).astype(np.uint8)).save('out/bug4_normal.png')
Image.fromarray((np.clip(O,0,1)*255+.5).astype(np.uint8)).save('out/bug4_orm.png')
np.savez('out/baked.npz',V=V,N=N,F=F,UV=UV,aoV=aoV)
print('done',time.time()-t0)
