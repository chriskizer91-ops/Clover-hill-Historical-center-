"""Builds the hilltop for the light tracer out of the game's own places (data/valley.*) and the full sculptures (data/sculpt).
   V=Valley(); V.moment(t, cam)  puts wind, sails, water and far cards where they are at second t."""
import json,os,sys,math,time,numpy as np,cv2
from scipy import ndimage as ndi
import hill
from hill import *
ART=HERE+'/../../../art/originals/';TEXD=HERE+'/../shared/data/tex/';SW=HERE+'/../../../game/assets/sw/';CACHE=HERE+'/data/cache/';os.makedirs(CACHE,exist_ok=True)
f4=np.float32;G4=-271.
def rgb(f):a=cv2.imread(f,-1);assert a is not None,f;a=a if a.ndim==3 else np.dstack([a]*3);return np.ascontiguousarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA if a.shape[2]==4 else cv2.COLOR_BGR2RGB))
def lin(c):c=np.asarray(c,f4);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(f4)
def lum(c):return c[...,0]*.3+c[...,1]*.59+c[...,2]*.11
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nrm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def vnoise(x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));h=lambda i,j:(lambda s:s-np.floor(s))(np.sin(i*127.1+j*311.7)*43758.5453);xi,zi=np.floor(x),np.floor(z);fx,fz=x-xi,z-zi;u=fx*fx*(3-2*fx);v=fz*fz*(3-2*fz)
    return (h(xi,zi)*(1-u)+h(xi+1,zi)*u)*(1-v)+(h(xi,zi+1)*(1-u)+h(xi+1,zi+1)*u)*v
def bil(img,u,v,clampv=False):
    H,W=img.shape[:2];x=np.asarray(u)*W-.5;y=np.asarray(v)*H-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None].astype(f4);fy=(y-y0)[...,None].astype(f4);X0,X1=x0%W,(x0+1)%W
    if clampv:Y0,Y1=np.clip(y0,0,H-1),np.clip(y0+1,0,H-1)
    else:Y0,Y1=y0%H,(y0+1)%H
    I=img if img.ndim==3 else img[...,None];o=(I[Y0,X0]*(1-fx)+I[Y0,X1]*fx)*(1-fy)+(I[Y1,X0]*(1-fx)+I[Y1,X1]*fx)*fy;return o if img.ndim==3 else o[...,0]
class Data:
    def __init__(s):
        s.J=json.load(open(HERE+'/data/valley.json'));s.b=np.memmap(HERE+'/data/valley.bin',np.uint8,'r')
    def __getitem__(s,k):
        q=s.J[k]
        if not(isinstance(q,dict) and 'shape' in q):return q
        T={'float32':np.float32,'uint8':np.uint8,'uint32':np.uint32}[q['type']];return np.frombuffer(s.b[q['offset']:q['offset']+q['length']*T().nbytes].tobytes(),T).reshape(q['shape'])
def m34(M16):M=np.asarray(M16,f4).reshape(-1,16);return M[:,[0,1,2,4,5,6,8,9,10,12,13,14]]
def place(pos=(0,0,0),ry=0.,s=1.,rz=0.,rx=0.):
    """a 12-number matrix (three columns, a place)"""
    s=np.broadcast_to(np.asarray(s,float),(3,));cy,sy,cz,sz,cx,sx=math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz),math.cos(rx),math.sin(rx)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]);R=R*s;return f4(np.r_[R[:,0],R[:,1],R[:,2],pos])
def grid_nrm(P,wrap=False):
    du=np.roll(P,-1,1)-np.roll(P,1,1) if wrap else np.gradient(P,axis=1);dv=np.gradient(P,axis=0);return nrm(np.cross(du,dv))
def wrapcol(a):return np.concatenate([a,a[:,:1]],1)
# ------------------------------------------------------------------ leaves: every leaf of the game becomes a real leaf with an outline, a fold and a curl
def leaf_template(kind):
    """corners as (along -.5...5, across -1..1, lift), triangles"""
    if kind=='oak':t=np.array([0,.09,.17,.24,.30,.38,.46,.53,.62,.71,.78,.86,.94,1.]);w=np.array([.03,.08,.26,.36,.22,.50,.66,.40,.78,.88,.56,.66,.44,0.])
    elif kind=='birch':t=np.array([0,.08,.18,.30,.42,.56,.72,.87,1.]);w=np.array([.05,.36,.70,.88,.86,.68,.40,.16,0.])
    else:t=np.array([0,.06,.14,.24,.36,.48,.60,.72,.83,.93,1.]);w=np.array([.05,.24,.50,.72,.84,.86,.76,.58,.36,.15,0.])
    n=len(t);P=[];T=[]
    for i in range(n):
        c=.10*math.sin(t[i]*2.6);P+=[(t[i]-.5,0,c-.0),(t[i]-.5+.05*w[i],w[i],c+.16*w[i]),(t[i]-.5+.05*w[i],-w[i],c+.16*w[i])]
        if i:a=(i-1)*3;b=i*3;T+=[(a,b,a+1),(a+1,b,b+1),(a,a+2,b),(a+2,b+2,b)]
    return np.array(P,f4),np.array(T,np.uint32)
def leaves(P4,C4,W4,N4,kind,times,scale,seed,spread=.5,shade=.35,tintg=1.,out=.5):
    """P4: the game's four corners of each leaf. times: real leaves for each of them"""
    rg=np.random.default_rng(seed);tp,tt=leaf_template(kind);v=P4.reshape(-1,4,3);n=len(v);c=(v[:,0]+v[:,2])/2;a=v[:,2]-v[:,0];L=np.linalg.norm(a,axis=1);sd=v[:,1]-v[:,3];col=C4.reshape(-1,4,3)[:,0];wd=W4.reshape(-1,4)[:,0];ON=nrm(N4.reshape(-1,4,3)[:,0])
    c=np.repeat(c,times,0);L=np.repeat(L,times);a=nrm(np.repeat(a,times,0));sd=nrm(np.repeat(sd,times,0));col=np.repeat(col,times,0);wd=np.repeat(wd,times);ON=np.repeat(ON,times,0);m=len(c);k=np.arange(m)%times>0
    c=c+k[:,None]*rg.normal(size=(m,3))*L[:,None]*spread;ja=nrm(a+k[:,None]*rg.normal(size=(m,3))*.55);sd=nrm(sd+k[:,None]*rg.normal(size=(m,3))*.6);sd=nrm(sd-ja*(sd*ja).sum(1,keepdims=True));f=np.cross(sd,ja);fl=np.sign((f*ON).sum(1,keepdims=True)+1e-6);f*=fl;sd*=fl
    L=L*scale*(.8+.45*rg.random(m));hw=L*{'oak':.42,'birch':.40}.get(kind,.36)
    P=c[:,None]+ja[:,None]*(tp[None,:,0]*L[:,None])[...,None]+sd[:,None]*(tp[None,:,1]*hw[:,None])[...,None]+f[:,None]*(tp[None,:,2]*L[:,None])[...,None]
    Nl=f[:,None]*1.+sd[:,None]*(-tp[None,:,1]*.42)[...,None]*np.sign(1)+ja[:,None]*(-(tp[None,:,0])*.45)[...,None];N=nrm(nrm(Nl)*(1-out)+ON[:,None]*out)
    br=np.maximum(col[:,1:2],1e-3);b2=(1-shade)+shade*br;C=col/br*b2*(.90+.22*rg.random((m,1)));C=C*(1+np.array([.16,.02,-.1])*rg.normal(size=(m,1))*.7);C=np.repeat(C[:,None],len(tp),1)*(1-.10*np.abs(tp[None,:,1:2])+.04)
    U=np.repeat((rg.random((m,2))*.8+.1)[:,None],len(tp),1)+tp[None,:,:2]*.05;F=(tt[None]+(np.arange(m)*len(tp))[:,None,None]).reshape(-1,3);WD=np.repeat(rg.random(m)*.95+.05,len(tp))
    return P.reshape(-1,3).astype(f4),F.astype(np.uint32),N.reshape(-1,3).astype(f4),np.clip(C,0,2).reshape(-1,3).astype(f4),U.reshape(-1,2).astype(f4),WD.astype(f4),m
def needles(P4,C4,N4,seed,per=26):
    """each flat spray of a pine becomes a twig full of needles"""
    rg=np.random.default_rng(seed);v=P4.reshape(-1,4,3);n=len(v);b=v[:,0];tip=v[:,2];d=tip-b;L=np.linalg.norm(d,axis=1);d=nrm(d);s=nrm(v[:,1]-v[:,3]);u=nrm(np.cross(s,d));u*=np.sign(u[:,1:2]+1e-6);col=C4.reshape(-1,4,3)[:,0]
    t=(np.arange(per)+rg.random((n,per)))/per;sg=np.where(np.arange(per)%2,1.,-1.)[None];o=b[:,None]+d[:,None]*(t*L[:,None])[...,None];ang=(.95-.55*t)*(.8+.4*rg.random((n,per)));el=(rg.random((n,per))-.35)*.9
    dr=d[:,None]*np.cos(ang)[...,None]+s[:,None]*(np.sin(ang)*sg*np.cos(el))[...,None]+u[:,None]*(np.sin(ang)*np.sin(el))[...,None];dr=nrm(dr);ln=(.135+.06*rg.random((n,per)))*(1-.35*t);w=.0125*(.8+.5*rg.random((n,per)));sw=nrm(np.cross(dr,u[:,None]+.6*rg.normal(size=(n,per,3))))
    A=o-sw*w[...,None];B=o+sw*w[...,None];M1=o+dr*(ln*.55)[...,None]-sw*(w*.9)[...,None];M2=o+dr*(ln*.55)[...,None]+sw*(w*.9)[...,None];E=o+dr*ln[...,None]-u[:,None]*(ln*.12)[...,None];P=np.stack([A,B,M1,M2,E],2).reshape(-1,3)
    nn=nrm(np.cross(sw,dr));nn*=np.sign(nn[...,1:2]+1e-6);N=np.repeat(nrm(nn*.6+u[:,None]*.5)[:,:,None],5,2).reshape(-1,3);k=np.arange(n*per)[:,None]*5;F=np.stack([k+np.array([0,1,2]),k+np.array([1,3,2]),k+np.array([2,3,4])],1).reshape(-1,3)
    br=np.maximum(col[:,1:2],1e-3);cc=col/br*(.62+.38*br);C=cc[:,None]*(.80+.30*rg.random((n,per,1)))*(.86+.30*t[...,None]);C=np.repeat(C[:,:,None],5,2).reshape(-1,3);U=np.repeat(rg.random((n*per,2))[:,None],5,1).reshape(-1,2)
    return P.astype(f4),F.astype(np.uint32),N.astype(f4),C.astype(f4),U.astype(f4),n*per
def tube(rings,seg,uv,tex,mulL,mulK,amp,uRep,root=0.,seed=0):
    """a branch: the game's rings, made rounder and longer, with the relief of the bark"""
    n=len(rings);c=rings[:,:seg].mean(1);r=np.linalg.norm(rings[:,:seg]-c[:,None],axis=2).mean(1);dr=nrm(rings[:,:seg]-c[:,None]);x=np.linspace(0,n-1,(n-1)*mulL+1)
    ci=np.stack([np.interp(x,np.arange(n),c[:,k]) for k in range(3)],1);ci=ndi.gaussian_filter1d(ci,mulL*.45,axis=0,mode='nearest') if n>3 else ci;ri=np.exp(np.interp(x,np.arange(n),np.log(r)))
    K=seg*mulK;th=np.arange(K+1)/K*2*np.pi;X=nrm(np.stack([np.interp(x,np.arange(n),dr[:,0,k]) for k in range(3)],1));T=nrm(np.gradient(ci,axis=0));X=nrm(X-T*(X*T).sum(1,keepdims=True));Y=np.cross(T,X)
    dd=X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None];vl=np.interp(x,np.arange(n),uv[:,0,1]);U=np.stack(np.broadcast_arrays(th[None]/(2*np.pi)*uRep,vl[:,None]),-1);l=bil(tex,U[...,0],U[...,1]);l=(l-l.mean())
    R=ri[:,None]+amp*l*np.minimum(1,ri/.25)[:,None]
    if root:t=x/(n-1);R=R*(1+root*np.exp(-t*9)[:,None]*(.55*np.cos(5*th+seed)+.35*np.cos(3*th+seed*2.1)+.25))
    P=ci[:,None]+dd*R[...,None];N=grid_nrm(P[:,:-1],True);N=np.concatenate([N,N[:,:1]],1);N*=np.sign((N*dd).sum(-1,keepdims=True)+1e-9);nl,nk=P.shape[:2];j,i=np.meshgrid(np.arange(nl-1),np.arange(nk-1),indexing='ij');a=(j*nk+i).ravel();F=np.concatenate([np.stack([a,a+1,a+nk],1),np.stack([a+1,a+nk+1,a+nk],1)])
    return P.reshape(-1,3),F,N.reshape(-1,3),U.reshape(-1,2)
def join(parts):
    o=[];b=0
    for q in parts:o.append((q[0],np.asarray(q[1])+b)+tuple(q[2:]));b+=len(q[0])
    return [np.concatenate(z) for z in zip(*o)]
def tufts(seed,nb=14,rows=6):
    """the game's clump: 14 blades in a circle of 60 cm; every blade here has a fold and more joints"""
    rg=np.random.default_rng(seed);P=[];N=[];C=[];F=[];U=[]
    for b in range(nb):
        a=rg.random()*6.3;r=math.sqrt(rg.random())*.3;ya=rg.random()*6.3;h=.6+rg.random()*.55;w=.034*(.72+rg.random()*.42);lean=.1+rg.random()*.32;sh=.86+rg.random()*.28;tw=(rg.random()-.5)*1.1;yel=rg.random();k=len(P);bx,bz=math.cos(a)*r,math.sin(a)*r
        for i in range(rows+1):
            t=i/rows;cx,sx=math.cos(ya+tw*t),math.sin(ya+tw*t);ww=w*(1-.92*t**2.1)*(.72+.55*t if t<.5 else 1.);y=t*h-lean*h*.28*t**3;lz=lean*h*1.25*t*t;side=np.array([cx,0,-sx]);fw=np.array([sx,0,cx]);ce=np.array([bx,y,bz])+fw*lz;slope=2.5*lean*t;nn=nrm(np.array([sx,0,cx])*-1.*1.+np.array([0,slope+.35,0]))
            for q in((-1,1) if i<rows else (0,)):P.append(ce+side*ww*q);N.append(nrm(nn+side*q*.55));C.append((mixf(.62,1.16,t)*sh*(1+.12*(yel-.5)),mixf(.70,1.08,t)*sh,mixf(.60,.72,t)*sh));U.append((.5+q*.5,t))
            if i:
                a0=k+(i-1)*2
                if i<rows:F+=[(a0,a0+1,a0+2),(a0+1,a0+3,a0+2)]
                else:F+=[(a0,a0+1,a0+2)]
    return np.array(P,f4),np.array(F,np.uint32),np.array(N,f4),np.array(C,f4),np.array(U,f4)
def mixf(a,b,t):return a+(b-a)*t
def ferns(seed):
    rg=np.random.default_rng(seed);P=[];F=[];N=[];C=[]
    for f in range(9):
        an=f/9*2*np.pi+rg.random()*.5;L=.75+rg.random()*.4;d=np.array([math.sin(an),0,math.cos(an)]);s=np.array([d[2],0,-d[0]]);at=lambda q:d*L*q+np.array([0,.05+.1*q+L*.75*math.sin(q*2.2)*(.5+.3*q),0]);np_=17
        for i in range(np_):
            t=(i+.6)/np_;c=at(t);tg=nrm(at(min(t+.02,1.02))-at(t-.02));up=nrm(np.cross(s,tg));up*=np.sign(up[1]+1e-6);wl=(.24*math.sin(min(1,t*1.4+.12)*math.pi)*(1-t*.3)+.03)*(1.05);sh=mixf(.7,1.15,t)
            for sg in(-1,1):
                dr=nrm(s*sg+tg*.55-np.array([0,.16,0]));wd=L/np_*.52;k=len(P);q=[c-tg*wd*.4,c+tg*wd*.6,c+dr*wl*.45+tg*wd*.62,c+dr*wl*.45-tg*wd*.42,c+dr*wl]
                for z in q:P.append(z);N.append(nrm(up+dr*.25));C.append((sh*.17,sh*.33,sh*.085))
                F+=[(k,k+1,k+2),(k,k+2,k+3),(k+3,k+2,k+4)]
        for i in range(8):k=len(P);a=at(i/8);b=at((i+1)/8);w=.008*(1-i/9);[P.append(z) or N.append((0,1,0)) or C.append((.10,.16,.05)) for z in(a-s*w,a+s*w,b-s*w,b+s*w)];F+=[(k,k+1,k+2),(k+1,k+3,k+2)]
    return np.array(P,f4),np.array(F,np.uint32),np.array(N,f4),np.array(C,f4)
def petals():
    """his little five-petalled flowers"""
    P=[];F=[];N=[];C=[]
    for j in range(5):
        a=j/5*2*np.pi;d=np.array([math.cos(a),0,math.sin(a)]);s=np.array([-d[2],0,d[0]]);k=len(P);rows=[(.010,.006,0.),(.030,.026,.006),(.055,.036,.012),(.078,.026,.013),(.092,0,.010)]
        for r,w,y in rows:
            for q in((-1,1) if w else (0,)):P.append(d*r+s*w*q+np.array([0,1.0+y-.004*abs(q),0]));N.append(nrm(np.array([0,1,0])-d*.25+s*q*.2));C.append([.72+3.*r]*3)
        F+=[(k,k+1,k+2),(k+1,k+3,k+2),(k+2,k+3,k+4),(k+3,k+5,k+4),(k+4,k+5,k+6),(k+5,k+7,k+6),(k+6,k+7,k+8)]
    k=len(P);P.append((0,1.026,0));N.append((0,1,0));C.append((-1,0,0))
    for j in range(8):a=j/8*2*np.pi;P.append((math.cos(a)*.024,1.012,math.sin(a)*.024));N.append(nrm(np.array([math.cos(a),1,math.sin(a)])));C.append((-1,0,0))
    F+=[(k,k+1+(j+1)%8,k+1+j) for j in range(8)];return np.array(P,f4),np.array(F,np.uint32),np.array(N,f4),np.array(C,f4)
class Valley(Hill):
    def __init__(s,threads=3,verbose=True):
        super().__init__(threads);t0=time.time();say=lambda *a:verbose and print(*a,f'{time.time()-t0:.0f}s',flush=True);s.d=Data();s.count={};s.paint();s.trees();say('trees');s.photos();say('tree photographs');s.ground();say('ground');s.stones();say('stones');s.mill();say('windmill');s.old();say('bridge, ruins, logs');s.water();s.meadow();s.bankgrass();say('meadow');s.under();say('undergrowth');s.sky();s.commit();say('ready')
    # ---- his paintings
    def paint(s):
        T=s.tex;g=rgb(ART+'06-Ground-Textures/tex_grass.png').astype(f4);g=np.stack([g[...,0]*.74+10,g[...,1]*.76,g[...,2]+g[...,1]*.13],-1);s.tg=T(np.clip(g,0,255));d=rgb(ART+'06-Ground-Textures/tex_dirt.png').astype(f4);s.dirt=d/255;d=np.stack([d[...,0]*.8,d[...,1]*.82+6,d[...,2]*.9+d[...,0]*.1],-1);T(np.clip(d,0,255));s.cliff=rgb(ART+'06-Ground-Textures/tex_cliff.png').astype(f4)/255;T(s.cliff*255);T(rgb(ART+'06-Ground-Textures/tex_creekbank.png'))
        s.tx={n:T(rgb(TEXD+n+'.png')[...,:3]) for n in('sw_leaves_oak','sw_leaves_pine','sw_bark','sw_birch','sw_mushcap','sw_cream')};s.im={n:lum(rgb(TEXD+n+'.png')[...,:3].astype(f4)/255) for n in('sw_bark','sw_birch')}
        s.tx['mill']=T(rgb(SW+'z4_mill_c.jpg'));s.tx['rock']=T(rgb(SW+'z4_rock_c.jpg'))
    # ---- four kinds of tree, every leaf
    def trees(s):
        d=s.d;s.tree=[];s.fl=[];Q=[('oak',6,'oak',3,.60,'sw_bark',(.62,.72,.76),.10,.30),('elder',7,'elder',3,.58,'sw_bark',(.62,.68,.68),.10,.34),('pine',8,None,0,0,'sw_bark',(.27,.32,.34),.05,.12),('birch',9,'birch',3,.74,'sw_birch',(.95,.95,.95),.012,.12)]
        for nm,i,lk,times,sc,bk,bc,amp,root in Q:
            bp,bu=d[f'scat{i}.g0.position'],d[f'scat{i}.g0.uv'];parts=[];tex=s.im[bk]
            if nm!='pine':
                nr=9;parts.append(tube(bp[:99].reshape(9,11,3),10,bu[:99].reshape(9,11,2),tex,6,5,amp,3,root,i));k=99
                while k<len(bp):parts.append(tube(bp[k:k+42].reshape(6,7,3),6,bu[k:k+42].reshape(6,7,2),tex,3,3,amp*.6,1.5));k+=42
            else:
                parts.append(tube(bp[:70].reshape(7,10,3),9,bu[:70].reshape(7,10,2),tex,8,4,amp,2,root,i));k=70
                while k<len(bp):parts.append(tube(bp[k:k+12].reshape(3,4,3),3,bu[k:k+12].reshape(3,4,2),tex,2,2,0,1));k+=12
            P,Fc,N,U=join(parts);mb=s.mat(BARK,map=s.tx[bk],col=bc,rough=.88,spec=.03,bump=1.0,uvd=1.0,x=(.55 if nm!='birch' else .1,0,0,0));a=s.mesh(mb,P,Fc,N,None,U);L=[d[f'scat{i}.g1.{k}'] for k in('position','color','wd','normal')]
            if nm=='pine':
                # a proper tip: the last metre and a half of the trunk grows short twigs all round, up to the point
                H_=11.;rq=np.random.default_rng(9);q4,c4=[],[]
                for yy in np.arange(H_-2.2,H_+.55,.17):
                    k_=(H_+.6-yy)/2.8;ln=.10+.62*k_**.8
                    for j in range(7):a_=j/7*6.283+yy*7+rq.random()*.5;d_=np.array([math.sin(a_),0,math.cos(a_)]);s_=np.array([d_[2],0,-d_[0]]);b_=np.array([0,yy,0]);tp_=b_+d_*ln+np.array([0,.10*ln+.30*(1-k_)*ln-.18*k_*ln,0]);md=(b_+tp_)/2;q4+=[b_,md+s_*.085,tp_,md-s_*.085];c4+=[np.array([.80,.95,.86])*(.80+.25*rq.random())]*4
                L[0]=np.concatenate([L[0],np.array(q4,f4)]);L[1]=np.concatenate([L[1],np.array(c4,f4)])
                P,Fc,N,C,U,m=needles(L[0],L[1],L[3],5)
                # the dark heart of the crown: old twigs so dense that no sky shines through (else far pines would twinkle)
                a_=np.linspace(0,2*np.pi,25);y_=np.linspace(.235,.955,40);r_=(.36*(3.*(1-y_)+.25)*(1+.16*np.sin(np.arange(40)*2.1)))[:,None]*(1+.14*np.sin(a_*5+y_[:,None]*31));cp=np.stack([np.sin(a_)*r_,np.broadcast_to(y_[:,None]*H_,r_.shape),np.cos(a_)*r_],-1);j_,i_=np.meshgrid(np.arange(39),np.arange(24),indexing='ij');q_=(j_*25+i_).ravel()+len(P);Fc=np.concatenate([Fc,np.stack([q_,q_+1,q_+25],1),np.stack([q_+1,q_+26,q_+25],1)]).astype(np.uint32);cp=cp.reshape(-1,3);N=np.concatenate([N,nrm(cp*[1,0,1]+[0,.02,0])]).astype(f4);P=np.concatenate([P,cp]).astype(f4);C=np.concatenate([C,np.full((len(cp),3),.16)]).astype(f4);U=np.concatenate([U,np.full((len(cp),2),.4)]).astype(f4)
                W=None;ml=s.mat(NEEDLE,map=s.tx['sw_leaves_pine'],col=(1.15,1.12,1.0),rough=.7,spec=.02,trans=.34);tm=[1.1,1.1,1.0]
            else:P,Fc,N,C,U,W,m=leaves(*L,lk,times,sc,i);ml=s.mat(LEAF,map=s.tx['sw_leaves_oak'],rough=.42,spec=.04,trans=.62)
            b=s.mesh(ml,P,Fc,N,C,U);h=float(P[:,1].max());r=float(np.hypot(P[:,0],P[:,2]).max());bl=s.blas([a,b],0);s.tree.append(dict(name=nm,bl=bl,h=h,r=r,leaf=b,P=P,W=W,n=m,tris=len(Fc)));s.count[nm]=dict(leaves=m,tris=len(Fc)+len(parts))
        gT=s.gT=s.group();M=[];ix=[];ti=[];s.TP=[]
        for k,i in enumerate((6,7,8,9)):it=d[f'scat{i}.it'];M.append(m34(d[f'scat{i}.M']));ix.append(np.full(len(it),s.tree[k]['bl']));t=it[:,5:6];ti.append(np.concatenate([t,t,t,it[:,4:5]],1))
        s.TM,s.Tix,s.Tt=np.concatenate(M),np.concatenate(ix),np.concatenate(ti);s.count['trees']=len(s.TM)
    # ---- the far trees: each kind photographed from 8 sides, 192 x 256 dots a photograph, as in the game
    def photos(s):
        TW,TH=192,256;f=CACHE+'photos.npz';s.dim=[(q['r']*1.04,q['h']*.52,q['h']*.5) for q in s.tree]
        if not os.path.exists(f):
            A=np.zeros((TH*4,TW*8,4),np.uint8);B=np.zeros((TH*4,TW*8,4),np.uint8);s.put()
            for k,q in enumerate(s.tree):
                s.crowd(s.gT,[place()]+[place((0,900,0))]*(k+1),[q['bl']]*(k+2));s.commit();hw,hh,cy=s.dim[k]
                for v in range(8):
                    an=v*math.pi/4;d=f32([math.sin(an)*40,cy,math.cos(an)*40, math.cos(an)*hw,0,-math.sin(an)*hw, 0,hh,0, -math.sin(an),0,-math.cos(an)]);o=np.zeros((TH,TW,7),f4);D.hill_photo(s.w,p(d),TW,TH,64,p(o));al=o[...,6:7];c=np.where(al>0,o[...,:3]/np.maximum(al,1e-3),0);n=nrm(o[...,3:6]);c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
                    c=(np.clip(c,0,1)*255).astype(np.uint8);hole=(al[...,0]<.02).astype(np.uint8);c=cv2.inpaint(c,hole,3,cv2.INPAINT_TELEA) if hole.any() else c;y,x=k*TH,v*TW;A[y:y+TH,x:x+TW,:3]=c;A[y:y+TH,x:x+TW,3]=np.clip(al[...,0]*255,0,255);B[y:y+TH,x:x+TW,:3]=np.where(al>.02,n*.5+.5,.5)*255;B[...,3]=255
            for k in range(4):      # the photograph of the directions is softened a little, or it would draw a dark line round every leaf
                for v in range(8):y,x=k*TH,v*TW;q=B[y:y+TH,x:x+TW,:3]/127.5-1;m=(A[y:y+TH,x:x+TW,3:]>20).astype(f4);g=ndi.gaussian_filter(q*m,(2.2,2.2,0))/np.maximum(ndi.gaussian_filter(m,(2.2,2.2,0)),.02);out=np.stack(np.meshgrid(np.linspace(-1,1,TW),np.linspace(1,-1,TH)),-1);n=nrm(g*.75+q*.25*m+1e-4);B[y:y+TH,x:x+TW,:3]=(n*.5+.5)*255
            np.savez_compressed(f,A=A,B=B);cv2.imwrite(CACHE+'photos.png',cv2.cvtColor(A,cv2.COLOR_RGBA2BGRA))
        z=np.load(f);ta,tb=s.tex(z['A']),s.tex(z['B']);m=s.mat(CARD,map=ta,nrm=tb,rough=.9,spec=.02);s.cardbl=[]
        for k in range(4):
            for v in range(8):e=.5/TW/8;u0,u1=v/8+e,(v+1)/8-e;v0,v1=k/4+.5/TH/4,(k+1)/4-.5/TH/4;s.cardbl.append(s.blas([s.mesh(m,[[-1,-1,0],[1,-1,0],[-1,1,0],[1,1,0]],[[0,1,2],[1,3,2]],None,None,[[u0,v1],[u1,v1],[u0,v0],[u1,v0]])]))
        s.crowd(s.gT,s.TM,s.Tix,s.Tt);s.far=s.d['scat10.it'];s.gC=s.group();s.count['far trees']=len(s.far)
    # ---- the land: the game's own heights, eight times finer, with the relief of earth and rock
    def ground(s):
        L=s.d['L4'];NX,NV,ST,X0,V0=[L[k] for k in('NX','NV','ST','X0','V0')];s.L=L;H=s.d['L4.HG'].astype(float);s.HG=H;s.DP=s.d['L4.DP'];spl=s.d['ground.spl'];col=s.d['ground.col'].copy();q=8;f=CACHE+'ground.npy'
        if not os.path.exists(f):
            ny,nx=(NV-1)*q+1,(NX-1)*q+1;h=ndi.zoom(H,(ny/NV,nx/NX),order=3,mode='nearest',grid_mode=False).astype(f4);x=X0+np.arange(nx)*ST/q;v=V0+np.arange(ny)*ST/q;up=lambda a:cv2.resize(a.astype(f4),(nx,ny),interpolation=cv2.INTER_LINEAR);X,Vv=np.meshgrid(x.astype(f4),v.astype(f4));Z=G4-Vv
            gx=lambda a:ndi.map_coordinates(a,[(Vv-V0)/ST,(X-X0)/ST],order=1,mode='nearest').astype(f4)
            dirt,rock,sand=[gx(spl[...,k]) for k in range(3)];l=lum(s.dirt);l=ndi.gaussian_filter(l,1.5,mode='wrap');ld=bil(l,X*.3,Z*.3)-l.mean();h+=dirt*(ld*.10)+.018*dirt*(vnoise(X*2.1,Z*2.1)-.5);h+=(1-dirt)*(1-rock)*.05*(vnoise(X*1.3,Z*1.3)-.5)
            hx=np.gradient(h,ST/q,axis=1);hv=np.gradient(h,ST/q,axis=0);n=nrm(np.stack([-hx,np.ones_like(h),hv],-1));lc=lum(s.cliff);lc=ndi.gaussian_filter(lc,2.,mode='wrap');lc=lc-lc.mean();an=np.abs(n);bz=an[...,0]/(an[...,0]+an[...,2]+1e-4)
            r=bil(lc,X*.1,-h*.13)*(1-bz)+bil(lc,Z*.1,-h*.13)*bz;rk=sst(.25,.6,rock);dp=(r*1.05+.35*(vnoise(X*.8+h*.7,Z*.8)-.5)+.10*(vnoise(X*3.1,Z*3.1+h*3)-.5))*rk;P=np.stack([X,h,Z],-1)+n*dp[...,None];np.save(f,P.astype(f4))
        P=np.load(f);wl=np.full((NV,NX),-99.,f4);xx,vv=np.meshgrid(X0+np.arange(NX)*ST,V0+np.arange(NV)*ST)
        for k in('lake','pool','tarn'):o=L[k];a=np.arctan2(vv-o['v'],xx-o['x']);R=o['r']*(1+.17*np.sin(3*a+1)+.09*np.sin(5*a+2));wl=np.where(np.hypot(xx-o['x'],vv-o['v'])<R*1.35,o['L'],wl)
        ss_=s.d['L4.SS'];st=lambda a,b,x:sst(a,b,x);bed=9.72-(9.72-6.18)*(.76*ss_+.08*st(.27,.3,ss_)+.08*st(.52,.55,ss_)+.08*st(.74,.77,ss_));wl=np.where((s.d['L4.DS']<4.2)&(wl<-50),bed+.27,wl);wl=np.where((s.d['L4.DB']<2.)&(vv>105.3)&(wl<-50),22.5,wl).astype(f4);s.wl=wl
        D.hill_ground(s.w,NX,NV,F(X0),F(G4-V0),F(ST),p(f32(col)),p(f32(spl)),p(f32(s.DP)),p(f32(wl)));mg=s.mat(GROUND,map=s.tg,rough=.92,spec=.03);b=[s.blas([s.grid(mg,P,None,0)])];s.count['ground']=2*(P.shape[0]-1)*(P.shape[1]-1)
        # outside the cliffs: the game's coarse skirt of land, drawn finer
        mo=s.mat(GROUND,map=s.tg,rough=.92,spec=.03,x=(1,0,0,0));s.mo=mo
        for R,st in((260,1.0),(900,6.)):
            x=np.arange(-R,R+.1,st);v=75+np.arange(-R,R+.1,st);X,Vv=np.meshgrid(x,v);Y=s.apron(X,Vv);inn=(np.abs(X)<74)&(Vv>0)&(Vv<149);Y=np.where(inn,Y-30,Y)
            if R>300:Y=np.where(np.maximum(np.abs(X),np.abs(Vv-75))<R*0+252,Y-14,Y)
            b.append(s.blas([s.grid(mo,np.stack([X,Y,G4-Vv],-1),None,0)]))
        s.gG=s.group();s.crowd(s.gG,[place()]*3,b)
    def hv(s,x,v):
        L=s.L;x,v=np.broadcast_arrays(np.asarray(x,float),np.asarray(v,float));o=ndi.map_coordinates(s.HG,[(np.atleast_1d(v)-L['V0'])/L['ST'],(np.atleast_1d(x)-L['X0'])/L['ST']],order=1,mode='nearest');return float(o[0]) if x.ndim==0 else o
    def y(s,x,z):return float(s.hv(x,G4-z))
    def apron(s,x,v):e=np.maximum.reduce([np.abs(x)-75,v-150,-1-v,np.zeros_like(x)]);y=s.hv(np.clip(x,-75,75),np.clip(v,-1,150))-np.minimum(e*.22,15)+(vnoise(x/23+2,v/23)-.5)*15*sst(0,30,e)+(vnoise(x/90,v/90+4)-.5)*30*sst(60,200,e)-np.where(v<0,12*sst(0,12,-v-1),0);y=np.where((v<-1)&(np.abs(x)<150),np.minimum(y,-3.5),y);return y-.25
    # ---- rocks: three sculptures of 2,093,058 triangles each
    def stones(s):
        S=HERE+'/data/sculpt/';s.sc=lambda n:(np.load(S+n+'_p.npy'),np.load(S+n+'_c.npy'));ms=s.ms=s.mat(STONE,rough=.9,spec=.035,bump=1.);M=[];ix=[]
        for k,i in(('A',3),('B',4),('C',5)):P,c=s.sc('rock'+k);n=grid_nrm(P[::16,::16]);fl=(n*P[::16,::16]).sum()<0;b=s.blas([s.grid(ms,P,c,int(fl))]);m=m34(s.d[f'scat{i}.M']);M.append(m);ix.append(np.full(len(m),b));s.count['rock'+k]=2*(P.shape[0]-1)*(P.shape[1]-1);s.__dict__['bl'+k]=b
        s.gR=s.group();M=np.concatenate(M);ix=np.concatenate(ix);s.count['rocks']=len(M);s.crowd(s.gR,M,ix)
        # pebbles on the paths and the banks: the same three rocks, very small
        rg=np.random.default_rng(3);n=26000;x=rg.uniform(-70,70,n);v=rg.uniform(1,146,n);L=s.L;gi=lambda a:ndi.map_coordinates(a,[(v-L['V0'])/L['ST'],(x-L['X0'])/L['ST']],order=1);dp,d2,ds=gi(s.DP),gi(s.d['L4.D2']),gi(s.d['L4.DS']);sand=gi(s.d['ground.spl'][...,2])
        pr=np.maximum.reduce([.42*sst(1.7,1.0,np.abs(dp-.3)),.3*sst(1.1,.6,d2),.5*sst(3.4,1.6,ds),.35*(sand>.4)]);k=rg.random(n)<pr;x,v=x[k],v[k];h=s.hv(x,v);sz=np.exp(rg.normal(-3.35,.5,len(x)));sz=np.clip(sz,.012,.11)
        s.gP=s.group();s.crowd(s.gP,[place((a,c+.15*e,G4-b),r,(e*1.2,e*.75,e)) for a,b,c,e,r in zip(x,v,h,sz,rg.uniform(0,6.28,len(x)))],np.array([s.blA,s.blB,s.blC])[rg.integers(0,3,len(x))],np.stack([rg.uniform(.75,1.15,len(x))]*3+[x*0],1)*np.array([1.05,.98,.9,1]))
    # ---- things swept along a line, wearing a sculpture
    def sweep(s,ring,nor,h,c,u,v,mat,flip=0,k=1.):
        """ring,nor (L,K,3); u,v: where on the sculpture (0..1)"""
        H=bil(h,u,v);P=ring+nor*(H*k)[...,None];C=bil(c.astype(f4),u,v);return s.grid(mat,P,np.clip(C,0,255).astype(np.uint8),flip)
    def beam(s,w,l,dp,org,seed,mat):
        """a wooden bar: length along y from org"""
        P,c=s.wood;h=P[...,2];per=2*(w+dp);K=int(per/.009)|1;Lc=max(int(l/.012),24);t=np.linspace(0,1,K);r=.014;q=t*4;sd=np.floor(q)%4;f=q-np.floor(q);hx,hz=w/2,dp/2
        x=np.where(sd==0,-hx+2*hx*f,np.where(sd==1,hx,np.where(sd==2,hx-2*hx*f,-hx)));z=np.where(sd==0,hz,np.where(sd==1,hz-2*hz*f,np.where(sd==2,-hz,-hz+2*hz*f)));n=nrm(np.stack([x/hx,z/hz],1)**7);cr=np.maximum(np.abs(x)/hx,0)*np.maximum(np.abs(z)/hz,0);x=x*(1-.06*cr**8);z=z*(1-.06*cr**8)
        y=np.linspace(0,1,Lc);cap=np.minimum(1,np.minimum(y,1-y)*Lc/1.5);X=x[None]*cap[:,None];Z=z[None]*cap[:,None];ring=np.stack([X+org[0],np.broadcast_to((org[1]+y*l)[:,None],X.shape),Z+org[2]],-1);nor=np.broadcast_to(np.stack([n[:,0],n[:,0]*0,n[:,1]],1)[None],ring.shape)*np.minimum(1,cap)[:,None,None]
        u=np.broadcast_to((y*l/4+seed*.37)[:,None],X.shape);v=np.broadcast_to((t*per+seed*.21)[None],X.shape);return s.sweep(ring,nor,h,c,u,v,mat,1,.6)
    def mill(s):
        S=s.L['S'];s.mp=mp=np.array([S['x'],s.L['HS']-.05,G4-S['v']-2]);P,c=s.sc('tower');mt=s.mat(STONE,rough=.9,spec=.035,bump=1.);fl=lambda P,ref:int((grid_nrm(P[::16,::16])*ref(P[::16,::16])).sum()<0);rad=lambda P:P*np.array([1,0,1]);a=s.grid(mt,wrapcol(P),wrapcol(c),fl(P,rad));P2,c2=s.sc('roof');mr=s.mat(STONE,rough=.75,spec=.04,bump=.5);b=s.grid(mr,wrapcol(P2),wrapcol(c2),fl(P2,rad))
        s.count['tower']=2*P.shape[1]*(P.shape[0]-1);s.count['roof']=2*P2.shape[1]*(P2.shape[0]-1);s.wood=s.sc('planks');mw=s.mw=s.mat(STONE,rough=.7,spec=.04,bump=.35,col=(.92,.86,.80))
        # the wooden ring under the cap, the axle, the ball on top
        h,cw=s.wood[0][...,2],s.wood[1];th=np.linspace(0,2*np.pi,1025);pf=np.array([(1.9,8.66),(2.4,8.53),(3.05,8.34),(3.14,8.30),(3.19,8.34),(3.20,8.41),(3.17,8.46),(3.05,8.47)]);t=np.linspace(0,len(pf)-1,90);r=np.interp(t,np.arange(len(pf)),pf[:,0]);y=np.interp(t,np.arange(len(pf)),pf[:,1]);R=np.stack([np.sin(th)[None]*r[:,None],np.broadcast_to(y[:,None],(90,1025)),np.cos(th)[None]*r[:,None]],-1);N=grid_nrm(R);ry=s.sweep(R,N,h,cw,np.broadcast_to(th[None]/(2*np.pi)*5,R.shape[:2]),np.broadcast_to((t/40)[:,None],R.shape[:2]),mw,0,.5)
        th=np.linspace(0,2*np.pi,129);z=np.linspace(0,1,120);rr=np.where(z>.98,(1-z)/.02,1)*np.interp(z,[0,.8,.82,.9,.92,1],[.34,.31,.40,.40,.30,.29]);R=np.stack([np.cos(th)[None]*rr[:,None],np.sin(th)[None]*rr[:,None]+7,np.broadcast_to((2.0+1.62*z)[:,None],(120,129))],-1);N=nrm(np.stack([np.cos(th),np.sin(th),0*th],1))[None]*np.ones((120,1,1));ax=s.sweep(R,N,h,cw,np.broadcast_to((z*.4)[:,None],R.shape[:2]),np.broadcast_to(th[None]/6.28*2,R.shape[:2]),mw,0,.5)
        ph=np.linspace(0,np.pi,49);R=np.stack([np.sin(ph)[:,None]*np.sin(th)[None]*.2,np.cos(ph)[:,None]*np.ones((1,129))*.2+12.3,np.sin(ph)[:,None]*np.cos(th)[None]*.2],-1);ball=s.grid(mw,R,np.full((49,129,4),(118,72,40,120),np.uint8),1)
        bt=s.blas([a,b]);bw=s.blas([ry,ax,ball]);n=0
        # one arm: spar, two side bars, six cross bars, canvas
        A=[s.beam(.17,4.7,.15,(0,0,0),1,mw),s.beam(.075,3.4,.075,(.24,1.25,.03),2,mw),s.beam(.075,3.4,.075,(1.34,1.25,.03),3,mw)];cb=[]
        for j in range(6):cb.append(s.beam(.075,1.17,.075,(0,0,0),4+j,mw))
        Pc,cc=s.sc('canvas');U,Vv=Pc[...,0]/3.3,Pc[...,1]/1.1;nn=Pc[...,2];bil_=-.085*np.sin(U*np.pi)*np.sin(Vv*np.pi)-.018*np.abs(np.sin(U*np.pi*5))*np.sin(Vv*np.pi);R=np.stack([.79+(Vv-.5)*1.08,2.95+(U-.5)*3.34,-.005+bil_+nn],-1);mc=s.mat(STONE,rough=.92,spec=.02,bump=.25,trans=.35,x=(1,0,0,0));A.append(s.grid(mc,R,cc,0));s.bArm=s.blas(A);s.bCross=s.blas([cb[0]]);s.nArm=sum(1 for _ in A)
        s.gM=s.group();s.crowd(s.gM,[place(mp,math.pi),place(mp)],[bt,bw]);s.gS=s.group();s.crossM=[np.eye(4) for _ in range(6)]
        # paving
        Pp,cp=s.sc('paving');mp_=s.mat(STONE,rough=.85,spec=.04,bump=.8);s.bPave=s.blas([s.grid(mp_,Pp,cp,1)]);s.count['paving']=2*511*511;M=[]
        for cx,cz,y,n,keep in((S['x'],mp[2]+1,s.L['HS']+.04,3,lambda i,j:math.hypot(i,j-.4)<3.3),(s.L['ruins']['x'],G4-s.L['ruins']['v'],s.L['HR']+.04,2,lambda i,j:math.hypot(i,j)<2.4 and (i*7+j*3)%5!=1)):
            for j in range(-n,n+1):
                for i in range(-n,n+1):
                    if keep(i,j):M.append(place((cx+i*2.5,y-.012,cz+j*2.5),math.pi/2*((i+j)&1)))
        M=[m for m in M if m[11]>-350];s.gV=s.group();s.count['paving tiles in the ruins']=len(M)
        # round the mill: the same flagstones laid out as one round place, whole stones up to its edge
        R=8.9;q=.0125;ax=np.arange(-R,R+q,q);X,Z=np.meshgrid(ax+S['x'],ax+mp[2]+1);pt=np.random.default_rng(4).random((16,2));o=np.stack(np.meshgrid(np.arange(-3,11),np.arange(-161,-149)),-1).reshape(-1,2);pw=(pt[None]+o[:,None]).reshape(-1,2)*2.5;from scipy.spatial import cKDTree
        dd,ii=cKDTree(pw).query(np.stack([X.ravel(),Z.ravel()],1),k=2,workers=2);sd=pw[ii[:,0]];ed=((dd[:,1]-dd[:,0])).reshape(X.shape);rr=np.hypot(sd[:,0]-S['x'],sd[:,1]-mp[2]-1);h_=vnoise(sd[:,0]*3.1,sd[:,1]*2.7);on=(rr<7.35+1.0*h_).reshape(X.shape);tone=(.90+.20*vnoise(sd[:,0]*7.7+3,sd[:,1]*5.1)).reshape(X.shape);tx=((vnoise(sd[:,0]*5.3,sd[:,1]*9.1)-.5).reshape(X.shape)*(X-sd[:,0].reshape(X.shape))+(vnoise(sd[:,0]*2.3+8,sd[:,1]*4.1)-.5).reshape(X.shape)*(Z-sd[:,1].reshape(X.shape)))*.03
        Hp=bil(Pp[...,1],X/2.5,Z/2.5);inside=sst(.014,.050,ed);y=s.L['HS']+.030+Hp*1.0+(tx+.012*(h_.reshape(X.shape)-.5))*inside;y=np.where(on,y,np.minimum(s.hv(X,G4-Z),s.L['HS'])-.25);cc=bil(cp.astype(f4),X/2.5,Z/2.5);earth=np.array([104,82,58.])*(.8+.4*vnoise(X*9,Z*9))[...,None];k=sst(.030,.008,ed)[...,None]*.85;c3=cc[...,:3]*tone[...,None]*(1-.22*sst(.12,.03,ed))[...,None];c3=c3*(1-k)+earth*k;cc=np.concatenate([np.clip(c3,0,255),cc[...,3:]],-1).astype(np.uint8);bp=s.blas([s.grid(mp_,np.stack([X,y,Z],-1),cc,1)]);s.count['mill place']=2*(len(ax)-1)**2
        s.crowd(s.gV,M+[place()],[s.bPave]*len(M)+[bp])
        step=s.box(2.2,.34,1.3,3,paved=True);s.gZ=s.group();s.Z=[(place((S['x'],s.L['HS']+.08,mp[2]+3.3)),step)]
    def box(s,w,h,dp,seed,paved=False):
        """a block of old wall: four sides and a top, all with the relief of the sculpted wall"""
        P,c=s.sc('wall');Hm=P[...,2]-.02;per=2*(w+dp);K=max(int(per/.012),32);L=max(int((h+min(w,dp)/2)/.012),24);t=np.linspace(0,1,K+1);a=t*per;x=np.select([a<w,a<w+dp,a<2*w+dp],[-w/2+a,np.full_like(a,w/2),w/2-(a-w-dp)],-w/2);z=np.select([a<w,a<w+dp,a<2*w+dp],[np.full_like(a,dp/2),dp/2-(a-w),np.full_like(a,-dp/2)],-dp/2+(a-2*w-dp));q=np.linspace(0,1,L)*(h+min(w,dp)/2);side=q<h;y=np.where(side,q,h);k=np.where(side,1,1-(q-h)/(min(w,dp)/2));m=min(w,dp)/2
        X=np.where(side[:,None],x[None],np.sign(x)[None]*np.maximum(np.abs(x)[None]-(q-h)[:,None],np.maximum(0,w/2-m)*(np.abs(x)[None]>0)));X=np.where(side[:,None],x[None],np.clip(x[None],-(w/2-(q-h)[:,None]),(w/2-(q-h)[:,None])));Z=np.where(side[:,None],z[None],np.clip(z[None],-(dp/2-(q-h)[:,None]),(dp/2-(q-h)[:,None])))
        R=np.stack([X,np.broadcast_to(y[:,None]-h/2,X.shape),Z],-1);nx=np.select([a<w,a<w+dp,a<2*w+dp],[0*a,0*a+1,0*a],-1.);nz=np.select([a<w,a<w+dp,a<2*w+dp],[0*a+1,0*a,0*a-1],0.);f=np.clip((q-h)/.03+.5,0,1)[:,None];N=nrm(np.stack([nx[None]*(1-f),np.broadcast_to(f,X.shape),nz[None]*(1-f)],-1));u=np.broadcast_to(a[None]/4+seed*.31,X.shape);v=np.where(side[:,None],1-(y[:,None])/2,.3+Z/2);u=np.where(side[:,None],u,X/4+seed*.17)
        return s.blas([s.sweep(R,N,Hm,c,u,v,s.ms,0,1.)])
    def old(s):
        d=s.d;Q=d['set'];P,c=s.sc('column');Hc=P[...,2];th=np.linspace(0,2*np.pi,513)
        for i,(h,rs,cap) in zip((10,11,12,13,15,16,17,18),((2.0,2,0),(3.2,2,1),(3.7,1.25,1),(3.7,1.25,1),(2.1,1,0),(.9,1,0),(3.0,1,1),(1.5,1,0))):
            pr=[(.64,0),(.64,.16),(.5,.26),(.45,.42),(.45,h-.34)]+([(.5,h-.26),(.62,h-.1),(.62,h)] if cap else [(.44,h)]);pr.append((.0,h));a=np.array(pr);sg=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))];n=int(sg[-1]/.012);t=np.linspace(0,sg[-1],n);r=np.interp(t,sg,a[:,0])*rs;y=np.interp(t,sg,a[:,1]);top=y>=h-1e-4
            br=(vnoise(np.cos(th)*2.3+i,np.sin(th)*2.3)-.5)*(.0 if cap else .45);Y=np.broadcast_to(y[:,None],(n,513))+np.where((y>h-.5)[:,None],br[None]*sst(h-.5,h,y)[:,None]*np.minimum(r/(.44*rs),1)[:,None],0);R=np.stack([np.sin(th)[None]*r[:,None],Y,np.cos(th)[None]*r[:,None]],-1);N=np.where(top[:,None,None],np.array([0,1.,0]),nrm(np.stack([np.sin(th),0*th,np.cos(th)],1))[None]);b=s.blas([s.sweep(R,N,Hc,c,np.broadcast_to(th[None]/6.2832,Y.shape),np.where(top[:,None],.1+R[...,0]*.1,1-Y/3),s.ms,1,rs*1.)]);s.Z.append((place(Q[i]['mw'][12:15]),b))
        for i,(w,h,dp) in zip((9,14,19,20,21),((1.8,1.85,1.8),(5.2,.65,1.3),(3.8,2.5,.8),(1.7,3.6,.8),(.8,3.2,5.4))):s.Z.append((place(Q[i]['mw'][12:15]),s.box(w,h,dp,i)))
        # the stone bridge
        x0,x1,v0,v1=2.3,5.7,46.2,55.;ya,yb=s.hv(4,v0)+.05,s.hv(4,v1)+.05;t=np.linspace(0,1,700);dy=ya+(yb-ya)*t+.95*np.sin(t*np.pi);z=G4-(v0+(v1-v0)*t);Pp,cp=s.sc('paving');hp=Pp[...,1];x=np.linspace(x0-.02,x1+.02,280);R=np.stack([np.broadcast_to(x[None],(700,280)),np.broadcast_to(dy[:,None],(700,280)),np.broadcast_to(z[:,None],(700,280))],-1);mp_=s.mat(STONE,rough=.85,spec=.04,bump=.8);deck=s.sweep(R,np.broadcast_to(np.array([0,1.,0]),R.shape),hp,cp,(R[...,0]-x0)/2.5,-R[...,2]/2.5,mp_,0,1.);W,cw=s.sc('wall');hw=W[...,2]-.02;par=[deck]
        yu=dy-.45-(.55*np.abs(t-.5)*2)**2*1.6
        for sx,xi in((-1,x0),(1,x1)):
            K=170;a=np.linspace(0,1,K);cor=[(xi+sx*.25,0),(xi+sx*.25,1),(xi+sx*.27,1.04),(xi+sx*.13,1.09),(xi-sx*.01,1.04),(xi,1.),(xi,.55)];ca=np.array(cor);sg=np.r_[0,np.cumsum([.9,.05,.15,.15,.05,.45])];q=a*sg[-1];X=np.interp(q,sg,ca[:,0]);fy=np.interp(q,sg,ca[:,1]);Yt=np.where(fy<=1,yu[:,None]+(dy+.42-yu)[:,None]*fy[None],dy[:,None]+.42+(fy[None]-1)*1.);R=np.stack([np.broadcast_to(X[None],Yt.shape),Yt,np.broadcast_to(z[:,None],Yt.shape)],-1);N=grid_nrm(R);out=(N[:,20,0]*sx).mean()<0;N=-N if out else N;par.append(s.sweep(R,N,hw,cw,np.broadcast_to((t*8.8/4)[:,None],Yt.shape),np.broadcast_to((q/2+.1)[None],Yt.shape),s.ms,int(out),1.))
            # the arch under it
        x=np.linspace(x0-.25,x1+.25,40);R=np.stack([np.broadcast_to(x[None],(700,40)),np.broadcast_to(yu[:,None],(700,40)),np.broadcast_to(z[:,None],(700,40))],-1);par.append(s.sweep(R,np.broadcast_to(np.array([0,-1.,0]),R.shape),hw,cw,R[...,2]/4,R[...,0]/2,s.ms,1,1.));s.Z.append((place(),s.blas(par)))
        # fallen logs
        lb=s.im['sw_bark'];mb=s.mat(BARK,map=s.tx['sw_bark'],col=(.80,.70,.62),rough=.9,spec=.03,bump=1.2,uvd=.6,x=(.9,0,0,0))
        for xa,va,xb,vb,r,lift in((-29.5,76.2,-22.2,82.6,.62,.5),(-52,60,-45.5,61.5,.5,0),(-35.5,46,-30,43,.45,0),(-60,84,-55,88.5,.55,0)):
            A=np.array([xa,s.hv(xa,va)+r*.55+lift,G4-va]);B=np.array([xb,s.hv(xb,vb)+r*.55+lift,G4-vb]);d_=nrm(B-A);A=A-d_*.4;B=B+d_*.4;L=np.linalg.norm(B-A);n=int(L/.05);t=np.linspace(0,1,n);th=np.linspace(0,2*np.pi,97);X=nrm(np.cross(d_,[0,1,0]));Y=np.cross(X,d_);dd=X[None]*np.cos(th)[:,None]+Y[None]*np.sin(th)[:,None];u=np.broadcast_to(th[None]/6.283*2,(n,97));v=np.broadcast_to((t*L/2.2)[:,None],(n,97));R0=r*(1-.14*t)[:,None]*(1+.05*np.sin(th*3+t[:,None]*4))+.10*(bil(lb,u,v)-lb.mean());pc=(A+(B-A)*t[:,None])[:,None]+dd[None]*R0[...,None];N=grid_nrm(pc[:,:-1],True);N=np.concatenate([N,N[:,:1]],1);N*=np.sign((N*dd[None]).sum(-1,keepdims=True));j,i=np.meshgrid(np.arange(n-1),np.arange(96),indexing='ij');q=(j*97+i).ravel();Fc=np.concatenate([np.stack([q,q+1,q+97],1),np.stack([q+1,q+98,q+97],1)]);m=[s.mesh(mb,pc.reshape(-1,3),Fc,N.reshape(-1,3),None,np.stack([u,v],-1).reshape(-1,2))]
            for e,cn in((0,A),(n-1,B)):rg=pc[e];rr=np.linspace(0,1,14);E=cn+(rg-cn)[None]*rr[:,None,None]+(d_*(-.02 if e==0 else .02))[None,None]*np.sin(rr*40)[:,None,None]*.2;g=np.full((14,97,4),255,np.uint8);w=.5+.5*np.sin(rr*46);g[...,:3]=(np.array([176,128,78])*(.72+.28*w[:,None,None])).astype(np.uint8);g[...,3]=220;m.append(s.grid(s.ms,E,g,int(e==0)))
            s.Z.append((place(),s.blas(m)))
        # bounce mushrooms
        cap=s.mat(PLAIN,map=s.tx['sw_mushcap'],rough=.38,spec=.045,uvd=.4);st=s.mat(PLAIN,map=s.tx['sw_cream'],rough=.8,trans=.0);th=np.linspace(0,2*np.pi,97)
        def lathe(pr,mat,uR,vR,flip=False):
            pr=np.array(pr);tt=np.linspace(0,1,48);sg=np.linspace(0,1,len(pr));r=np.interp(tt,sg,pr[:,0]);y=np.interp(tt,sg,pr[:,1]);r=ndi.gaussian_filter1d(r,1.2,mode='nearest');y=ndi.gaussian_filter1d(y,1.2,mode='nearest');R=np.stack([np.sin(th)[None]*r[:,None],np.broadcast_to(y[:,None],(48,97)),np.cos(th)[None]*r[:,None]],-1);N=grid_nrm(R);ref=R-np.array([0,.6,0]);N*=np.sign((N*ref).sum(-1,keepdims=True)+1e-9)*1.;j,i=np.meshgrid(np.arange(47),np.arange(96),indexing='ij');q=(j*97+i).ravel();return s.mesh(mat,R.reshape(-1,3),np.concatenate([np.stack([q,q+1,q+97],1),np.stack([q+1,q+98,q+97],1)]),N.reshape(-1,3),None,np.stack(np.broadcast_arrays(th[None]/6.283*uR,tt[:,None]*vR),-1).reshape(-1,2))
        a=np.linspace(0,np.pi/2,16);bm=s.blas([lathe([(1.25*math.sin(q),.9+.9*math.cos(q)) for q in a]+[(1.22,.84),(1.1,.80),(.4,.92)],cap,2,1),lathe([(.60,-.1),(.52,.05),(.44,.4),(.42,.7),(.5,.95)],st,2,1)])
        for i in(28,30,32):m=Q[i]['mw'];s.Z.append((place((m[12],m[13]-.9,m[14])),bm))
        s.crowd(s.gZ,[z[0] for z in s.Z],[z[1] for z in s.Z])
    # ---- lake, stream, falls
    def water(s):
        b=[];Q=s.d['set']
        for i,(amp,flow,cl) in{34:(.85,0,1.7),35:(.9,0,.9),36:(.55,0,.8),37:(1.25,1,.75),38:(1.2,1,.8)}.items():
            P=s.d[f'set{i}.position'];wa=s.d[f'set{i}.wa'];m=s.mat(WATER,uvd=cl,x=(0,0,amp,flow));C=np.repeat(np.clip(wa[:,3:4],0,1.6),3,1);b.append(s.blas([s.mesh(m,P,s.d[f'set{i}.tri'],np.tile(f4([[0,1,0]]),(len(P),1)),C)]))
        P=s.d['set39.position'].reshape(-1,2,3);n=len(P);t=np.linspace(0,n-1,160);A=np.stack([np.interp(t,np.arange(n),P[:,0,k]) for k in range(3)],1);B=np.stack([np.interp(t,np.arange(n),P[:,1,k]) for k in range(3)],1);u=np.linspace(0,1,90);R=A[:,None]*(1-u)[None,:,None]+B[:,None]*u[None,:,None];R[...,2]+=.12*(vnoise(u[None]*9,t[:,None]*.05)-.5)+.10*np.sin(u*np.pi)[None];mf=s.mat(FALL,rough=.5);b.append(s.blas([s.grid(mf,R,None,0)]));s.gW=s.group();s.crowd(s.gW,[place()]*len(b),b)
    # ---- 206,889 clumps of 14 blades
    def meadow(s,shapes=4,nd=16,nb=12,step=.02):
        mg=s.mat(GRASS,rough=.42,spec=.035,trans=.62);b0=None
        for q in range(shapes):
            P,Fc,N,C,U=tufts(11+q)
            for j in range(nd):
                a=j*2*math.pi/nd
                for k in range(nb):off=np.array([math.cos(a),0,math.sin(a)])*k*step;P2=P+off*(P[:,1:2]**2);b=s.blas([s.mesh(mg,P2,Fc,N,C,U)]);b0=b if b0 is None else b0
        M=m34(s.d['grass.M']);c=s.d['grass.col'];n=len(M);rg=np.random.default_rng(8);x,z=M[:,9],M[:,11];tone=(vnoise(x/6.3,z/6.3)-.5);dry=sst(.62,.85,vnoise(x/11+4,z/11));cc=c*np.stack([1.06+.35*tone+.30*dry,1.0+.10*tone+.02*dry,1.0-.1*tone],1);s.gB=s.group();base=np.concatenate([M,rg.integers(0,shapes,n)[:,None],np.full((n,1),.15)],1);s.gdef=(b0,shapes,nd,nb,step);s.grassb,s.grasst=base,np.concatenate([cc,rg.random((n,1))],1);D.hill_meadow(s.w,s.gB,n,p(f32(base)),p(f32(s.grasst)),b0,shapes,nd,nb,F(step));s.count['blades']=n*14;s.count['blade triangles']=len(Fc)//14;s.gB2=s.gB3=None;s.near=s.mesh(mg,np.zeros((3,3)),[[0,1,2]],np.ones((3,3)),np.ones((3,3)),np.zeros((3,2)));s.nearbl=s.blas([s.near]);s.gN=s.group();s.nearR=14.
    def bankgrass(s,n=150000,seed=21):
        """the steep banks of the mill's hill, where the game has none: clumps wherever the next one is far, off the path, off the stones; coloured like their neighbours"""
        from scipy.spatial import cKDTree;L=s.L;rg=np.random.default_rng(seed);x=rg.uniform(-32,44,n);v=rg.uniform(62,124,n);at=lambda a:ndi.map_coordinates(np.asarray(a,float),[(v-L['V0'])/L['ST'],(x-L['X0'])/L['ST']],order=1,mode='nearest');spl=s.d['ground.spl'];B=s.grassb;q=np.stack([B[:,9],G4-B[:,11]],1);T=cKDTree(q);d,i=T.query(np.stack([x,v],1));hm=s.hv(x,v);far=lambda k,r:np.hypot(x-k[0],v-k[1])>r
        k=(d>.26)&(d<9)&(at(s.DP)>1.15)&(at(spl[...,0])<.55)&(at(spl[...,2])<.3)&(hm>float(s.hv(0.,66.)));k&=far((s.mp[0],G4-s.mp[2]-1),8.4);x,v,i,d=x[k],v[k],i[k],d[k]
        # not closer to each other than the meadow is
        o=np.ones(len(x),bool);tr=cKDTree(np.stack([x,v],1))
        for a_,b_ in tr.query_pairs(.17):
            if o[a_] and o[b_]:o[b_]=False
        x,v,i=x[o],v[o],i[o];m=len(x);y=s.hv(x,v);sc=rg.uniform(.85,1.35,m);hh=rg.uniform(.30,.48,m)*(.75+.5*vnoise(x/4+1,v/4+8));M=np.stack([place((a_,b_-.04,G4-c_),d_,(e_,f_,e_),*rg.uniform(-.14,.14,2)) for a_,b_,c_,d_,e_,f_ in zip(x,y,v,rg.random(m)*6.3,sc,hh)]);c=s.grasst[i,:3]*rg.uniform(.86,1.10,m)[:,None];b0,sh,nd,nb,st=s.gdef;s.gB3=s.group();D.hill_meadow(s.w,s.gB3,m,p(f32(np.concatenate([M,rg.integers(0,sh,m)[:,None],np.full((m,1),.15)],1))),p(f32(np.concatenate([c,rg.random((m,1))],1))),b0,sh,nd,nb,F(st));s.count['bank clumps']=m
    def moregrass(s,x,v,n,r,seed=5,keep=None):
        """grass outside the cliffs, where the game has none: round (x,v), n clumps"""
        rg=np.random.default_rng(seed);a=rg.random(n)*6.2832;q=r*rg.random(n)**.62;X=x+np.cos(a)*q;Vv=v+np.sin(a)*q;k=(np.abs(X)>75)|(Vv>150)
        if keep is not None:k&=keep(X,Vv)
        X,Vv=X[k],Vv[k];Y=s.apron(X,Vv);lush=vnoise(X/4+1,Vv/4+8);t=np.clip(vnoise(X/9+2,Vv/9)*1.3-.15,0,1);n=len(X);sc=rg.uniform(.85,1.4,n)*(1+.35*np.clip(q[k]/30-1,0,2));hh=rg.uniform(.34,.52,n)*(.7+lush*.75);an=rg.random(n)*6.3;M=np.stack([place((a_,b_-.03,G4-c_),d_,(e_,f_,e_),*rg.uniform(-.12,.12,2)) for a_,b_,c_,d_,e_,f_ in zip(X,Y,Vv,an,sc,hh)]);w=rg.uniform(.85,1.12,n);c=np.stack([.2*mixf(.8,1.14,t)*w,.4*mixf(.9,1.06,t)*w,.06*mixf(.86,.66,t)],1);s.gB2=s.gB2 if s.gB2 is not None else s.group();b0,sh,nd,nb,st=s.gdef;D.hill_meadow(s.w,s.gB2,n,p(f32(np.concatenate([M,rg.integers(0,sh,n)[:,None],np.full((n,1),.15)],1))),p(f32(np.concatenate([c,rg.random((n,1))],1))),b0,sh,nd,nb,F(st));s.count['outside clumps']=n
    # ---- ferns, bushes, flowers, reeds, lily pads
    def under(s):
        d=s.d;P,Fc,N,C=ferns(77);mf=s.mat(FERN,rough=.5,spec=.04,trans=.55);bf=s.blas([s.mesh(mf,P,Fc,N,C)]);g='scat0.g0.';P,Fc,N,C,U,W,m=leaves(d[g+'position'],d[g+'color'],d[g+'wd'],d[g+'normal'],'elder',3,.62,4,spread=.45);ml=s.mat(LEAF,map=s.tx['sw_leaves_oak'],col=(.82,.92,.85),rough=.38,spec=.045,trans=.55);bb=s.blas([s.mesh(ml,P,Fc,N,C,U)])
        P,Fc,N,C=petals();cen=C[:,0]<0;mp=s.mat(FLOWER,rough=.6,spec=.03,trans=.55);mc=s.mat(PLAIN,col=(1.,.62,.05),rough=.7,x=(0,0,0,9));ms=s.mat(PLAIN,col=(.10,.24,.03),rough=.6,trans=.3,x=(0,0,0,9));ip=(~cen[Fc]).all(1);C=np.where(cen[:,None],1,C);st=[];th=np.linspace(0,2*np.pi,6);R=np.stack([np.stack([np.cos(th)*r,0*th+y,np.sin(th)*r],1) for y,r in((0,.017),(.5,.013),(1.,.011))]);q=np.concatenate([np.stack([j*6+np.arange(5),j*6+np.arange(5)+1,j*6+np.arange(5)+6],1) for j in range(2)]+[np.stack([j*6+np.arange(5)+1,j*6+np.arange(5)+7,j*6+np.arange(5)+6],1) for j in range(2)]);bl=s.blas([s.mesh(mp,P,Fc[ip],N,C),s.mesh(mc,P,Fc[~ip],N),s.mesh(ms,R.reshape(-1,3),q)])
        s.gU=s.group();M=[];ix=[];ti=[];s.wk=[]
        for i,b,k in((2,bf,.12),(0,bb,.03),(1,bl,.15)):m=m34(d[f'scat{i}.M']);M.append(m);ix.append(np.full(len(m),b));c=np.ones((len(m),4),f4);n=len(m);rg=np.random.default_rng(i);c[:,:3]=lin(d['scat1.col'])*.9+.02 if i==1 else rg.uniform(.85,1.15,(n,1));ti.append(c);s.wk.append(np.full(n,k))
        s.UM,s.Uix,s.Ut,s.wk=np.concatenate(M),np.concatenate(ix),np.concatenate(ti),np.concatenate(s.wk);s.count['ferns'],s.count['bushes'],s.count['flowers']=4455-0,374,0;s.count['ferns']=len(M[0]);s.count['bushes']=len(M[1]);s.count['flowers']=len(M[2])
        # reeds: blades and bulrushes where the game has two crossed cards; lily pads: round leaves on the water
        P=d['set41.position'].reshape(-1,3);T=d['set41.tri'] if 'set41.tri' in d.J else None;n=len(P)//6 if len(P)%4 or len(P)==348 and T is None else len(P)//4;q=P.reshape(n,-1,3);base=q.min(1)*[0,1,0]+q.mean(1)*[1,0,1];hh=q[...,1].max(1)-q[...,1].min(1);base,hh=base[::2],hh[::2];rg=np.random.default_rng(6);V_,F_,N_,C_=[],[],[],[];Vb,Fb,Nb=[],[],[];nb=nv=0
        for b,h in zip(base,hh):
            for e in range(26):
                a=rg.random()*6.28;r=.34*math.sqrt(rg.random());o=b+np.array([math.cos(a)*r,0,math.sin(a)*r]);L=h*(.55+.45*rg.random())*.98;ya=a+rg.normal()*.6;dr=np.array([math.cos(ya),0,math.sin(ya)]);sd=np.array([-dr[2],0,dr[0]]);ln=.10+.42*rg.random()**2;rows=7;c=np.array([.16,.27,.035])*rg.uniform(.8,1.2);cat=e<4
                if cat:ln*=.25;L=h*(.80+.22*rg.random())
                for i in range(rows+1):t=i/rows;w=(.0065 if cat else .017*(1-t**2.2)+.001);ce=o+dr*(ln*L*t*t)+np.array([0,L*(t-ln*.25*t**3),0]);[V_.append(ce+sd*w*z) or N_.append(nrm(dr*-.8+np.array([0,.5,0])+sd*z*.5)) or C_.append(c*(.7+.5*t)) for z in(-1,1)]
                for i in range(rows):k=nv+i*2;F_+=[(k,k+1,k+2),(k+1,k+3,k+2)]
                nv+=2*(rows+1)
                if cat:
                    ax=nrm(dr*(ln*1.6)+np.array([0,1,0]));top=o+dr*(ln*L*.9)+np.array([0,L*.93,0]);X=nrm(np.cross(ax,[1,0,0]));Y=np.cross(ax,X)
                    for t,r in((0,.004),(.02,.022),(.06,.030),(.18,.031),(.22,.022),(.24,.004)):[Vb.append(top+ax*(t-.10)+(X*math.cos(z)+Y*math.sin(z))*r) or Nb.append(nrm(X*math.cos(z)+Y*math.sin(z)+ax*(t-.12)*3)) for z in np.linspace(0,2*np.pi,9)]
                    for i in range(5):Fb+=[(nb+i*9+j,nb+i*9+j+1,nb+i*9+j+9) for j in range(8)]+[(nb+i*9+j+1,nb+i*9+j+10,nb+i*9+j+9) for j in range(8)]
                    nb+=54
        mr=s.mat(FERN,rough=.45,spec=.04,trans=.5,x=(0,0,0,9));mb=s.mat(PLAIN,col=(.19,.062,.018),rough=.95,spec=.02);br=s.blas([s.mesh(mr,V_,F_,N_,C_),s.mesh(mb,Vb,Fb,Nb)]);s.count['reeds']=len(base)*26
        P=d['set40.position'].reshape(-1,3);k=6 if len(P)%6==0 and len(P)//6==10 else 4;q=P.reshape(-1,k,3);V_,F_,N_,C_=[],[],[],[];nv=0
        for e in q:
            c=e.mean(0);R=np.linalg.norm(e-c,axis=1).max()/math.sqrt(2)*.92;a0=rg.random()*6.28;nr=5;na=30
            for i in range(nr+1):
                for j in range(na+1):a=a0+(.12+(2*np.pi-.24)*j/na);r=R*i/nr*(1+.03*math.sin(a*7));V_.append(c+np.array([math.cos(a)*r,.006+.030*(i/nr)**4+.008*math.sin(a*3+i),math.sin(a)*r]));N_.append(nrm(np.array([-.08*math.cos(a),1,-.08*math.sin(a)])));v=.5+.5*math.cos((a-a0)*11);C_.append(np.array([.13,.30,.045])*(.80+.30*v*(1-i/nr*.5)))
            for i in range(nr):
                for j in range(na):k=nv+i*(na+1)+j;F_+=[(k,k+na+1,k+1),(k+1,k+na+1,k+na+2)]
            nv+=(nr+1)*(na+1)
        ml=s.mat(FERN,rough=.25,spec=.045,trans=.25,x=(0,0,0,9));bp=s.blas([s.mesh(ml,V_,F_,N_,C_)]);s.gY=s.group();s.crowd(s.gY,[place(),place()],[br,bp])
    def sky(s):
        s.tsky=s.tex(rgb(ART+'07-Sky-and-Scenery/sky.png'));A=ART+'07-Sky-and-Scenery/';s.tmount=s.tex(rgb(A+'far_mountains.png'));s.thill=s.tex(rgb(A+'near_hills.png'));cut=[]
        for n in('cloud_1','cloud_2'):
            a=rgb(ART+'05-Coins-and-Effects/'+n+'.png').astype(f4);al=a[...,3]/255;ys,xs=np.where(al>.05);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();a=a[y0:y1+1,x0:x1+1];al=al[y0:y1+1,x0:x1+1];l=lum(a[...,:3]/255);line=sst(.50,.30,l)*1.;soft=ndi.gaussian_filter(al,14);e=ndi.binary_erosion(al>.5,iterations=9);al2=ndi.gaussian_filter(e.astype(f4),7);a=a.copy();a[...,3]=np.clip(al2*1.15*(0+1.),0,1)*255;pd=24;a=np.pad(a,((pd,pd),(pd,pd),(0,0)));cut.append(s.tex(a));s.asp=getattr(s,'asp',[])+[a.shape[1]/a.shape[0]]
        # the wind-blown clouds out of his sky painting: what is whiter than the blue around it
        a=rgb(ART+'07-Sky-and-Scenery/sky.png')[...,:3].astype(f4)/255;R=a[...,0];base=np.median(R,1)[:,None];base=ndi.gaussian_filter1d(base,12,axis=0);w=np.clip((R-base-.05)/.55,0,1);lab,n=ndi.label(ndi.binary_dilation(w>.16,iterations=26));ob=ndi.find_objects(lab);ob=sorted(ob,key=lambda o:-(o[0].stop-o[0].start)*(o[1].stop-o[1].start))[:3]
        for o in ob:
            y0,y1,x0,x1=max(o[0].start-20,0),o[0].stop+20,max(o[1].start-20,0),o[1].stop+20;c=a[y0:y1,x0:x1];m=w[y0:y1,x0:x1];h,q=m.shape;yy,xx=np.mgrid[0:h,0:q];e=np.minimum(np.minimum(xx,q-1-xx)/26.,np.minimum(yy,h-1-yy)/26.);m=np.clip(m*1.25,0,1)*np.clip(e,0,1);l=np.clip((c.mean(-1)-.62)/.36,0,1);cut.append(s.tex(np.dstack([np.repeat((.42+.55*l)[...,None],3,2)*255,m*255])));s.asp.append(q/h)
        s.cut=cut;s.clouds(1)
    def clouds(s,seed=1,n=11,lo=.10,hi=.42,big=.62,kinds=(2,3,4),plan=None,al=(.55,.95)):
        rg=np.random.default_rng(seed);C=[]
        for i in range(n):
            a=(i+rg.random()*.7)/n*2*np.pi-np.pi;e=lo+(hi-lo)*rg.random()**1.4;w=big*(.55+.8*rg.random())*(.55+1.3*e);k=int(rg.choice(kinds));C.append((a,e,w,w/s.asp[k]*.9,s.cut[k],1. if rg.random()<.5 else -1.,al[0]+(al[1]-al[0])*rg.random()))
        for q in plan or ():a,e,w,k,fl,af=q;C.append((math.radians(a),math.radians(e),math.radians(w),math.radians(w)/s.asp[k]*.9,s.cut[k],fl,af))
        C=f32(C if len(C) else np.zeros((0,7)));D.hill_sky(s.w,s.tsky,s.tmount,s.thill,len(C),p(C) if len(C) else None)
    # ---- small things that float in the light
    def motes(s,n,lo,hi,size=(.004,.011),seed=3,col=(1.,.93,.78),glow=0.):
        """seeds and dust in a box; with glow they shine by themselves. moved by drift()"""
        if n<=0:s.mot=None;return
        rg=np.random.default_rng(seed);t=(1+5**.5)/2;v=nrm(np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float));fc=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
        if not hasattr(s,'gO'):s.gO=s.group()
        b=s.blas([s.mesh(s.mat(GLOW,col=col,x=(glow,0,0,0)) if glow else s.mat(SEED,col=col,rough=.9,spec=.0),v,fc,v)]);s.mot=dict(lo=np.array(lo,float),hi=np.array(hi,float),p=rg.random((n,3)),s=rg.uniform(*size,n)*np.where(rg.random(n)<.85,.6,1),ph=rg.random((n,3))*6.28,b=b,up=rg.uniform(.4,1.,n))
    def drift(s,t,rise=.02,eye=None):
        if getattr(s,'mot',None) is None:
            if hasattr(s,'gO'):s.crowd(s.gO,[place((0,-3000,0))]*2,[0,0])
            return
        m=s.mot;w=m['hi']-m['lo'];q=m['p']*w+np.array([.16,0,.075])*t+m['up'][:,None]*np.array([0,rise,0])*t+np.sin(t*np.array([.9,.7,.8])+m['ph'])*np.array([.10,.06,.10]);q=m['lo']+np.mod(q,w);M=np.zeros((len(q),12),f4);k=m['s'] if eye is None else m['s']*sst(140,230,np.linalg.norm(q-np.asarray(eye,float),axis=1)/m['s']);M[:,0]=M[:,4]=M[:,8]=k;M[:,9:]=q;s.crowd(s.gO,M,np.full(len(q),m['b']))
    # ---- one moment
    def moment(s,t,cam,sail=0.,wind=1.,press=None):
        S=s.S;S.time=t;s.crowd(s.gN,[place(),place((0,-3000,0))],[s.nearbl]*2);s.clumps=D.hill_wind(s.w,s.gB,F(t),F(wind),p(f32(cam[:3])),F(s.nearR),s.near if s.nearR>0 else -1,s.nearbl,p(f32(press if press is not None else (0,0,-1))));s.crowd(s.gN,[place(),place((0,-3000,0))],[s.nearbl]*2)
        for g in(s.gB2,s.gB3):
            if g is not None:D.hill_wind(s.w,g,F(t),F(wind),None,F(0),-1,-1,None)
        g=lambda x,z:np.sin(x*.21+z*.13-t*1.4)*.6+np.sin(-x*.37+z*.52+t*2.1)*.28+np.sin(x*1.9+z*2.3+t*3.7)*.1
        # trees lean as a whole, the higher the further (the game: height squared times .0034)
        M=s.TM.copy();a=(g(M[:,9],M[:,11])+.35)*.0034*wind;hh=np.array([q['h'] for q in s.tree])[np.searchsorted([q['bl'] for q in s.tree],s.Tix)]*M[:,4];lean=a*hh*.8;M[:,3]+=.85*lean*M[:,4];M[:,5]+=.4*lean*M[:,4];s.crowd(s.gT,M,s.Tix,s.Tt)
        M=s.UM.copy();a=(g(M[:,9],M[:,11])+.35)*s.wk*wind;M[:,3]+=.85*a*M[:,4]**2*.8;M[:,5]+=.4*a*M[:,4]**2*.8;s.crowd(s.gU,M,s.Uix,s.Ut)
        s.drift(t,eye=cam[:3])
        # sails
        hub=s.mp+np.array([0,7,3.45]);A=[];ix=[];an=sail+t*.8
        for i in range(4):
            rz=an+math.pi/4+i*math.pi/2;A.append(place(hub,0,1,rz));ix.append(s.bArm);c,q=math.cos(rz),math.sin(rz)
            for j in range(6):x,y=.79-1.17/2,1.28+j*.668;o=hub+np.array([c*x-q*y,q*x+c*y,.03]);A.append(place(o,0,1,rz-math.pi/2));ix.append(s.bCross)
        s.crowd(s.gS,A,ix)
        # the far trees turn their flat faces to us and show the nearest of their eight photographs
        fr=s.far;ex,ez=cam[0],cam[2];ph=np.arctan2(ex-fr[:,0],ez-fr[:,2]);v=np.floor((ph-fr[:,4])/(math.pi/4)+.5).astype(int)%8;k=fr[:,8].astype(int);dm=np.array(s.dim)[k];sc=fr[:,3];o=np.zeros((len(fr),12),f4);o[:,0]=np.cos(ph)*dm[:,0]*sc;o[:,2]=-np.sin(ph)*dm[:,0]*sc;o[:,4]=dm[:,1]*sc;o[:,6]=np.sin(ph);o[:,8]=np.cos(ph);o[:,9]=fr[:,0];o[:,10]=fr[:,1]+dm[:,2]*sc;o[:,11]=fr[:,2];tn=fr[:,5];s.cardview=v;s.crowd(s.gC,o,np.array(s.cardbl)[k*8+v],np.stack([tn,tn,tn,fr[:,4]],1))
