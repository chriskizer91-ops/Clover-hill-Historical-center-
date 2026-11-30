# how each spot on Pip is coloured: his own textures (cut from his art) and, on the face, his front picture itself
import numpy as np,sdf
from PIL import Image
A='/home/claude/clover/assets/sw/'
def load(p):return np.asarray(Image.open(p).convert('RGB'),np.float32)/255
TX={n:load(A+f'sw_{n}.png') for n in['fur','cream','scarf','boot']}
FRONT=np.asarray(Image.open('/home/claude/incoming/6f33b39e-Clover-Hill-01-Pip/player_front_idle.png').convert('RGBA'),np.float32)/255
K=1.36/730;CX=514;GY=881
def s2l(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def bil(img,u,v,wrap=True):
    H,W=img.shape[:2];x=u*W-.5;y=v*H-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[:,None];fy=(y-y0)[:,None]
    if wrap:X0,X1,Y0,Y1=x0%W,(x0+1)%W,y0%H,(y0+1)%H
    else:X0,X1,Y0,Y1=np.clip(x0,0,W-1),np.clip(x0+1,0,W-1),np.clip(y0,0,H-1),np.clip(y0+1,0,H-1)
    return (img[Y0,X0]*(1-fx)+img[Y0,X1]*fx)*(1-fy)+(img[Y1,X0]*(1-fx)+img[Y1,X1]*fx)*fy
def tri(name,p,n,tile):
    w=np.abs(n)**4;w/=w.sum(1,keepdims=True);t=TX[name];q=p/tile
    return bil(t,q[:,2],q[:,1])*w[:,:1]+bil(t,q[:,0],q[:,2])*w[:,1:2]+bil(t,q[:,0],q[:,1])*w[:,2:3]
def sstep(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def tailT(p):
    # how far along the tail (0 base .. 1 tip)
    P=np.array([c for c,r in sdf.TAIL]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];best=np.full(len(p),1e9);tt=np.zeros(len(p))
    for i in range(len(P)-1):
        a,b=P[i],P[i+1];ba=b-a;h=np.clip(((p-a)@ba)/(ba@ba),0,1);d=np.linalg.norm(p-a-np.outer(h,ba),axis=1);m=d<best;best[m]=d[m];tt[m]=(L[i]+h[m]*(L[i+1]-L[i]))/L[-1]
    return tt
LB=sdf.LBL
def paint(p,n,lab,face=True):
    """albedo (sRGB 0..1), roughness, metal for each surface point"""
    N=len(p);col=np.zeros((N,3),np.float32);rough=np.full(N,.8,np.float32);metal=np.zeros(N,np.float32)
    fur=tri('fur',p,n,.24);cream=tri('cream',p,n,.2);
    nz=sdf.vnoise(p*38)  # soft wobble for the edges between colours
    furry=np.isin(lab,[LB[k] for k in('head','body','tail','arm','leg','ear','tuft','cheek','paw')])
    col[:]=fur
    # cream: cheeks, the lower face, the belly, the tail tip
    x,y,z=p[:,0],p[:,1],p[:,2]
    face_low=(lab==LB['head'])&(y<.895+.03*(nz-.5)+np.where(z>.12,.03,0))&(z>-.03)
    belly=(lab==LB['body'])&(z>.0)&((((x+.01)/.155)**2+((y-.43)/.2)**2)<1+.35*(nz-.5))
    tt=tailT(p);tip=(lab==LB['tail'])&(tt>.67+.12*(nz-.5)+.06*np.sin(np.arctan2(x-.25,z+.38)*5))
    cr=(lab==LB['cheek'])|face_low|belly|tip
    col[cr]=cream[cr]
    # ears: dark tips, cream fluff inside
    ear=lab==LB['ear']
    if ear.any():
        for (base,tipp,R),s in zip(sdf.EARS,(-1,1)):
            m=ear&(np.sign(x)==s)
            if not m.any():continue
            q=(p[m]-base)@R.T;L=np.linalg.norm(tipp-base);t=q[:,1]/L
            inner=(q[:,2]>.012)&(t<.8)&(np.abs(q[:,0])<.07*(1-t)+.012)
            dark=t>.6+.08*(nz[m]-.5)+.05*np.sin(q[:,0]*60)
            c=col[m];c[inner]=cream[m][inner]*np.array([1.03,1.0,.97]);c[dark&~inner]=fur[m][dark&~inner]*np.array([.42,.24,.16])/np.array([.94,.54,.17])*0.55+np.array([.12,.06,.03])
            col[m]=c
    paw=lab==LB['paw'];col[paw]=fur[paw]*np.array([.36,.21,.13])*1.4
    # clothes
    boot=tri('boot',p,n,.18)
    m=lab==LB['boot'];col[m]=boot[m];rough[m]=.55
    cuff=m&(y>.118);col[cuff]=boot[cuff]*1.12;
    m=lab==LB['sole'];col[m]=boot[m]*.55;rough[m]=.75
    m=lab==LB['bag'];col[m]=boot[m]*np.array([1.12,1.0,.95]);rough[m]=.5
    m=lab==LB['strap'];col[m]=boot[m]*.82;rough[m]=.5
    sc=tri('scarf',p,n,.16);m=lab==LB['scarf'];col[m]=sc[m];rough[m]=.92
    m=lab==LB['gold'];col[m]=np.array([.86,.64,.24])*(.85+.3*nz[m])[:,None];rough[m]=.32;metal[m]=1
    m=lab==LB['nose'];col[m]=np.array([.2,.12,.09]);rough[m]=.28
    m=lab==LB['eye'];col[m]=np.array([.2,.11,.07]);rough[m]=.05
    # the face: his front picture laid on from the front (eyes, brows, nose, smile, blush)
    fm=np.isin(lab,[LB['head'],LB['cheek'],LB['eye'],LB['nose']])&(n[:,2]>.2)
    if face and fm.any():
        q=p[fm];u=(CX+q[:,0]/K)/FRONT.shape[1];v=(GY-q[:,1]/K)/FRONT.shape[0]
        px=bil(FRONT,u,v,False);el=((q[:,0]/.25)**2+((q[:,1]-.925)/.15)**2)
        w=sstep(.2,.5,n[fm,2])*sstep(1.0,.75,el)*sstep(.95,1.0,px[:,3])
        w=np.where(np.isin(lab[fm],[LB['eye'],LB['nose']]),sstep(.95,1.0,px[:,3]),w)
        col[fm]=col[fm]*(1-w[:,None])+px[:,:3]*w[:,None]
        # his painted eye is glossy: keep the eye smooth even where the picture paints it
    rough[furry]=np.where(cr[furry],.82,.78)
    rough[lab==LB['paw']]=.7
    return np.clip(col,0,1),rough,metal
FURLEN={'head':.55,'cheek':1.0,'tuft':.9,'ear':.45,'body':.8,'arm':.6,'leg':.6,'paw':.35,'tail':1.0}
def furlen(p,n,lab):
    f=np.zeros(len(p),np.float32)
    for k,v in FURLEN.items():f[lab==LB[k]]=v
    # short fur round the eyes, nose and mouth, so the face stays crisp
    x,y,z=p[:,0],p[:,1],p[:,2];face=(z>.1)&((x/.22)**2+((y-.91)/.11)**2<1)
    f[face]*=.15
    return f
