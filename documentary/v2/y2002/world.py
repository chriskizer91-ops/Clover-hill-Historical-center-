"""The seaside, built again for 2002: the same places as in the game (x sideways, v steps north of the gate, z = -161 - v), far fewer and rounder shapes.
Every object is a lump of corners with a paint and, if solid, a line thickness for its inside-out ink copy. Objects are dropped when they are out of the picture, small things and ink when far away."""
import numpy as np
from scipy import ndimage as nd
WL=-.8;Z3=-161.;zv=lambda v:Z3-np.asarray(v,float) if np.ndim(v) else Z3-v
lerp=lambda a,b,t:a+(b-a)*t
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
_g=np.random.default_rng(7).random((64,64))
def noise(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:_g[a%64,b%64];return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
class Obj:
    __slots__='mat pos nrm uv col tri inkn ink c r near far inkfar grp'.split()
def norms(pos,tri,weld=True):
    a,b,c=(pos[tri[:,i]] for i in range(3));fn=np.cross(b-a,c-a)
    if weld:_,inv=np.unique(np.round(pos*500).astype(np.int64),axis=0,return_inverse=True);inv=inv.ravel()
    else:inv=np.arange(len(pos))
    N=np.zeros((inv.max()+1,3))
    for i in range(3):np.add.at(N,inv[tri[:,i]],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);return N[inv]
class World:
    def __init__(s):s.o=[];s.plates=[];s.wet=[];s.keep=[];s.shadows=[];s.stones=[]
    def add(s,mat,pos,tri,uv=None,col=(255,255,255),nrm=None,ink=.05,near=0,far=1e9,inkfar=95.,inkn=None,grp=''):
        o=Obj();o.pos=np.asarray(pos,np.float32).reshape(-1,3);o.tri=np.asarray(tri,np.int32).reshape(-1,3);n=len(o.pos);o.mat=mat;o.uv=np.zeros((n,2),np.float32) if uv is None else np.asarray(uv,np.float32)
        c=np.asarray(col,float);c=np.broadcast_to(c if c.ndim==2 else c[None],(n,3));o.col=np.concatenate([np.clip(c,0,255),np.full((n,1),255)],1).round().astype(np.uint8)
        g=norms(o.pos,o.tri);o.nrm=(g if nrm is None else np.asarray(nrm)).astype(np.float32);o.inkn=(g if inkn is None else inkn).astype(np.float32);o.ink=ink;lo,hi=o.pos.min(0),o.pos.max(0);o.c=(lo+hi)/2;o.r=float(np.linalg.norm(hi-lo)/2);o.near=near;o.far=far;o.inkfar=inkfar;o.grp=grp;s.o.append(o);return o
# ---- shapes ----
def tf(p,x=0,y=0,z=0,ry=0,sx=1,sy=None,sz=None,rz=0,rx=0):
    sy=sx if sy is None else sy;sz=sx if sz is None else sz;p=np.asarray(p,float)*[sx,sy,sz];cz,sz_=np.cos(rz),np.sin(rz);p=p@np.array([[cz,-sz_,0],[sz_,cz,0],[0,0,1]]).T;cx,sx_=np.cos(rx),np.sin(rx);p=p@np.array([[1,0,0],[0,cx,-sx_],[0,sx_,cx]]).T;c,s=np.cos(ry),np.sin(ry);return p@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T+[x,y,z]
def tube(rad,ys,seg,u=1.,v=1.,cap0=False,cap1=False,wob=0,flat=False):
    """turned shape: radius for each height"""
    P,U,T=[],[],[];k=seg+1
    for y,r in zip(ys,rad):
        for j in range(k):a=j/seg*2*np.pi;w=1+wob*(noise((j%seg)*.9+3,y*1.3+5)-.5)*2;P.append((np.cos(a)*r*w,y,np.sin(a)*r*w));U.append((j/seg*u,-y*v))
    for i in range(len(ys)-1):
        for j in range(seg):a=i*k+j;T+=[(a,a+k,a+1),(a+1,a+k,a+k+1)]
    for cap,i,up in((cap0,0,0),(cap1,len(ys)-1,1)):
        if cap:
            b=len(P);r=max(rad[i],1e-3)
            for j in range(seg):a=j/seg*2*np.pi;w=1+wob*(noise((j%seg)*.9+3,ys[i]*1.3+5)-.5)*2;P.append((np.cos(a)*r*w,ys[i],np.sin(a)*r*w));U.append((np.cos(a)*r*.35,np.sin(a)*r*.35))
            for j in range(1,seg-1):T.append((b,b+j+1,b+j) if up else (b,b+j,b+j+1))
    return np.array(P),np.array(U),np.array(T)
def box(w,h,d,s=1.):
    P,U,T=[],[],[]
    for ax,sg in((0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)):
        a,b=[(2,1),(0,2),(0,1)][ax];D=[w,h,d];b0=len(P)
        for q,r in((-1,-1),(1,-1),(-1,1),(1,1)):p=[0,0,0];p[ax]=sg*D[ax]/2;p[a]=q*D[a]/2;p[b]=r*D[b]/2;P.append(p);U.append((p[a]/s,-p[b]/s))
        n=np.zeros(3);n[ax]=sg;p=np.array(P[b0:]);f=np.cross(p[1]-p[0],p[2]-p[0])@n>0;T+=[(b0,b0+1,b0+2),(b0+1,b0+3,b0+2)] if f else [(b0,b0+2,b0+1),(b0+1,b0+2,b0+3)]
    return np.array(P,float),np.array(U),np.array(T)
def ico(sub):
    t=(1+5**.5)/2;V=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)];F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[np.array(v)/np.linalg.norm(v) for v in V]
    for _ in range(sub):
        M={};G=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in M:q=V[a]+V[b];V.append(q/np.linalg.norm(q));M[k]=len(V)-1
            return M[k]
        for a,b,c in F:x,y,z=mid(a,b),mid(b,c),mid(c,a);G+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        F=G
    return np.array(V),np.array(F)
ICO=ico(1);ICO0=ico(0)
def ear(p):
    """cut a flat outline into triangles, ear by ear"""
    p=[tuple(q) for q in p];n=len(p);ar=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n));ix=list(range(n)) if ar>0 else list(range(n))[::-1];T=[];A=np.array(p);cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);g=0
    while len(ix)>3 and g<20000:
        ok=False;m=len(ix);best=None
        for k in range(m):
            a,b,c=ix[k-1],ix[k],ix[(k+1)%m];q=cr(A[a],A[b],A[c])
            if q<=1e-12:continue
            I=np.array([i for i in ix if i not in(a,b,c)]);
            if len(I):P=A[I];e=lambda s,t:(A[t][0]-A[s][0])*(P[:,1]-A[s][1])-(A[t][1]-A[s][1])*(P[:,0]-A[s][0]);
            if len(I) and ((e(a,b)>=0)&(e(b,c)>=0)&(e(c,a)>=0)).any():continue
            w=np.linalg.norm(A[a]-A[c])
            if best is None or w<best[0]:best=(w,k,a,b,c)
        if best is None:break
        _,k,a,b,c=best;T.append((a,b,c));ix.pop(k);g+=1
    if len(ix)==3:T.append(tuple(ix))
    return np.array(T)
def shape(pts,it=2,wob=0.):
    A=[(p[0],p[1],p[2] if len(p)>2 else 0) for p in pts]
    for _ in range(it):
        B=[];n=len(A)
        for i in range(n):
            a,b,c=A[i-1],A[i],A[(i+1)%n]
            if b[2]:B.append(b)
            else:B+=[(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75,0),(c[0]*.25+b[0]*.75,c[1]*.25+b[1]*.75,0)]
        A=B
    if wob:
        n=len(A);B=[]
        for i,b in enumerate(A):
            a,c=A[i-1],A[(i+1)%n]
            if a[2] or b[2] or c[2]:B.append(b);continue
            dx,dz=c[0]-a[0],c[1]-a[1];l=np.hypot(dx,dz) or 1;w=(noise(b[0]*.55+9,b[1]*.55+4)-.5)*2*wob;B.append((b[0]+dz/l*w,b[1]-dx/l*w,0))
        A=B
    return np.array([(p[0],Z3-p[1]) for p in A])
def simplify(p,tol):
    """leave out outline corners that hardly bend"""
    p=list(map(tuple,p));ch=True
    while ch and len(p)>8:
        ch=False
        for i in range(len(p)):
            a,b,c=np.array(p[i-1]),np.array(p[i]),np.array(p[(i+1)%len(p)]);d=c-a;l=np.hypot(*d)
            if abs(d[0]*(b-a)[1]-d[1]*(b-a)[0])/max(l,1e-6)<tol and l<7.5:p.pop(i);ch=True;break
    return np.array(p)
def inside(p,x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);c=np.zeros(x.shape,bool);n=len(p)
    for i in range(n):
        a,b=p[i],p[i-1];m=(a[1]>z)!=(b[1]>z)
        with np.errstate(all='ignore'):c^=m&(x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1]+1e-30)+a[0])
    return c
def plate(W,name,side,top,pts,it=2,wob=0,bot=-1.3,tc=(1,1,1),fringe=None,walk=False,ghost=False,tol=.05,inkt=.07):
    p=shape(pts,it,wob);p=simplify(p,tol);n=len(p);ar=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n));sg=1 if ar>0 else -1
    e=np.roll(p,-1,0)-p;L=np.hypot(e[:,0],e[:,1]);en=np.stack([sg*e[:,1]/L,-sg*e[:,0]/L],1);vn=np.roll(en,1,0)+en;vn/=np.maximum(np.hypot(vn[:,0],vn[:,1])[:,None],1e-6)
    W.plates.append(dict(name=name,p=p,top=top,bot=bot,walk=walk));U=np.r_[0,np.cumsum(L)]
    F=ear(p);tp=np.stack([p[:,0],np.full(n,top),p[:,1]],1);T=F[:,[0,2,1]];a,b,c=(tp[T[:,i]] for i in range(3))
    if len(T) and np.cross(b-a,c-a)[:,1].mean()<0:T=T[:,[0,2,1]]
    col=np.array(tc)*255;W.add('grass',tp,T,p*[1/5.,-1/5.],col,np.tile([0,1.,0],(n,1)),0,grp=name)
    # sides, in pieces of at most 10 corners, so that they can be dropped when out of the picture
    ys=[top];hh=top-max(bot,WL+.5);m=int(round(hh/3.));ys+=[top-hh*k/m for k in range(1,m)]
    if top>WL+.9 and bot<WL+.4:ys.append(WL+.45)
    ys.append(bot);k=12
    # the ink of the top: a cap that closes the shell from above
    for s0 in range(0,n,k):
        ii=[(s0+j)%n for j in range(min(k,n-s0)+1)];P=[];N=[];Uv=[];C=[];IN=[];m_=len(ii)
        for r,y in enumerate(ys):
            for j,q in enumerate(ii):
                off=((noise(q*.41+top*3.1,r*1.7+top+5)-.25)*.55 if 0<r<len(ys)-1 and y>WL+.6 else 0)+(.10 if r==0 else 0)*0;x=p[q]+vn[q]*off;P.append((x[0],y,x[1]));N.append((vn[q][0],.10,vn[q][1]));uu=U[s0+j];Uv.append((uu/12.,-y/10.) if side=='cliff' else (uu/7.,-y/7.));f=.66 if y<WL+.4 else lerp(.86,1.04,float(sm(WL,top,y))) if top-bot>3 else 1.;C.append((255*f,255*f,255*min(1,f*1.05)));l=1 if r else 2**.5;IN.append((vn[q][0]/l,0 if r else .7071,vn[q][1]/l))
        T=[]
        for r in range(len(ys)-1):
            for j in range(m_-1):
                a=r*m_+j;q=ii[j];nn=np.array([en[q][0],0,en[q][1]]);A,B,D=np.array(P[a]),np.array(P[a+1]),np.array(P[a+m_]);T+=[(a,a+1,a+m_),(a+1,a+m_+1,a+m_)] if np.cross(B-A,D-A)@nn>0 else [(a,a+m_,a+1),(a+1,a+m_,a+m_+1)]
        W.add(side,P,T,Uv,C,N,inkt,inkn=np.array(IN),grp=name)
        if fringe!=0:
            drop=fringe or min(.95,(top-max(bot,WL))*.5);P=[];Uv=[]
            for j,q in enumerate(ii):x=p[q]+vn[q]*.06;y_=p[q]+vn[q]*.10;P+=[(x[0],top+.02,x[1]),(y_[0],top-drop,y_[1])];Uv+=[(U[s0+j]/3.4,.02),(U[s0+j]/3.4,.98)]
            T=[]
            for j in range(m_-1):
                a=j*2;q=ii[j];nn=np.array([en[q][0],0,en[q][1]]);A,B,D=np.array(P[a]),np.array(P[a+2]),np.array(P[a+1]);T+=[(a,a+2,a+1),(a+2,a+3,a+1)] if np.cross(B-A,D-A)@nn>0 else [(a,a+1,a+2),(a+2,a+1,a+3)]
            W.add('fringe',P,T,Uv,col,np.tile([0,1.,0],(len(P),1)),0,grp=name)
    W.add('_ink',tp,F[:,[0,2,1]] if False else W.o[-1].tri*0,None,ink=0) if False else None
    return p
# ---- things ----
def ball(W,mat,x,y,z,r,sy=.88,seed=0,col=(255,255,255),ink=.05,amp=.22,uv=1.6,low=False,**k):
    V,F=ICO0 if low else ICO;n=1-amp/2+amp*noise(V[:,0]*2.1+V[:,1]*1.7+seed*3.1+20,V[:,2]*2.1+V[:,1]*2+seed+30);p=V*n[:,None]*[1,sy,1]*r+[x,y,z];u=np.stack([np.arctan2(V[:,0],V[:,2])/np.pi*uv*1.5*max(r,.6)/1.5,-V[:,1]*uv*.5*max(r,.6)],1)
    c=np.array(col,float)[None]*(.90+.10*sm(-.6,.5,V[:,1]))[:,None];W.add(mat,p,F,u,c,V*[1,1.1,1]/np.linalg.norm(V*[1,1.1,1],axis=1,keepdims=True),ink,**k)
def shadow(W,x,y,z,rx,rz=None,h=1.):W.shadows.append((x-.30-h*.30,y+.02,z-.15-h*.17,rx,rz or rx*.9))
def tree(W,x,y,z,s,ry=0,far=1e9):
    p,u,t=tube([.44*s,.29*s,.25*s,.30*s],[0,.35*s,1.4*s,2.5*s],7,2,.5);W.add('bark',tf(p,x,y,z,ry),t,u,(255,240,225),ink=.05)
    for i,(ox,oy,oz,r,c) in enumerate([(0,3.25,0,1.5,(255,255,255)),(1.15,2.6,.35,1.02,(246,250,238)),(-1.05,2.65,-.45,1.08,(250,255,240)),(.1,2.5,-1.1,.92,(238,248,236)),(-.25,2.45,1.05,.95,(255,255,246))]):
        cx=(ox*np.cos(ry)+oz*np.sin(ry))*s;cz=(-ox*np.sin(ry)+oz*np.cos(ry))*s;ball(W,'leaf',x+cx,y+oy*s,z+cz,r*s,.86,i+x,c,.06)
    shadow(W,x,y,z,2.0*s,1.7*s,1.4);W.keep.append((x,z,1.1))
def bush(W,x,y,z,s):ball(W,'leaf',x,y+s*.45,z,s,.78,x,ink=.05);ball(W,'leaf',x+s*.8,y+s*.3,z+s*.25,s*.62,.8,x+2,(246,250,238),.045);shadow(W,x,y,z,s*1.1,s*.95,.3);W.keep.append((x,z,s))
def rock(W,x,y,z,s,ry=0,sy=1.):
    V,F=ICO;n=.80+.42*noise(V[:,0]*1.7+V[:,1]*2.3+40,V[:,2]*1.7-V[:,1]*1.3+9+ry);q=V*n[:,None];q[:,1]*=.82;p=tf(q,x,y+s*.3*sy,z,ry,s,s*sy,s);u=np.stack([np.arctan2(V[:,0],V[:,2])/np.pi*1.2*s,-V[:,1]*.45*s],1);c=np.array([255,252,250.])[None]*(.84+.16*sm(-.3,.5,V[:,1]))[:,None];g=norms(p,F);g=g*.7+tf(V,0,0,0,ry)*.3;W.add('rock',p,F,u,c,g/np.linalg.norm(g,axis=1,keepdims=True),.055);shadow(W,x,y,z,s*1.1,s*.95,s*.5);W.keep.append((x,z,s+.2))
    if y<WL+.3:W.wet.append((x,z,s*.84))
def palm(W,x,y,z,s,ry,lean=.9):
    ts=np.linspace(0,1,7);cx=1.15*lean*ts**1.7*s;cy=-.3+4.1*ts*s;P,U,T=[],[],[];k=7
    for i,t in enumerate(ts):
        r=(.24-.10*t+(.10*(1-t*6) if t<.17 else 0))*s
        for j in range(k):a=j/(k-1)*2*np.pi;P.append((cx[i]+np.cos(a)*r,cy[i],np.sin(a)*r));U.append((t*3.4,j/(k-1)))
    for i in range(6):
        for j in range(k-1):a=i*k+j;T+=[(a,a+k,a+1),(a+1,a+k,a+k+1)]
    W.add('ptrunk',tf(P,x,y,z,ry),T,U,ink=.045);top=np.array([cx[-1],cy[-1],0])
    for f in range(8):
        a=f/8*2*np.pi+.3;ca,sa=np.cos(a),np.sin(a);L=(2.45+(f%3)*.28)*s;P,U,T,N=[],[],[],[]
        for i in range(6):
            t=i/5;out=L*t*(1-.12*t);up=(.80*np.sin(t*2.3)-1.45*t*t)*s;w=[.22,.62,.80,.82,.70,.46][i]*s
            for q,dy in((-1,-.16*s),(0,.05*s),(1,-.16*s)):P.append((top[0]+ca*out-sa*w*q,top[1]+up+dy*(.3+t),sa*out+ca*w*q));U.append((.5+q*.5,t*.98+.01));N.append((ca*.35*t-sa*q*.5,.9,sa*.35*t+ca*q*.5))
        for i in range(5):
            for j in(0,1):b=i*3+j;T+=[(b,b+3,b+1),(b+1,b+3,b+4)]
        N=tf(N,0,0,0,ry);W.add('frond',tf(P,x,y,z,ry),T,U,nrm=N/np.linalg.norm(N,axis=1,keepdims=True),ink=0)
    for k_ in range(3):a=k_*2.1;ball(W,'flat',*(tf([[top[0]+np.cos(a)*.22*s,top[1]-.18*s,np.sin(a)*.22*s]],x,y,z,ry)[0]),.17*s,1.,k_,(150,92,54),.03,low=True,inkfar=30)
    q=tf([[top[0],0,0]],x,y,z,ry)[0];shadow(W,q[0],y,q[2],1.9*s,1.7*s,1.2);W.keep.append((x,z,.8))
def pine(W,x,y,z,s,ry=0,seg=9,wall=False):
    G=((1.62,1.15,2.5),(1.28,2.55,2.15),(.9,3.85,1.95))
    def cones(sg,tr):
        P,U,T,C,N=[],[],[],[],[];b=0
        for i,(r,y0,h) in enumerate(G):
            for j in range(sg+1):
                a=j/sg*2*np.pi+i*.5;w=1.+(.10 if j%2 else -.06)*(sg>6)
                for rr,yy,sh in((r*w,y0-.12*(j%2)*(sg>6),.80),(.0,y0+h,1.02)):P.append((np.cos(a)*rr,yy,np.sin(a)*rr));U.append((j/sg*3,-yy*.6));C.append((255*sh,)*3);N.append((np.cos(a),.42,np.sin(a)))
            for j in range(sg):a=b+j*2;T+=[(a,a+1,a+2)]
            b=len(P)
        return np.array(P),np.array(U),np.array(T),np.clip(C,0,255),np.array(N)/1.0846
    near=45 if not wall else 40
    P,U,T,C,N=cones(seg,1);tr,tu,tt=tube([.30,.20],[0,1.5],5,1,.7);W.add('pine',tf(P,x,y,z,ry,s),T,U,C,tf(N,0,0,0,ry),.055,far=near,grp='pine');W.add('bark',tf(tr,x,y,z,ry,s),tt,tu,ink=.05,far=near)
    P,U,T,C,N=cones(5,0);W.add('pine',tf(P,x,y,z,ry,s),T,U,C,tf(N,0,0,0,ry),.055,near=near,inkfar=100,grp='pine')
    if not wall:shadow(W,x,y,z,1.6*s,1.4*s,.4)
    W.keep.append((x,z,.9))
def stone(W,x,v,r,top,seg=11):p,u,t=tube([r*1.10,r*1.03,r*.97,r*.90],[-1.2,top-.18,top-.06,top],seg,3,.4,cap1=True,wob=.10);z=zv(v);c=np.where(p[:,1:2]<WL+.22,[[190,190,205]],[[255,255,255]]);W.add('slab',tf(p,x,0,z,x*1.7),t,u,c,ink=.05);W.wet.append((x,z,r*1.04));W.keep.append((x,z,r))
def mush(W,x,z,y):
    p,u,t=tube([.62,.46,.44],[0,.4,1.05],9);W.add('flat',tf(p,x,y,z),t,None,(250,236,214),ink=.05);a=np.linspace(0,np.pi/2,6);p,u,t=tube(np.r_[.5,1.28*np.cos(a)],np.r_[.86,.92+1.05*np.sin(a)],16,2,1.);u[:,1]=(p[:,1]-.9)/1.1*.95;W.add('cap',tf(p,x,y,z),t,u,ink=.06);shadow(W,x,y,z,1.35,1.2,.4);W.keep.append((x,z,1.5))
BEACH=[[(8,0),(27,0),(28.6,6),(26,14),(26.8,22),(25.4,30),(22.6,37),(17.5,41.6),(12.5,43.2),(8.6,42),(7,38.6),(11,31),(11,9)],[(13.5,56.6),(19,55.6),(25.6,58.4),(29,64),(28.6,71),(26,77.4),(21,82),(13,82),(13.5,62)],[(-47,38),(-36,38.4),(-30,40.4),(-32.4,43.6),(-39.6,45),(-47,44.6)],[(-41,53.6),(-34,53),(-30.6,55),(-33,58.2),(-41,58.4)]]
class Sand:
    x0,v0,cs,n=-66,-10,.5,264
    def __init__(s):
        g=np.arange(s.n);x=s.x0+g*s.cs;v=s.v0+g*s.cs;X,V=np.meshgrid(x,v);m=np.zeros((s.n,s.n),bool)
        for b in BEACH:m|=inside(shape(b,2,.2),X,zv(V))
        d=nd.distance_transform_edt(~m)*s.cs;Z=Z3-V;dune=(noise(X*.33+3,Z*.33+70)-.5)*.24*(1-sm(0,2.2,d));s.h=np.where(d<4,-.35-.3*d,np.maximum(-3.4,-1.55-.6*(d-4)))+dune
    def at(s,x,z):return nd.map_coordinates(s.h,[np.atleast_1d((Z3-np.asarray(z,float)-s.v0)/s.cs),np.atleast_1d((np.asarray(x,float)-s.x0)/s.cs)],order=1,mode='nearest')
def build():
    W=World();S=Sand();W.sand=S
    P=lambda *a,**k:plate(W,*a,**k)
    P('south-west wall','cliff',12.6,[[-66,-8,1],[-5,-8,1],[-5,1.2,1],[-9,2.6],[-17,3.4],[-25,2.6],[-33,3.6],[-41,4.6],[-50,7],[-66,7,1]],wob=.3,tc=(.92,.96,.92))
    P('south-east wall','cliff',11.2,[[5,-8,1],[66,-8,1],[66,5,1],[52,4.4],[42,3],[32,3.8],[22,2.6],[13,2.4],[5,1.2,1]],wob=.3,tc=(.92,.96,.92))
    P('west bank 1','cliff',9.6,[[-66,3,1],[-46,3.5],[-41.5,8],[-43,16],[-41.5,23],[-45,26.5],[-66,26.5,1]],wob=.3,tc=(.94,.97,.94))
    P('west bank 2','cliff',7.,[[-66,22,1],[-46,22.5],[-42,28],[-43.5,36],[-45.5,44],[-44.5,50.5],[-66,50.5,1]],wob=.3,tc=(.97,.99,.97))
    P('west bank 3','cliff',8.8,[[-66,46,1],[-48,47],[-43,53],[-42,61],[-43,68],[-47,72.5],[-66,72.5,1]],wob=.3,tc=(.94,.97,.94))
    P('terrace','cliff',7.2,[[-66,68,1],[-45,69.5],[-39,73.4],[-33.5,77.6],[-24,79.2],[-15,78],[-10,77],[-5,77],[0,77],[5,77],[11,77.6],[19,79.4],[26,78.6],[31,75.6],[35,71.6],[39.5,68.6],[44,67.6],[48,70.2],[49.6,78],[48.6,89],[49.8,100],[48.6,107],[48,110.9,1],[-66,110.9,1]],walk=True,wob=.12)
    P('north-east point','cliff',7.2,[[46,103.4],[62,101.6],[95,102.8],[140,100.6],[200,103],[300,101,1],[300,111.5,1],[46,111.5,1]],wob=.3,tc=(.97,.99,.97),fringe=0,tol=.2)
    P('south lawn','cliff',0,[[-47,0,1],[-5,0,1],[5,0,1],[8.5,.6],[11.5,3.4],[13.6,9],[15,16.5],[13.6,24],[15,31],[13,37.6],[8.6,41.4],[3.5,42.6],[-4,42.6],[-8.6,40.6],[-13,38.2],[-20,37.2],[-28,38.4],[-36,40.2],[-47,40.2,1]],walk=True,wob=.1,fringe=.34,tol=.03)
    P('north green','cliff',0,[[-48,57.4,1],[-37,56.6],[-29,55.4],[-20,57.2],[-11,55.8],[-4,54.4],[2,54.1],[9,55.2],[14.4,58.2],[16.8,63.6],[16,70],[18,75],[22,81,1],[-48,81,1]],walk=True,wob=.1,fringe=.34,tol=.03)
    P('lagoon islet','rock',.3,[[-25.4,44.6],[-22.6,43.8],[-20.2,45.4],[-19.8,48.2],[-21.6,50.2],[-24.6,50.4],[-26.6,48.6],[-26.9,46.2]],walk=True,wob=.15,fringe=.3)
    P('lighthouse rock','rock',1.3,[[37.1,27.6],[40.1,25.2],[44.1,25.4],[47.1,28.4],[47.5,32.6],[45.7,36],[42.1,37.6],[38.5,36.6],[36.5,33.2],[36.1,30.2]],walk=True,wob=.35,fringe=.55)
    P('lighthouse step','rock',.45,[[33.3,28.8],[35.7,27.6],[37.9,29],[38.1,32.6],[36.1,34.4],[33.7,33.4],[32.7,31]],walk=True,wob=.12,fringe=.3)
    P('shelf 1','cliff',3.9,[[-19.4,80,1],[-18.6,77],[-15.6,76.2],[-12.6,76.8],[-11.8,79.6,1]],fringe=.45,bot=3.2);P('shelf 2','cliff',4.7,[[13.2,79.6,1],[13.8,76.6],[16.8,75.8],[19.8,77.2],[20.6,80.6,1]],fringe=.45,bot=4.);P('shelf 3','cliff',3.3,[[25.8,80,1],[26.6,76.4],[29,74.6],[31.6,73.2],[33.4,75.4,1]],fringe=.45,bot=2.6)
    # sand: a net with one corner every 1.5 steps, in tiles
    st=1.5;nx=88
    hh=lambda x,z:S.at(x,z)
    for J0 in range(0,nx,11):
        for I0 in range(0,nx,11):
            xs=S.x0+(I0+np.arange(12))*st;zs=Z3-(S.v0+(J0+np.arange(12))*st);X,Z=np.meshgrid(xs,zs);H=hh(X.ravel(),Z.ravel()).reshape(X.shape)
            if H.max()<WL-.12:continue
            gx=(hh(X.ravel()+.7,Z.ravel())-hh(X.ravel()-.7,Z.ravel()))/1.4;gz=(hh(X.ravel(),Z.ravel()+.7)-hh(X.ravel(),Z.ravel()-.7))/1.4;N=np.stack([-gx,np.ones_like(gx),-gz],1);N/=np.linalg.norm(N,axis=1,keepdims=True);wet=sm(0,.30,WL+.40-H.ravel())[:,None];c=np.array([255,255,255.])*(1-wet)+np.array([214,196,176.])*wet;T=[]
            for j in range(11):
                for i in range(11):
                    q=j*12+i
                    if max(H.ravel()[[q,q+1,q+12,q+13]])<WL-.12:continue
                    T+=[(q,q+1,q+12),(q+1,q+13,q+12)]
            if T:W.add('sand',np.stack([X.ravel(),H.ravel(),Z.ravel()],1),T,np.stack([X.ravel()/6,-Z.ravel()/6],1),c,N,0,grp='sand')
    # the gate and the misty pass behind it
    for x in(-3.3,3.3):
        p,u,t=tube([.95,.86,.80,.80,.90],[0,.4,.6,4.6,5.0],8,3,.45);W.add('brick',tf(p,x,0,Z3,np.pi/8),t,u,ink=.07);W.keep.append((x,Z3,1.2))
    # a round arch of 9 stones
    for i in range(9):
        a0,a1=np.pi*(i/9),np.pi*((i+1)/9);P_=[];r0,r1=2.45,3.75;
        for a in(a0+.015,a1-.015):
            for r in(r0,r1):
                for d in(-.62,.62):P_.append((np.cos(a)*r*1.08,5.0+np.sin(a)*r*.62,Z3+d))
        P_=np.array(P_);c=P_.mean(0);T=[]
        for f in((0,1,2,3),(4,5,6,7),(0,1,4,5),(2,3,6,7),(0,2,4,6),(1,3,5,7)):
            A,B,C_,D_=(P_[k] for k in f);nn=np.cross(B-A,C_-A);T+=[(f[0],f[1],f[2]),(f[1],f[3],f[2])] if nn@((A+D_)/2-c)>0 else [(f[0],f[2],f[1]),(f[1],f[2],f[3])]
        W.add('slab',np.concatenate([P_[list(t_)] for t_ in T]),np.arange(len(T)*3).reshape(-1,3),np.concatenate([P_[list(t_)][:,[0,1]]*.35 for t_ in T]),(255,250,238) if i%2 else (236,232,232),ink=.05)
    W.add('mist',[(-4.4,0,Z3+6),(4.4,0,Z3+6),(-4.4,9,Z3+6),(4.4,9,Z3+6)],[(0,2,1),(1,2,3)],[(0,1),(1,1),(0,0),(1,0)],[(206,220,214),(206,220,214),(236,246,244),(236,246,244)],ink=0);W.add('dirt',[(-4.4,.0,Z3-.1),(4.4,0,Z3-.1),(-4.4,0,Z3+6),(4.4,0,Z3+6)],[(0,2,1),(1,2,3)],[(-1.2,0),(1.2,0),(-1.2,1.6),(1.2,1.6)],nrm=[(0,1,0)]*4,ink=0)
    # the path
    W.path=[]
    def path(pts,w0):
        A=np.array(pts,float)
        for _ in range(2):A=np.concatenate([[A[0]]]+[[a*.75+b*.25,a*.25+b*.75] for a,b in zip(A[:-1],A[1:])]+[[A[-1]]])
        P_,U_,T_,C_=[],[],[],[];ln=0
        for i,a in enumerate(A):
            d=A[min(i+1,len(A)-1)]-A[max(i-1,0)];d/=np.hypot(*d);n=np.array([d[1],-d[0]]);ln+=np.hypot(*(a-A[i-1])) if i else 0;wl=w0*(.84+.4*noise(a[0]*.5+2,a[1]*.8));wr=w0*(.84+.4*noise(a[0]*.5+7,a[1]*.8+3));W.path.append((a[0],Z3-a[1]))
            for q,s_ in((-wl,.86),(0,1.),(wr,.86)):p=a+n*q;P_.append((p[0],.025,Z3-p[1]));U_.append((q/3.6,ln/3.6));C_.append((255*s_,)*3)
        for i in range(len(A)-1):
            for j in(0,1):b=i*3+j;T_+=[(b,b+1,b+3),(b+1,b+4,b+3)]
        P_=np.array(P_);T_=np.array(T_);a,b,c=(P_[T_[:,i]] for i in range(3));T_=T_ if np.cross(b-a,c-a)[:,1].mean()>0 else T_[:,[0,2,1]];W.add('dirt',P_,T_,U_,C_,np.tile([0,1.,0],(len(P_),1)),0)
    path([[0,-.2],[0,6],[.9,13],[1.5,20],[.6,28],[-.2,35],[0,42.5]],1.5);path([[-.6,54.3],[-.4,57],[0,60.2]],1.5)
    # pillars
    for x,z,h in[(0,-126,1.2),(3.5,-129.5,2.4),(3.5,-134.5,3.6),(-.5,-136.8,4.8),(-4,-139.2,6)]:z=z-96.5+0;W.PIL=getattr(W,'PIL',[]);W.PIL.append((x,z,h))
    Zp=[(0,-222.5,1.2),(3.5,-226,2.4),(3.5,-231,3.6),(-.5,-233.3,4.8),(-4,-235.7,6.)]
    for x,z,h in Zp:p,u,t=tube([1.82,1.74,1.62,1.70,1.66],[0,.12,.2,h-.16,h],16,5,.42,cap1=True);W.add('brick',tf(p,x,0,z),t,u,ink=.07);ball(W,'leaf',x+1.05,h+.3,z+.4,.55,.9,x);shadow(W,x,0,z,1.9,1.75,h);W.keep.append((x,z,2.3))
    # pines: the ring at the far end, the walls
    for r,n,off in((10.2,26,0),(12.6,28,.1)):
        for i in range(n):
            a=i/n*2*np.pi+off
            if abs((a+np.pi)%(2*np.pi)-np.pi)<.4 or abs(a-np.pi)<.4:continue
            pine(W,np.sin(a)*r,7.2,-254.5+np.cos(a)*r,.9+((i*37)%10)/25,i,wall=True)
    d=np.random.default_rng(515);D=lambda a,b:d.uniform(a,b)
    for x in np.arange(-46,47,3.1):
        if abs(x)<6.2:continue
        pine(W,x+D(0,.8),7.2,zv(106.6+D(0,1.1)),1.05+D(0,.45),x,wall=True);pine(W,x+1.5+D(0,.8),7.2,zv(109.3+D(0,.9)),1.35+D(0,.6),x,wall=True)
    for x in range(52,124,6):pine(W,x+D(0,2),7.2,zv(104.6+D(0,3)),1.2+D(0,.8),x,wall=True)
    for k in range(13):
        x=-58+k*3.9+D(0,1.5);pine(W,x,12.6,zv(-3+D(0,4)),1.3+D(0,.8),k,wall=True)
        x=9+k*4.1+D(0,1.5);pine(W,x,11.2,zv(-3+D(0,4)),1.3+D(0,.8),k,wall=True)
    for v0,v1,h,xe in((5,25,9.6,-45.5),(24,49,7,-47),(48,71,8.8,-46.5)):
        for k in range(8):pine(W,xe-1-D(0,9),h,zv(v0+(k+D(0,1))/8*(v1-v0)),1.25+D(0,.8),k,wall=True)
    for x,v in((-40.5,84),(-37.6,95.4),(-41.2,99.6),(-35.5,101.8),(-42,89.5),(-30.5,104.2),(42,96),(38,102),(45,100)):pine(W,x,7.2,zv(v),1.1+D(0,.4),x)
    mush(W,-4.5,-252.5,7.2);mush(W,4.5,-257.5,7.2)
    # the jetty and the stones
    p,u,t=box(2.4,.16,4.4,2.2);W.add('planks',tf(p,0,-.03,zv(44.5)),t,np.stack([u[:,1]*1.,u[:,0]],1),ink=.045)
    for x,v in((-1,42.9),(1,42.9),(-1,46.3),(1,46.3)):p,u,t=tube([.17,.17,.15],[0,2.2,2.26],7,1,.7,cap1=True);W.add('bark',tf(p,x,-1.6,zv(v)),t,u,ink=.04);W.wet.append((x,zv(v),.34))
    for a in((.9,48.6,1.35,-.28),(-.7,51.5,1.35,-.28),(-16.4,40.3,1.15,-.28),(-18.9,43.1,1.15,-.28),(28.9,29.2,1.2,-.28),(31.2,30.6,1.15,-.28),(33.2,62.6,1.2,-.28)):stone(W,*a)
    # ---- the lighthouse ----
    LH=np.array([42.,1.3,-192.2]);W.LH=LH;prof=[(2.62,0),(2.42,.35),(2.24,1.5),(2.08,2.9),(1.95,4.3),(1.90,5.05)];sg=18
    for i,c in enumerate(((255,250,240),(255,250,240),(236,84,62),(255,250,240),(236,84,62))):p,u,t=tube([prof[i][0],prof[i+1][0]],[prof[i][1],prof[i+1][1]],sg,6,.42);n=np.stack([p[:,0],np.full(len(p),.25),p[:,2]],1);n/=np.linalg.norm(n,axis=1,keepdims=True);nk=n*[1,0,1];W.add('brick',tf(p,*LH),t,u,c,n,.07,inkn=nk/np.linalg.norm(nk,axis=1,keepdims=True))
    p,u,t=tube([1.9,3.05,3.25,3.25,3.2],[4.7,4.98,5.05,5.24,5.26],sg,8,.8,cap1=True);W.add('planks',tf(p,*LH),t,u,ink=.06)
    p,u,t=tube([3.16,3.24,3.16,3.08,3.16],[5.88,5.95,6.02,5.95,5.88],16);W.add('flat',tf(p,*LH),t,None,(128,78,50),ink=.03)
    for k in range(12):a=k/12*2*np.pi;p,u,t=box(.11,.75,.11);W.add('flat',tf(p,LH[0]+np.cos(a)*3.14,LH[1]+5.6,LH[2]+np.sin(a)*3.14,-a),t,None,(128,78,50),ink=.025,inkfar=30)
    p,u,t=tube([1.65,1.65,1.5],[5.24,5.55,5.6],14,5,.42);W.add('brick',tf(p,*LH),t,u,ink=.05)
    p,u,t=tube([1.32,1.32],[5.55,7.1],14);W.add('lamp',tf(p,*LH),t,None,np.where(p[:,1:2]>6.3,[[255,250,206]],[[255,226,120]]),ink=0)
    for k in range(7):a=k/7*2*np.pi+.2;p,u,t=box(.13,1.55,.13);W.add('flat',tf(p,LH[0]+np.cos(a)*1.38,LH[1]+6.33,LH[2]+np.sin(a)*1.38,-a),t,None,(96,58,42),ink=.03)
    p,u,t=tube([1.6,2.35,2.28,1.25,.35,.0],[7.02,7.06,7.16,8.2,8.95,9.12],16,4,.5);n=np.stack([p[:,0],np.hypot(p[:,0],p[:,2])*.9+.2,p[:,2]],1);W.add('roof',tf(p,*LH),t,u,nrm=n/np.linalg.norm(n,axis=1,keepdims=True),ink=.07);ball(W,'flat',LH[0],LH[1]+9.32,LH[2],.27,1,0,(255,210,70),.045)
    da=-1.32;R=2.36;p=np.array([(-.62,0,0),(.62,0,0),(-.62,2.1,0),(.62,2.1,0)]);W.add('door',tf(p,LH[0]+np.sin(da)*(R+.14),LH[1]+.02,LH[2]+np.cos(da)*(R+.14),da),[(0,1,2),(1,3,2)],[(0,1),(1,1),(0,0),(1,0)],nrm=np.tile([np.sin(da),.2,np.cos(da)],(4,1)),ink=0)
    p,u,t=box(1.5,2.3,.3);W.add('flat',tf(p,LH[0]+np.sin(da)*(R-.1),LH[1]+1.12,LH[2]+np.cos(da)*(R-.1),da),t,None,(196,190,196),ink=.045)
    for a,y,r in((-.35,3.55,1.99),(.9,2.2,2.12),(-2.2,2.2,2.12),(2.6,3.6,1.99)):p,u,t=box(.55,.8,.22);W.add('flat',tf(p,LH[0]+np.sin(a)*r,LH[1]+y,LH[2]+np.cos(a)*r,a),t,None,(72,136,196),ink=.045)
    shadow(W,LH[0],1.3,LH[2],3.1,2.7,2.4);W.keep.append((LH[0],LH[2],3.4));mush(W,38.3,zv(33.5),1.3);palm(W,44.8,1.3,zv(34.4),.9,2.2);rock(W,36.9,1.3,zv(28.6),.7,1);rock(W,46,1.3,zv(29.8),.85,2.4);rock(W,44.6,1.3,zv(27.2),.6,.7);bush(W,40.2,1.3,zv(36.3),.7)
    # ---- the hut ----
    hx,hz=-33.,zv(65.5);p,u,t=box(6,2.6,5,2.4);W.add('planks',tf(p,hx,1.3,hz),t,u,(255,246,226),ink=.06)
    e,r,xa,xb,za,zb=2.45,4.4,-36.5,-29.5,zv(62.4),zv(68.6);P_=[(xa,e,za),(xb,e,za),(xa,r,hz),(xb,r,hz),(xa,e,zb),(xb,e,zb),(xa,e-.2,za),(xb,e-.2,za),(xa,e-.2,zb),(xb,e-.2,zb)]
    P_=np.array(P_);W.add('roof',P_[[0,1,2,3,2,3,4,5]],[(0,1,2),(1,3,2),(4,5,6),(5,7,6)],[(0,1.8),(3.5,1.8),(0,0),(3.5,0),(0,0),(3.5,0),(0,1.8),(3.5,1.8)],nrm=[(0,.8,.6)]*4+[(0,.8,-.6)]*4,ink=.07)
    for x,s_ in((-35.95,-1),(-30.05,1)):W.add('planks',[(x,2.5,za-.6),(x,2.5,zb+.6),(x,4.25,hz)],[(0,1,2)] if s_<0 else [(0,2,1)],[(0,0),(2,0),(1,.8)],nrm=[(s_,0,0)]*3,ink=0)
    p=np.array([(-.6,0,0),(.6,0,0),(-.6,2.,0),(.6,2.,0)]);W.add('door',tf(p,-33.9,0,zv(63)+.03),[(0,1,2),(1,3,2)],[(0,1),(1,1),(0,0),(1,0)],nrm=[(0,.2,1)]*4,ink=0);p,u,t=box(1.,.9,.14);W.add('flat',tf(p,-31.3,1.5,zv(63)),t,None,(72,136,196),ink=.04)
    p,u,t=box(.9,2.3,.9,1.4);W.add('brick',tf(p,-31.3,3.95,zv(66.7)),t,u,ink=.05);W.chimney=np.array([-31.3,5.2,zv(66.7)]);shadow(W,hx,0,hz,4.4,3.6,1.6);W.keep.append((hx,hz,4.8))
    for x,v,y,s_ in((-28.5,61.9,0,1.1),(-30.9,61.6,0,1.15)):p,u,t=box(s_,s_,s_,1.3);W.add('planks',tf(p,x,y+s_/2,zv(v),x),t,u,ink=.04);W.keep.append((x,zv(v),s_))
    # rowboat on the beach
    def boat(x,y,z,ry,rz=0):
        P_,U_,T_=[],[],[];k=9
        for i in range(k):
            t=i/(k-1)*2-1;w=.86*(1-abs(t)**2.4);kl=.62*(1-.5*abs(t)**3)
            for q in range(7):a=q/6*np.pi;P_.append((t*2.05,-np.sin(a)*kl+.12*t*t*1.6,np.cos(a)*w+1e-4));U_.append((t*1.1,q/6*1.3))
        for i in range(k-1):
            for q in range(6):a=i*7+q;T_+=[(a,a+1,a+7),(a+1,a+8,a+7)]
        P_=np.array(P_);W.add('planks',tf(P_,x,y+.62,z,ry,rz=rz),T_,U_,(255,236,214),ink=.05);T2=[(c,b,a) for a,b,c in T_];W.add('flat',tf(P_*[.95,.92,.93],x,y+.64,z,ry,rz=rz),T2,None,(120,72,48),ink=0)
        for t in(-.35,.45):p,u,tt=box(.3,.07,1.5);W.add('planks',tf(p+[t*2,-.12,0],x,y+.64,z,ry,rz=rz),tt,u,ink=.03,inkfar=25)
        W.keep.append((x,z,2.2))
    boat(20.4,-.42,zv(34.6),-.55,.10);shadow(W,20.6,-.38,zv(34.6),2.1,1.2,.3);boat(-22.6,WL-.25,zv(52.6),1.45);W.wet.append((-22.6,zv(52.6),1.05))
    # sea stacks
    for x,v,r0,r1,y0,h,sg_ in((37.2,63.4,2.6,2.3,-1.7,2.6,13),(41.5,65.1,2.1,1.6,-1.7,7.6,12),(45.6,60.4,1.45,1.1,-1.,4.4,10),(40.4,57.6,1.1,.8,-1,2.6,9),(56,48,2.2,1.5,-1.4,5.6,11),(60,20,1.8,1.2,-1.4,3.9,10)):
        p,u,t=tube([r0*1.05,r0,lerp(r0,r1,.5)*1.04,r1*1.02,r1*.9],[0,1.0,h*.55,h-.22,h],sg_,4,.35,cap1=True,wob=.16);W.add('rock',tf(p,x,y0,zv(v),x),t,u,np.where(p[:,1:2]+y0<WL+.3,[[170,166,190]],[[255,252,250]]),ink=.07);W.wet.append((x,zv(v),r0*1.02));p2,u2,t2=tube([r1*1.0,r1*1.02,r1*.7,0],[h-.18,h,h+.14,h+.18],sg_,2,.5,wob=.12);W.add('grass',tf(p2,x,y0,zv(v),x),t2,p2[:,[0,2]]/4,nrm=np.tile([0,1.,0],(len(p2),1)),ink=.05)
    bush(W,42,5.95,zv(65.5),.55);bush(W,45.6,3.4,zv(60.4),.45);mush(W,37.6,zv(63.6),.95)
    # trees, palms, rocks, bushes, as the game has them
    for x,v,s_,r in((14.9,7.2,1,.5),(23.6,16.6,1.12,2.2),(18.6,25.5,.95,4),(22.4,39.6,1.05,1.2),(21.8,59.4,1,3.4),(25,73.6,1.1,5.2)):palm(W,x,float(S.at(x,zv(v))[0]),zv(v),s_,r)
    for x,v,s_,r in((9,5.6,1.1,.4),(-9.5,5.4,1,2),(-38.6,7.4,1.15,1),(-12.5,62.6,1.1,3),(10.6,62,1,.7),(-20.4,75.2,1.15,2.2),(12.8,74.2,1,4.4),(-26.2,71.4,.95,5)):tree(W,x,0,zv(v),s_,r)
    tree(W,-23.6,.3,zv(47.3),.95,1.3)
    for x,v,s_,ry,sy in((6.4,3.2,1.25,.3,1),(4.9,21.4,1.2,2.2,1.05),(-7.2,2.8,.95,1.4,1.1),(11.4,12.6,.7,2,1),(-42.6,12.4,1.3,.5,1.2),(-41.6,31,1.1,2.6,1),(4.6,58.6,1.05,1.1,1),(-16.6,69.8,.8,.2,1),(14.2,67.4,.9,2.9,1),(-6.8,75.4,1.2,.9,1.25),(9.4,75.8,1,2.2,1.1),(-40.2,59.2,1.2,1.2,1.2)):rock(W,x,0,zv(v),s_,ry,sy)
    for x,v,s_,ry,sy in((23.4,4.6,1.5,.4,1.1),(26.8,6.2,1.1,2,1),(14.6,48.2,.8,1,1),(24.8,49.8,.6,3,1),(26.6,62.8,.75,.3,1),(23.2,79.4,1.3,1.7,1.2),(16.8,78.6,.9,2.5,1)):rock(W,x,float(S.at(x,zv(v))[0]),zv(v),s_,ry,sy)
    for x,v,s_,ry,sy in((20.6,49.6,1.15,.6,1),(33.8,44.8,1.3,2.1,1.2),(-31.6,48.4,.95,1,1),(47.6,45.4,1.5,.2,1.3),(-10.4,47.8,.8,2.4,1),(36.8,13.6,1.6,1.3,1.3),(31.4,52.6,.7,.9,1),(44.4,12,1.1,3,1)):rock(W,x,WL-.25,zv(v),s_,ry,sy)
    for x,v,s_ in((-5.6,3.2,.8),(-15.4,4.6,.9),(12.2,4.2,.75),(-40.4,20.4,.95),(-41.4,34.4,.85),(11.6,35.6,.7),(-9.4,70.6,.85),(7.6,72.4,.8),(-33.6,60.8,.7),(15.4,60.8,.7),(-2.6,76,.7),(5.4,76.2,.6),(-13.6,76.6,.9),(-27.4,76.8,.85)):bush(W,x,0,zv(v),s_)
    for x,v,s_,ry,sy in((-38.4,92.4,1.7,.4,1.25),(45.4,71.6,1.1,1.3,1.1),(30.6,81.4,.9,2,1),(40.8,100.6,1.3,2.8,1.1)):rock(W,x,7.2,zv(v),s_,ry,sy)
    for x,v,s_ in((20.4,82.6,.85),(34.4,88.6,.8),(-16.2,81.4,.8),(26.4,98.2,.9),(44.6,84.4,.75),(38.4,76.2,.7)):bush(W,x,7.2,zv(v),s_)
    tree(W,33.4,7.2,zv(93.6),1.15,1);tree(W,22.6,7.2,zv(102),1,4)
    # ---- how far is each bit of water from land: 256 x 256 dots, a quarter step each, for the bay in the east; the same trick as in the game ----
    N=256;cs=.25;mx0,mv0=6.,-6.;gx=mx0+(np.arange(N)+.5)*cs;gv=mv0+(np.arange(N)+.5)*cs;X,V=np.meshgrid(gx,gv);Z=Z3-V;m=S.at(X.ravel(),Z.ravel()).reshape(N,N)>WL+.02
    for q in W.plates:
        if q['bot']<WL:m|=inside(q['p'],X,Z)
    for x,z,r in W.wet:m|=np.hypot(X-x,Z-z)<r
    d=nd.distance_transform_edt(~m)*cs-nd.distance_transform_edt(m)*0;W.dist=np.clip(d/8*255,0,255).round().astype(np.uint8);W.dist_at=(mx0,Z3-mv0,N*cs)
    return W
def grassy(W,x,z,y,r=.1):
    """may something small grow here?"""
    ok=np.zeros(np.shape(x),bool)
    for q in W.plates:
        if q['walk'] and abs(q['top']-y)<.01:ok|=inside(q['p'],x,z)
    for a,b,c in W.keep:ok&=np.hypot(x-a,z-b)>c+r
    return ok
if __name__=='__main__':
    W=build();n=sum(len(o.tri) for o in W.o);k=sum(len(o.tri) for o in W.o if o.ink);print(len(W.o),'objects',n,'triangles, with ink',n+k)
    import collections;c=collections.Counter()
    for o in W.o:c[o.mat]+=len(o.tri)
    print(c)
