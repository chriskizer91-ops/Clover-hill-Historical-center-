# skin weights (which bone moves which part), the zone 3 faceted model, and packing everything into one lossless PNG (as pipwork/p4/export.py)
import numpy as np,bsdf,paint,struct,sys
from PIL import Image
from lowmesh import grad,low
LB=bsdf.LBL
BONES=[('root',-1,(0,0,0)),('body',0,(0,.2,0)),('head',1,(0,.21,.24)),('pinL',2,tuple(bsdf.PINC[0][0])),('pinR',2,tuple(bsdf.PINC[1][0]))]
for L,nm in zip(bsdf.LEGS,('FL','FR','BL','BR')):
    BONES.append(('leg'+nm,1,tuple(L['hip'])));BONES.append(('shin'+nm,len(BONES)-1,tuple(L['knee'])))
BI={b[0]:i for i,b in enumerate(BONES)}
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def weights(P,lab):
    n=len(P);W=np.zeros((n,len(BONES)),np.float32);x,y,z=P[:,0],P[:,1],P[:,2]
    def put(m,b,w=1.0):W[m,BI[b]]+=(w if np.isscalar(w) else w[m])
    put(np.isin(lab,[LB[k] for k in('shell','spike','belly')]),'body')
    hd=np.isin(lab,[LB[k] for k in('head','eye','lid')]);t=sst(.17,.23,z);put(hd,'head',t);put(hd,'body',1-t)
    pc=lab==LB['pincer']
    for s,nm in((1,'pinL'),(-1,'pinR')):
        m=pc&(np.sign(x)==s);t=sst(.35,.38,z);put(m,nm,t);put(m,'head',1-t)
    for L,nm in zip(bsdf.LEGS,('FL','FR','BL','BR')):
        sx,sz=L['s'];side=(np.sign(x)==sx)&(np.sign(z)==sz)
        m=(lab==LB['leg'])&side
        d=np.linalg.norm(P-L['hip'],axis=1);dk=np.linalg.norm(P-L['knee'],axis=1);t=sst(.04,-.0,dk-.035)   # near the knee, share with the shin
        put(m,'shin'+nm,t);put(m,'leg'+nm,1-t)
        m=np.isin(lab,[LB['shin'],LB['foot']])&side;t=sst(.02,.06,np.linalg.norm(P-L['knee'],axis=1));put(m,'shin'+nm,t*.0+1)
    W[W.sum(1)==0,BI['body']]=1
    return W
def smooth(W,F,it):
    for _ in range(it):
        acc=np.zeros_like(W);cnt=np.zeros(len(W),np.float32)
        for a,b in((0,1),(1,2),(2,0)):
            np.add.at(acc,F[:,a],W[F[:,b]]);np.add.at(acc,F[:,b],W[F[:,a]]);np.add.at(cnt,F[:,a],1);np.add.at(cnt,F[:,b],1)
        W=(W+acc)/(1+cnt)[:,None]
    return W
def top4(W):
    idx=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,idx,1);w/=np.maximum(w.sum(1,keepdims=True),1e-9)
    q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);return idx.astype(np.uint8),np.clip(q,0,255).astype(np.uint8)
def welded_weights(V,F,lab,it):
    # seam-split corners (from the unwrap) get the same weights, so the model never tears at a seam
    key=np.round(V*20000).astype(np.int64);u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    Fw=inv[F];W=smooth(weights(V[first],lab[first]),Fw,it);return W[inv]
def main():
    B=np.load('out/baked.npz');V,N,F,UV=B['V'],B['N'],B['F'],B['UV']
    _,lab=bsdf.batched(lambda q:bsdf.sdf(q,False,True),V)
    SI,SW=top4(welded_weights(V,F,lab,3))
    hi=np.load('out/hi.npz');sculpt=int(len(hi['F']))
    # ---- zone 3: the same sculpt, cut down to a few hundred flat facets on purpose; no eye bumps (its eyes are drawings)
    v3,f3=low(int(sys.argv[1]) if len(sys.argv)>1 else 1100,h=.006,eyes=False)
    _,lab3=bsdf.batched(lambda q:bsdf.sdf(q,False,True,eyes=False),v3)
    S3I,S3W=top4(smooth(weights(v3,lab3),f3,2))
    c=(v3[f3[:,0]]+v3[f3[:,1]]+v3[f3[:,2]])/3;cn=grad(lambda q:bsdf.batched(lambda z:bsdf.sdf(z,False,eyes=False),q),c)
    for it in range(4):c-=cn*np.clip(bsdf.batched(lambda z:bsdf.sdf(z,False,eyes=False),c),-.01,.01)[:,None]
    _,flab=bsdf.batched(lambda q:bsdf.sdf(q,False,True,eyes=False),c)
    P=paint.Painter(B['V'],B['F']);fcol,_,_=paint.paint(P,c,cn,flab,flat=.3,eyes=False)
    fmat=np.isin(flab,[LB['shell']]).astype(np.uint8)   # 1 = shell (gets his shell texture as fine detail)
    # the face patch the eye drawings sit on: a little grid laid onto the front of the head
    nu,nv=12,7;X=np.linspace(-.135,.135,nu);Y=np.linspace(.175,.305,nv);E=[];EU=[]
    for j,yy in enumerate(Y):
        for i,xx in enumerate(X):
            p=np.array([[xx,yy,.6]],np.float32)
            for s in range(80):
                d=bsdf.sdf(p,False,eyes=False)[0]
                if d<.0005:break
                p[0,2]-=max(d,.001)
            nn=grad(lambda q:bsdf.sdf(q,False,eyes=False),p)[0];E.append(p[0]+nn*.004);EU.append(((xx+.135)/.27,(yy-.175)/.13))
    E=np.array(E,np.float32);EU=np.array(EU,np.float32);EF=[]
    for j in range(nv-1):
        for i in range(nu-1):a=j*nu+i;EF+=[(a,a+1,a+nu),(a+1,a+nu+1,a+nu)]
    EF=np.array(EF,np.int64)
    print('real',len(V),len(F),'tri',len(v3),len(f3),'eye patch',len(E),len(EF),'sculpt',sculpt)
    # ---- pack
    lo=V.min(0)-.002;sz=V.max(0)-V.min(0)+.004;qp=lambda P:np.round((P-lo)/sz*65535).clip(0,65535).astype('<u2')
    lo3=np.minimum(v3.min(0),E.min(0))-.002;sz3=np.maximum(v3.max(0),E.max(0))-lo3+.002;qp3=lambda P:np.round((P-lo3)/sz3*65535).clip(0,65535).astype('<u2')
    qn=lambda n:np.round(n*127+128).clip(0,255).astype(np.uint8)
    parts=[b'PIPB',struct.pack('<IIIIII',1,len(V),len(F),len(BONES),sculpt,len(hi['V'])),lo.astype('<f4').tobytes(),sz.astype('<f4').tobytes()]
    for nm,par,pos in BONES:parts.append(struct.pack('<i3f',par,*pos))
    parts+=[qp(V).tobytes(),qn(N).tobytes(),np.round(UV*65535).clip(0,65535).astype('<u2').tobytes(),SI.tobytes(),SW.tobytes(),F.astype('<u2').tobytes()]
    parts+=[struct.pack('<IIII',len(v3),len(f3),len(E),len(EF)),lo3.astype('<f4').tobytes(),sz3.astype('<f4').tobytes(),qp3(v3).tobytes(),S3I.tobytes(),S3W.tobytes(),f3.astype('<u2').tobytes(),
            np.round(fcol*255).astype(np.uint8).tobytes(),fmat.tobytes(),qp3(E).tobytes(),np.round(EU*65535).astype('<u2').tobytes(),EF.astype('<u2').tobytes()]
    data=b''.join(parts);ck=sum(data[:-0] if False else data)&0xffffffff
    # same framing as pip4_mesh.png: [length][data][checksum of data]
    ck=sum(data)&0xffffffff;data+=struct.pack('<I',ck);data=struct.pack('<I',len(data))+data
    W_=512;rows=(len(data)+W_*3-1)//(W_*3);buf=np.zeros(rows*W_*3,np.uint8);buf[:len(data)]=np.frombuffer(data,np.uint8)
    img=np.concatenate([buf.reshape(rows,W_,3),np.full((rows,W_,1),255,np.uint8)],2)
    Image.fromarray(img,'RGBA').save('out/bug_mesh.png',optimize=True)
    print('bytes',len(data),'rows',rows,'bones',[b[0] for b in BONES])
    np.savez('out/tri3.npz',v=v3,f=f3,fcol=fcol,E=E,EF=EF,EU=EU)
if __name__=='__main__':main()
