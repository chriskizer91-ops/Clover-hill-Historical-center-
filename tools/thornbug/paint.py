# How each spot on the Thornbug is coloured: his own Thornbug pictures, laid onto the model from the side each was drawn from
# (front, front-side, side, back-side, back, and the three side views flipped for the other side), plus his shell texture.
import numpy as np,bsdf
from PIL import Image
from scipy import ndimage as ndi
SRC='/home/claude/incoming/99a66107-Clover-Hill-02-Thornbug/'
LB=bsdf.LBL
def load(p):return np.asarray(Image.open(p).convert('RGBA'),np.float32)/255
SHELL=np.asarray(Image.open('/home/claude/clover/assets/sw/sw_shell.png').convert('RGB'),np.float32)/255
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def s2l(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def bil(img,u,v,wrap=False):
    H,W=img.shape[:2];x=u*W-.5;y=v*H-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[:,None];fy=(y-y0)[:,None]
    if wrap:X0,X1,Y0,Y1=x0%W,(x0+1)%W,y0%H,(y0+1)%H
    else:X0,X1,Y0,Y1=np.clip(x0,0,W-1),np.clip(x0+1,0,W-1),np.clip(y0,0,H-1),np.clip(y0+1,0,H-1)
    return (img[Y0,X0]*(1-fx)+img[Y0,X1]*fx)*(1-fy)+(img[Y1,X0]*(1-fx)+img[Y1,X1]*fx)*fy
def tri(img,p,n,tile):
    w=np.abs(n)**4;w/=w.sum(1,keepdims=True);q=p/tile
    return bil(img,q[:,2],q[:,1],True)*w[:,:1]+bil(img,q[:,0],q[:,2],True)*w[:,1:2]+bil(img,q[:,0],q[:,1],True)*w[:,2:3]
VIEWS=[(0,'front',0),(np.pi/4,'frontside',0),(np.pi/2,'side',0),(3*np.pi/4,'backside',0),(np.pi,'back',0),(-np.pi/4,'frontside',1),(-np.pi/2,'side',1),(-3*np.pi/4,'backside',1)]
class Painter:
    def __init__(s,v,f,frame='walkA'):
        s.v=v;s.f=f;s.H=v[:,1].max();s.views=[]
        for a,nm,mir in VIEWS:
            im=load(SRC+f'enemy_{nm}_{frame}.png')
            if mir:im=im[:,::-1].copy()
            A=im[...,3];ys,xs=np.nonzero(A>.1);top,bot=ys.min(),ys.max();R=im.shape[0]
            k=(bot-top)/s.H                                   # picture pixels per metre
            u=v[:,0]*np.cos(a)-v[:,2]*np.sin(a);uc=(u.min()+u.max())/2;cx=(xs.min()+xs.max())/2
            dist=ndi.distance_transform_edt(A>.5)            # how far inside his outline (keeps the ink line off the model)
            rgb=im[...,:3];r,g,b=rgb[...,0],rgb[...,1],rgb[...,2];a_=(A>.5).astype(np.float32)
            # sort his pixels into green shell, orange spikes and brown legs and belly; each part of the model only takes its own kind
            cls={'green':a_*sst(-.02,.05,g-r)*sst(.08,.16,g),'brown':a_*sst(.02,.08,r-g)*sst(.32,.22,r-b)*sst(.55,.35,r)}
            spl={}
            for c,mk in cls.items():
                num=np.stack([ndi.gaussian_filter(rgb[...,i]*mk,5) for i in range(3)],-1);den=ndi.gaussian_filter(mk,5)
                spl[c]=np.concatenate([num/np.maximum(den,1e-4)[...,None],den[...,None]],-1)
            vw=dict(a=a,im=im,k=k,uc=uc,cx=cx,bot=bot,dist=dist,cls=spl,dir=np.array([np.sin(a),0,np.cos(a)],np.float32))
            vw['zb']=s.zbuf(vw,R);s.views.append(vw)
    def px(s,vw,p):
        u=p[:,0]*np.cos(vw['a'])-p[:,2]*np.sin(vw['a']);return vw['cx']+(u-vw['uc'])*vw['k'],vw['bot']-p[:,1]*vw['k']
    def zbuf(s,vw,R):   # how near the model comes to this camera at each pixel (a small depth picture)
        S=4;Z=np.full((R//S,R//S),-9.,np.float32);X,Y=s.px(vw,s.v);X/=S;Y/=S;D=s.v@vw['dir']
        for a,b,c in s.f:
            x0=int(max(0,np.floor(min(X[a],X[b],X[c]))));x1=int(min(R//S-1,np.ceil(max(X[a],X[b],X[c]))));y0=int(max(0,np.floor(min(Y[a],Y[b],Y[c]))));y1=int(min(R//S-1,np.ceil(max(Y[a],Y[b],Y[c]))))
            if x1<x0 or y1<y0:continue
            xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);den=(Y[b]-Y[c])*(X[a]-X[c])+(X[c]-X[b])*(Y[a]-Y[c])
            if abs(den)<1e-9:continue
            l0=((Y[b]-Y[c])*(xs-X[c])+(X[c]-X[b])*(ys-Y[c]))/den;l1=((Y[c]-Y[a])*(xs-X[c])+(X[a]-X[c])*(ys-Y[c]))/den;l2=1-l0-l1;m=(l0>=-.05)&(l1>=-.05)&(l2>=-.05)
            if not m.any():continue
            d=l0*D[a]+l1*D[b]+l2*D[c];yy=(ys[m]-.5).astype(int);xx=(xs[m]-.5).astype(int);Z[yy,xx]=np.maximum(Z[yy,xx],d[m])
        Z=ndi.maximum_filter(Z,3);return Z
    def project(s,p,n,cl=None):
        """his pictures' colour at each point (sRGB), and how sure we are (0 = no picture sees it)"""
        acc=np.zeros((len(p),3),np.float32);W=np.zeros(len(p),np.float32)
        for vw in s.views:
            nd=n@vw['dir'];m=nd>.05
            if not m.any():continue
            X,Y=s.px(vw,p[m]);R=vw['im'].shape[0];S=4
            zi=vw['zb'][np.clip((Y/S).astype(int),0,R//S-1),np.clip((X/S).astype(int),0,R//S-1)]
            vis=(p[m]@vw['dir'])>zi-.025
            c=bil(vw['im'] if cl is None else vw['cls'][cl],X/R,Y/R);ins=bil(vw['dist'][...,None],X/R,Y/R)[:,0]
            w=nd[m]**3*vis*sst(4,16,ins)*(sst(.4,.9,c[:,3]) if cl is None else sst(.15,.5,c[:,3]))*(1.25 if vw['a']%(np.pi/2)==0 else 1.)
            idx=np.nonzero(m)[0];acc[idx]+=c[:,:3]*w[:,None];W[idx]+=w
        return acc/np.maximum(W,1e-6)[:,None],W
FALL={'shell':(.2,.42,.16),'spike':(.95,.5,.12),'belly':(.42,.33,.16),'head':(.17,.27,.14),'lid':(.2,.33,.16),'pincer':(.62,.36,.28),'leg':(.52,.32,.18),'shin':(.5,.3,.17),'foot':(.33,.2,.12),'eye':(1,.82,.18)}
ROUGH={'shell':.3,'spike':.32,'belly':.62,'head':.5,'eye':.06,'lid':.42,'pincer':.38,'leg':.5,'shin':.5,'foot':.7}
COAT={'shell':1.,'spike':.85,'belly':.15,'head':.35,'eye':1.,'lid':.5,'pincer':.55,'leg':.3,'shin':.3,'foot':0.}
CLASS={'shell':'green','head':'green','lid':'green','belly':'brown'}
def palette(P):
    """his colours for the parts that are painted by hand here (spikes, legs, pincers), taken from his front and side pictures"""
    out={}
    for nm in('front','side'):
        im=load(SRC+f'enemy_{nm}_walkA.png');A=im[...,3]>.5;r,g,b=im[...,0],im[...,1],im[...,2];ys,xs=np.nonzero(A);top,bot=ys.min(),ys.max();Y=np.arange(im.shape[0])[:,None]*np.ones((1,im.shape[1]))
        orange=A&(r>.75)&(r-g>.25)&(b<.3);legs=A&(Y>top+(bot-top)*.78)&(r-g>.06)&(r<.7)&(r-b>.12)
        out.setdefault('orange',[]).append(im[orange][:,:3]);out.setdefault('leg',[]).append(im[legs][:,:3])
    o=np.concatenate(out['orange']);l=np.concatenate(out['leg'])
    L=o@np.array([.3,.59,.11]);return dict(spike_lo=np.median(o[L<np.percentile(L,30)],0),spike_hi=np.median(o[L>np.percentile(L,75)],0),leg=np.median(l,0),leg_dk=np.median(l[(l@np.array([.3,.59,.11]))<np.percentile(l@np.array([.3,.59,.11]),25)],0))
def paint(P,p,n,lab,flat=.45,eyes=True):
    """albedo (sRGB 0..1), roughness and clear-coat for each surface point. flat: how much of the painted light and shade to keep"""
    N=len(p);col=np.zeros((N,3),np.float32);W=np.zeros(N,np.float32)
    for cl in('green','brown'):
        m=np.isin(lab,[LB[k] for k,c in CLASS.items() if c==cl])
        if m.any():c_,w_=P.project(p[m],n[m],cl);col[m]=c_;W[m]=w_
    rough=np.zeros(N,np.float32);coat=np.zeros(N,np.float32);PAL=P.pal if hasattr(P,'pal') else palette(P);P.pal=PAL;nz=bsdf.vnoise(p*45)
    for k,i in LB.items():
        m=lab==i
        if not m.any():continue
        rough[m]=ROUGH[k];coat[m]=COAT[k]
        if k not in CLASS:continue
        fb=np.array(FALL[k],np.float32);ok=m&(W>.02)
        # his pictures are painted with light and shade already; keep only some of it, the game's own light does the rest
        if ok.sum()>50:
            L=col[ok]@np.array([.3,.59,.11],np.float32);Lm=np.median(L);Ln=Lm*(np.clip(L,1e-3,None)/Lm)**flat;Ln=np.minimum(Ln,Lm*1.35)
            col[ok]=np.clip(col[ok]*(Ln/np.maximum(L,1e-3))[:,None],0,1)
            fb=np.median(col[ok],0)
        t=np.clip(W[m]/.25,0,1)[:,None];col[m]=col[m]*t+fb*(1-t)
    # spikes: his orange, deeper at the base, lighter at the tip
    m=lab==LB['spike']
    if m.any():
        q=p[m];best=np.full(len(q),9.,np.float32);t=np.zeros(len(q),np.float32)
        for a,b,rb in bsdf.SPIKES:
            ba=b-a;h=np.clip(((q-a)@ba)/(ba@ba),0,1);d=np.linalg.norm(q-a-np.outer(h,ba),axis=1);mm=d<best;best[mm]=d[mm];t[mm]=h[mm]
        tt=sst(.15,.95,t)[:,None];col[m]=PAL['spike_lo']*(1-tt)+PAL['spike_hi']*tt;col[m]*=(.94+.12*nz[m])[:,None]
    # legs, feet and pincers: his brown, darker at the feet and in the joints
    for k,base,mul in(('leg','leg',1.28),('shin','leg',1.22),('foot','leg_dk',1.0),('pincer','leg',np.array([1.5,1.22,1.2]))):
        m=lab==LB[k]
        if m.any():
            c=PAL[base]*mul*(.92+.16*nz[m])[:,None]
            if k=='shin':c=c*(1-.25*sst(.09,.05,p[m][:,1]))[:,None]
            if k=='pincer':c=c*(1+.25*sst(.43,.465,p[m][:,2]))[:,None]
            col[m]=c
    sh=lab==LB['shell']
    if sh.any():   # his shell texture for the mottling in the paint
        tx=tri(SHELL,p[sh],n[sh],.22);col[sh]*=np.clip((tx/tx.mean(0))**.45,.6,1.5)
    if eyes:
        m=lab==LB['eye']
        if m.any():   # the eyes: his yellow, a black pupil glaring a little down and in, a glint
            q=p[m];c=np.zeros((m.sum(),3),np.float32);c[:]=(1,.8,.16)
            for E,s in zip(bsdf.EYES,(1,-1)):
                k=np.sign(q[:,0])==s;d=q[k]-E;d/=np.linalg.norm(d,axis=1,keepdims=True)
                ax=bsdf.nrm(bsdf.V(-s*.22,-.1,1));cs=d@ax;cc=c[k]
                cc[:]=np.array([1,.86,.2])*(.75+.25*np.clip(d[:,1]+.6,0,1))[:,None]
                cc[(cs>.88)&(cs<=.905)]*=.55;cc[cs>.905]=(.04,.03,.02);gl=d@bsdf.nrm(bsdf.V(-s*.1,.35,1));cc[gl>.985]=(1,1,.95);c[k]=cc
            col[m]=c
    return np.clip(col,0,1),rough,coat
