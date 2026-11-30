# skin weights (which bone moves which part), the fur-shell mesh, and packing everything into one lossless PNG
import numpy as np,sdf,paint,struct,fast_simplification,zlib
from PIL import Image
from lowmesh import grad
LB=sdf.LBL
# bones: name, parent, head position (Pip stands on y=0, faces +z, his left is +x)
BONES=[('root',-1,(0,0,0)),('hips',0,(0,.3,0)),('spine',1,(0,.45,0)),('chest',2,(0,.6,0)),('head',3,(0,.76,0)),
 ('earL',4,(.2,1.09,-.045)),('earR',4,(-.2,1.09,-.045)),
 ('armL',3,(.18,.62,-.02)),('handL',7,(.27,.47,-.045)),('armR',3,(-.18,.62,-.02)),('handR',9,(-.27,.47,-.045)),
 ('legL',1,(.12,.28,-.01)),('shinL',11,(.133,.17,0)),('footL',12,(.135,.075,.0)),
 ('legR',1,(-.12,.28,-.01)),('shinR',14,(-.133,.17,0)),('footR',15,(-.135,.075,.0)),
 ('tail0',1,tuple(sdf.TAIL[0][0])),('tail1',17,tuple(sdf.TAIL[1][0])),('tail2',18,tuple(sdf.TAIL[2][0])),('tail3',19,tuple(sdf.TAIL[3][0])),('tail4',20,tuple(sdf.TAIL[4][0])),
 ('scarf',3,(.13,.665,.175)),('bag',1,(.165,.43,.19))]
BI={b[0]:i for i,b in enumerate(BONES)};BP=np.array([b[2] for b in BONES],np.float32)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def weights(P,lab):
    n=len(P);W=np.zeros((n,len(BONES)),np.float32);x,y,z=P[:,0],P[:,1],P[:,2];sL=x>0
    def put(m,b,w=1.0):
        if np.isscalar(w):W[m,BI[b]]+=w
        else:W[m,BI[b]]+=w[m] if len(w)==n else w
    headish=np.isin(lab,[LB[k] for k in('head','cheek','tuft','eye','nose')])
    put(headish,'head')
    ear=lab==LB['ear']
    for s,nm in((1,'earL'),(-1,'earR')):
        m=ear&((x>0)==(s>0));t=sst(1.1,1.2,y);put(m,nm,t);put(m,'head',1-t)
    body=lab==LB['body']
    a=sst(.32,.42,y);b=sst(.5,.6,y);put(body,'hips',1-a);put(body,'spine',a*(1-b));put(body,'chest',b)
    arm=lab==LB['arm'];paw=lab==LB['paw']
    for s,A,H in((1,'armL','handL'),(-1,'armR','handR')):
        m=(arm|paw)&((x>0)==(s>0));t=np.where(paw,1.0,sst(.52,.45,y));put(m,H,t);put(m,A,1-t)
        # where the arm meets the shoulder, share with the chest
    for s,Lg,Sh,Ft in((1,'legL','shinL','footL'),(-1,'legR','shinR','footR')):
        side=(x>0)==(s>0)
        m=(lab==LB['leg'])&side;t=sst(.22,.16,y);put(m,Sh,t);put(m,Lg,1-t)
        m=np.isin(lab,[LB['boot'],LB['sole']])&side;t=sst(.1,.06,y);put(m,Ft,t);put(m,Sh,1-t)
        m=(lab==LB['gold'])&side&(y<.25);put(m,Sh)
    tl=lab==LB['tail']
    if tl.any():
        tt=paint.tailT(P[tl])*4.0;k=np.clip(np.floor(tt).astype(int),0,4);f=tt-np.floor(tt)
        idx=np.nonzero(tl)[0]
        for j in range(5):
            mj=k==j;W[idx[mj],BI['tail%d'%j]]+=1-f[mj]*(j<4);
            if j<4:W[idx[mj],BI['tail%d'%(j+1)]]+=f[mj]
    sc=lab==LB['scarf'];hang=sc&(y<.655)&(z>.1)&(x>.04);t=sst(.655,.6,y);put(hang,'scarf',t);put(hang,'chest',1-t)
    ring=sc&~hang;put(ring,'chest',.7);put(ring,'head',.3)
    bag=lab==LB['bag'];put(bag,'bag')
    gb=(lab==LB['gold'])&(y>=.25)&(np.linalg.norm(P-np.array([.165,.352,.24]),axis=1)<.07);put(gb,'bag')
    gc=(lab==LB['gold'])&(y>=.25)&~gb;put(gc,'chest')
    st=lab==LB['strap'];near=st&(np.linalg.norm(P-np.array([.165,.4,.2]),axis=1)<.09);put(near,'bag');a=sst(.4,.55,y);put(st&~near,'spine',1-a);put(st&~near,'chest',a)
    W[W.sum(1)==0,BI['spine']]=1
    return W
def smooth(W,F,n,it,keep=None):
    nv=len(W)
    for _ in range(it):
        acc=np.zeros_like(W);cnt=np.zeros(nv,np.float32)
        for a,b in((0,1),(1,2),(2,0)):
            np.add.at(acc,F[:,a],W[F[:,b]]);np.add.at(acc,F[:,b],W[F[:,a]]);np.add.at(cnt,F[:,a],1);np.add.at(cnt,F[:,b],1)
        Wn=(W+acc)/(1+cnt)[:,None]
        if keep is not None:Wn[keep]=W[keep]
        W=Wn
    return W
def top4(W):
    idx=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,idx,1);w/=np.maximum(w.sum(1,keepdims=True),1e-9)
    q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);return idx.astype(np.uint8),np.clip(q,0,255).astype(np.uint8)
def main():
    B=np.load('baked.npz');V,N,F,UV=B['V'],B['N'],B['F'],B['UV']
    _,lab=sdf.batched(lambda q:sdf.sdf(q,False,True),V)
    W=smooth(weights(V,lab),F,len(V),6);SI,SW=top4(W)
    # fur shells: the furry part of the model, simplified, with its own colours
    fur=np.isin(lab,[LB[k] for k in('head','body','tail','arm','leg','ear','tuft','cheek','paw')])
    fl=paint.furlen(V,N,lab)
    keepF=F[(fl[F]>.12).all(1)]
    # weld seam-split vertices back together before simplifying
    key=np.round(V*20000).astype(np.int64);_,inv,uniq=np.unique(key,axis=0,return_inverse=True,return_index=True)[0],None,None
    u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    Vw=V[first];Fw=inv[keepF];Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])]
    sv,sf=fast_simplification.simplify(Vw.astype(np.float32),Fw.astype(np.int32),target_count=9000)
    sv=sv.astype(np.float32);sf=sf.astype(np.int64)
    sn=grad(lambda q:sdf.batched(lambda z:sdf.sdf(z,False),q),sv)
    _,slab=sdf.batched(lambda q:sdf.sdf(q,False,True),sv)
    # colour of the fur at each shell corner = the painted colour on the sculpt there
    q=sv.copy()
    for it in range(5):q-=sn*np.clip(sdf.batched(lambda z:sdf.sdf(z,True),q),-.01,.01)[:,None]
    scol,_,_=paint.paint(q,sn,slab);sfl=paint.furlen(sv,sn,slab)
    from scipy.spatial import cKDTree
    _,nn=cKDTree(V).query(sv);SWt=W[nn];SSI,SSW=top4(SWt)   # the fur moves exactly like the skin under it
    print('main',len(V),len(F),'shell',len(sv),len(sf))
    # ---- pack
    lo=np.minimum(V.min(0),sv.min(0))-.001;hi=np.maximum(V.max(0),sv.max(0))+.001;sz=hi-lo
    qp=lambda P:np.round((P-lo)/sz*65535).astype(np.uint16)
    qn=lambda n:np.round(n*127+128).clip(0,255).astype(np.uint8)
    parts=[b'PIP4',struct.pack('<IIIII',1,len(V),len(F),len(sv),len(sf)),lo.astype('<f4').tobytes(),sz.astype('<f4').tobytes(),struct.pack('<I',len(BONES))]
    for nm,par,pos in BONES:parts.append(struct.pack('<i3f',par,*pos))
    parts+= [qp(V).astype('<u2').tobytes(),qn(N).tobytes(),np.round(UV*65535).clip(0,65535).astype('<u2').tobytes(),SI.tobytes(),SW.tobytes(),F.astype('<u2').tobytes()]
    parts+= [qp(sv).astype('<u2').tobytes(),qn(sn).tobytes(),np.round(paint.s2l(scol)*255).astype(np.uint8).tobytes(),np.round(sfl*255).astype(np.uint8).tobytes(),SSI.tobytes(),SSW.tobytes(),sf.astype('<u2').tobytes()]
    data=b''.join(parts);ck=sum(data)&0xffffffff;data+=struct.pack('<I',ck);data=struct.pack('<I',len(data))+data
    W_=1024;rows=(len(data)+W_*3-1)//(W_*3);buf=np.zeros(rows*W_*3,np.uint8);buf[:len(data)]=np.frombuffer(data,np.uint8)
    img=np.concatenate([buf.reshape(rows,W_,3),np.full((rows,W_,1),255,np.uint8)],2)
    Image.fromarray(img,'RGBA').save('pip4_mesh.png',optimize=True)
    print('bytes',len(data),'png rows',rows,'bones',len(BONES),'checksum',ck)
    print('names',[b[0] for b in BONES])
    
if __name__=='__main__':main()
