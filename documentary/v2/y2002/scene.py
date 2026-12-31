"""Puts one picture together, in the order a game of 2002 did it: sky, land, ink copies, sea, flat shadows, grass, hero, puffs, then the soft distance and the glow, then the copy to the television."""
import os,sys,pickle,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/engine',HERE+'/../shared']
import paints,world as wd
from gx import GX,Texture,Chain,look,persp,Copy
from actors import pose,META
sm=wd.sm;lerp=wd.lerp;WL=wd.WL;Z3=wd.Z3
norm=lambda v:np.asarray(v,float)/np.linalg.norm(v)
SUN=np.array([np.sin(1.32)*np.cos(.2),np.sin(.2),-np.cos(1.32)*np.cos(.2)])          # where the drawn sun hangs (as in the game)
LIGHT=np.array([np.sin(2.40)*np.cos(.70),np.sin(.70),-np.cos(2.40)*np.cos(.70)])     # the lamp that lights the land: same side as the drawn sun, higher and nearer to us
FOG=(60.,360.,(198,232,250))
INK=(34,22,22)
WIND=np.array([.85,.40])
def gust(x,z,t):return np.sin(x*.21+z*.13-t*1.4)*.6+np.sin(-x*.37+z*.52+t*2.1)*.28+np.sin(x*1.9+z*2.3+t*3.7)*.1
# ---- how the colour steps are chained for every kind of paint (checked against the 16 steps of the chip) ----
C_TOON=Chain().step(c=('r0','r1','tex','zero'),tex=1,coord=1).step(c=('zero','tex','prev','zero'),a=('zero','zero','zero','tex'),tex=0,coord=0).step(c=('zero','ras','prev','zero'))   # light strip -> times painting -> times the colour painted on the corner
C_FLAT=Chain().step(c=('r0','r1','tex','zero'),tex=0,coord=0).step(c=('zero','ras','prev','zero'))
C_FACE=Chain().step(c=('r0','r1','tex','zero'),tex=1,coord=1).step(c=('zero','tex','prev','zero'),a=('zero','zero','zero','tex'),tex=0,coord=0)
C_CUT=Chain().step(c=('r0','r1','tex','zero'),tex=1,coord=1).step(c=('zero','tex','prev','zero'),tex=0,coord=0).step(c=('zero','ras','prev','zero'),a=('zero','zero','zero','tex'),tex=1,coord=2)   # the same, and dots above (or below) a height are left out: the height travels as a picture coordinate too
C_CUTFACE=Chain().step(c=('r0','r1','tex','zero'),a=('zero','zero','zero','tex'),tex=1,coord=1,ato='r0').step(c=('zero','tex','prev','zero'),a=('zero','zero','zero','tex'),tex=0,coord=0).step(a=('zero','prev','tex','zero'),tex=1,coord=2)
C_CUTINK=Chain().step(c=('zero','zero','zero','ras'),a=('zero','zero','zero','tex'),tex=0,coord=0)
C_PS=Chain().step(c=('zero','tex','ras','zero'),a=('zero','zero','zero','tex'),tex=0,coord=0,cop=dict(scale=2)).step(a=('zero','prev','tex','zero'),tex=1,coord=1)
C_INK=Chain().step(c=('zero','zero','zero','ras'))
C_TEX=Chain().step(c=('zero','tex','ras','zero'),a=('zero','tex','ras','zero'),tex=0,coord=0)
C_COL=Chain().step(c=('zero','zero','zero','ras'),a=('zero','zero','zero','ras'))
C_GLOW=Chain().step(c=('zero','zero','zero','ras'),a=('zero','tex','ras','zero'),tex=0,coord=0)
C_SEA=(Chain().step(c=('zero','zero','zero','tex'),tex=4,coord=4)                                                    # blue in three steps by the height of the wave
  .step(c=('prev','tex','texA','zero'),tex=0,coord=0,shift=(2,3,0,.985,0.))                                          # the shore strip, read at the place the distance picture says
  .step(c=('zero','zero','zero','prev'),a=('zero','tex','ras','zero'),tex=1,coord=1,shift=(3,5,1,.30,.30),ato='r0')  # first layer of wave lines, bent by the wobble picture
  .step(c=('prev','konst','r0A','zero'),a=('zero','tex','ras','zero'),tex=1,coord=2,shift=(3,5,1,-.24,.24),k=(246,252,255)) # second layer
  .step(c=('prev','konst','prevA','zero'),k=(246,252,255)))
class Meadow:
    """grass and flowers: where they stand is thrown once; what is drawn is chosen again for every picture"""
    def __init__(s,W,clear=()):
        r=np.random.default_rng(2024);A=[(-46,15.5,0,43,0,5200),(-47,19,54,80,0,2200),(36,47.6,25,37.8,1.3,170),(-45,49.6,68,105,7.2,1500)];X=[];Fl=[]
        path=np.array(W.path)
        def ok(x,z,y,rr):
            m=wd.grassy(W,x,z,y,rr)
            for d in((.35,0),(-.35,0),(0,.35),(0,-.35)):m&=np.any([wd.inside(q['p'],x+d[0],z+d[1]) for q in W.plates if q['walk'] and abs(q['top']-y)<.01],0)
            return m&(np.min(np.hypot(x[:,None]-path[:,0],z[:,None]-path[:,1]),1)>1.55)
        s.ok=ok
        for x0,x1,v0,v1,y,n in A:
            x=r.uniform(x0,x1,n);z=Z3-r.uniform(v0,v1,n);dens=wd.noise(x*.16+5,z*.16+9);m=ok(x,z,y,.05)&(r.random(n)<.25+1.1*dens);k=m.sum();X.append(np.stack([x[m],np.full(k,y),z[m],r.uniform(.75,1.35,k)*(.8+.5*dens[m]),r.uniform(0,6.28,k)],1))
            nc=int(n*.05);cx=r.uniform(x0,x1,nc);cz=Z3-r.uniform(v0,v1,nc)
            for i in range(nc):
                q=r.integers(4,9);a=r.uniform(0,6.28,q);d=r.uniform(.15,1.,q);x=cx[i]+np.cos(a)*d;z=cz[i]+np.sin(a)*d;m=ok(x,z,y,.1);k=int(m.sum())
                if k:Fl.append(np.stack([x[m],np.full(k,y),z[m],r.uniform(.85,1.25,k),r.uniform(0,6.28,k),np.full(k,r.integers(0,4))],1))
        s.tuft=np.concatenate(X);s.flow=np.concatenate(Fl)
        # painted patches: lighter and darker green, laid flat
        P=[]
        for x0,x1,v0,v1,y,n in A:
            k=int(n*.045);x=r.uniform(x0,x1,k);z=Z3-r.uniform(v0,v1,k);sz=r.uniform(1.1,3.,k);in_=lambda a,b:np.any([wd.inside(q['p'],a,b) for q in W.plates if q['walk'] and abs(q['top']-y)<.01],0);m=in_(x+sz,z)&in_(x-sz,z)&in_(x,z+sz)&in_(x,z-sz);P+=[(a,y,b,c,e,int(f)) for a,b,c,e,f in zip(x[m],z[m],sz[m],r.uniform(0,6.28,m.sum()),r.random(m.sum())<.5)]
        s.patch=P
    @staticmethod
    def blades(T,t,bend=None,far=30.,eye=None):
        """T: n x 5 (x,y,z,size,turn). Four blades a tuft, three triangles each"""
        n=len(T);nb=4;L=np.array([0,1.75,3.3,4.9]);H=np.array([.42,.34,.46,.30]);W_=np.array([.055,.05,.052,.045]);k=T[:,3:4]*(sm(far,far*.78,np.hypot(T[:,0]-eye[0],T[:,2]-eye[2]))[:,None] if eye is not None else 1)
        a=T[:,4:5]+L[None];sx,sz=np.cos(a),np.sin(a);fx,fz=-sz,sx;h=H*k;w=W_*k**.5;le=h*.55;bx=T[:,0:1]+fx*.05;bz=T[:,2:3]+fz*.05
        P=np.stack([np.stack(q,-1) for q in((bx-sx*w,0*h,bz-sz*w),(bx+sx*w,0*h,bz+sz*w),(bx-sx*w*.75+fx*le*.30,h*.55,bz-sz*w*.75+fz*le*.30),(bx+sx*w*.75+fx*le*.30,h*.55,bz+sz*w*.75+fz*le*.30),(bx+fx*le,h,bz+fz*le))],2)
        g=(gust(T[:,0],T[:,2],t)+.35)[:,None,None];hh=P[...,1];P[...,0]+=WIND[0]*g*hh**2*.75;P[...,2]+=WIND[1]*g*hh**2*.75
        if bend is not None:
            for (px,pz,pw,pr) in bend:
                dx=(T[:,0]-px)[:,None,None];dz=(T[:,2]-pz)[:,None,None];l=np.hypot(dx,dz)+1e-3;q=(1-sm(.25,pr,l))*pw;P[...,0]+=dx/l*q*hh*1.1;P[...,2]+=dz/l*q*hh*1.1;P[...,1]*=1-.55*q
        P[...,1]+=T[:,1][:,None,None];uv=np.broadcast_to(np.array([[0,.99],[1,.99],[0,.42],[1,.42],[.5,.01]]),(n,nb,5,2)).reshape(-1,2);i=np.arange(n*nb)[:,None,None]*5;tri=(i+np.array([[0,1,2],[1,3,2],[2,3,4]])).reshape(-1,3);return P.reshape(-1,3),uv,tri
    @staticmethod
    def flowers(F,t,eye,size=None):
        """F: n x 6. A stem of 2 triangles, a head of 6 with his flower painted on it"""
        n=len(F);k=F[:,3]*(1 if size is None else size);h=.30*k*(.80+.35*((F[:,4]*7)%1));g=(gust(F[:,0],F[:,2],t)+.3)*h**2*.9;tx=F[:,0]+WIND[0]*g;tz=F[:,2]+WIND[1]*g;y=F[:,1];w=.013*k+.004
        S=np.stack([np.stack(q,-1) for q in((F[:,0]-w,y,F[:,2]),(F[:,0]+w,y,F[:,2]),(tx-w,y+h,tz),(tx+w,y+h,tz))],1);i=np.arange(n)[:,None,None]*4;st=(i+np.array([[0,1,2],[1,3,2]])).reshape(-1,3)
        # the head leans half to the sky and half to us, each a little differently
        cen=np.stack([tx,y+h,tz],-1);v=np.asarray(eye)-cen;v[:,1]=0;v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6);j_=np.stack([np.cos(F[:,4]),0*h,np.sin(F[:,4])],-1);N=v*.62+j_*.42+np.array([0,.80,0]);N/=np.linalg.norm(N,axis=1,keepdims=True);A=np.cross(N,j_[:,[2,1,0]]*[1,1,-1]+[0,.01,0]);A/=np.linalg.norm(A,axis=1,keepdims=True);B=np.cross(N,A);r=.125*k;a=np.arange(6)/6*2*np.pi
        ring=cen[:,None]+(A[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*r[:,None,None]+N[:,None]*(r*.28)[:,None,None];Hd=np.concatenate([cen[:,None],ring],1);kind=F[:,5].astype(int)
        u=np.concatenate([[.5],.5+.5*np.cos(a)]);v=np.concatenate([[.5],.5+.5*np.sin(a)]);uv=np.stack([(kind[:,None]%2+.03+.94*u[None])/2,(kind[:,None]//2+.03+.94*v[None])/2],-1).reshape(-1,2);i=np.arange(n)[:,None,None]*7;ht=(i+np.array([[0,j+1,(j+1)%6+1] for j in range(6)])).reshape(-1,3);return S.reshape(-1,3),st,Hd.reshape(-1,3),uv,ht
class Pip:
    def __init__(s,D,T):
        s.D=D;s.A=Texture(D['tex'][:,:256],'cmpr',name='pip head');s.B=Texture(D['tex'][:,256:],'cmpr',name='pip body');s.t=[D['tri'][D['mat']==0],D['tri'][D['mat']==1]];s.uv=[D['uv']*[2,1],(D['uv']-[.5,0])*[2,1]]
        s.eyes={str(n):Texture(e,'rgb5a3',name='eyes '+str(n)) for n,e in zip(D['face_eyes_names'],D['face_eyes'])};s.brows={str(n):Texture(e,'rgb5a3',name='brows '+str(n)) for n,e in zip(D['face_brows_names'],D['face_brows'])};s.mouths={str(n):Texture(e,'rgb5a3',name='mouth '+str(n)) for n,e in zip(D['face_mouths_names'],D['face_mouths'])}
    def bend(s,M,flow=None):
        """M: 24 x 3 x 4 already in the world. flow: m x 3 places of the scarf end in the world (a little chain), instead of the stiff bone"""
        D=s.D;q=np.einsum('nk,nkij->nij',D['weight'],M[D['bone']]);f=lambda v,t=False:np.einsum('nij,nj->ni',q[:,:,:3],v)+(q[:,:,3] if t else 0);P=f(D['pos'],True);N=f(D['nrm']);I=f(D['inkn'])
        for a in(N,I):a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6)
        if flow is not None:
            m=D['flow']>.001;fl=D['flow'][m];C,Fr=flow;k=np.clip(fl,0,1)*(len(C)-1);i=np.minimum(k.astype(int),len(C)-2);u=(k-i)[:,None];c=C[i]*(1-u)+C[i+1]*u;R=Fr[i]*(1-u[...,None])+Fr[i+1]*u[...,None];over=np.maximum(fl-1,0)[:,None]*.24
            p=D['pos'][m];cx=np.interp(fl,[0,1],[.128,.148]);cy=np.interp(fl,[0,1],[.668,.482]);cz=.196+.030*np.sin(np.minimum(fl,1)*2.2);lx=p[:,0]-cx;lz=p[:,2]-cz;scale=np.linalg.norm(M[3][:,0])
            lift=sm(0,.18,fl)[:,None];Q=c+(R[:,:,0]*lx[:,None]+R[:,:,2]*lz[:,None]-R[:,:,1]*over)*scale;P[m]=P[m]*(1-lift)+Q*lift
            for a,k_ in((N,'nrm'),(I,'inkn')):v=D[k_][m];w=R[:,:,0]*v[:,:1]+R[:,:,1]*v[:,1:2]+R[:,:,2]*v[:,2:];a[m]=a[m]*(1-lift)+w*lift
        return P,N,I
BLADE=lambda:paints.pil(8,32,lambda d,K:[d.rectangle([0,0,8*K,32*K],fill=(170,232,84,255)),d.rectangle([0,7*K,8*K,32*K],fill=(112,204,62,255)),d.rectangle([0,20*K,8*K,32*K],fill=(62,154,48,255))])
def FLOWER():
    """his flowers, seen from above, five petals, a dark line round them: yellow, blue, white, pink"""
    C=[((255,206,44),(255,232,120),(226,132,30)),((92,130,238),(144,176,255),(255,214,70)),((255,250,242),(255,255,255),(255,200,60)),((255,150,172),(255,196,206),(255,226,110))]
    def f(d,K):
        for q,(a,b,c) in enumerate(C):
            X,Y=(q%2)*64+32,(q//2)*64+32
            for g,col,rr in((3.2,(48,34,34),0),(0,a,0),(-4.5,b,2)):
                for i in range(5):an=i/5*2*np.pi-.3;x=X+np.cos(an)*(16+rr*0);y=Y+np.sin(an)*16;r=12.4+g;d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=col+(255,))
            d.ellipse([(X-9)*K,(Y-9)*K,(X+9)*K,(Y+9)*K],fill=(48,34,34,255));d.ellipse([(X-7)*K,(Y-7)*K,(X+7)*K,(Y+7)*K],fill=c+(255,))
    return paints.pil(128,128,f)
class Scene:
    def __init__(s):
        c=HERE+'/data/world.pkl';src=max(os.path.getmtime(HERE+'/'+f) for f in('world.py','paints.py'))
        if os.path.exists(c) and os.path.getmtime(c)>src:s.W,TT,OO=pickle.load(open(c,'rb'))
        else:
            os.makedirs(HERE+'/data',exist_ok=True);s.W=wd.build();TT,OO=paints.build();pickle.dump((s.W,TT,OO),open(c+'.%d'%os.getpid(),'wb'));os.replace(c+'.%d'%os.getpid(),c)
        s.g=GX();s.T={k:Texture(a,OO[k][0],OO[k][1],k) for k,a in TT.items()};s.wrap={k:OO[k][2] for k in TT};s.wrap['fringe']='repeat'
        s.T['dist']=Texture(np.repeat(s.W.dist[...,None],4,2),'i8',False,'dist');s.T['blade']=Texture(BLADE(),'cmpr',True,'blade');s.T['flower']=Texture(FLOWER(),'cmpr',True,'flower')
        w=np.zeros((8,64,4),np.uint8);w[...,3]=255;w[:,:,:3]=(22,104,210);w[:,23:,:3]=(36,132,230);w[:,43:,:3]=(78,172,246);w[:,57:,:3]=(132,206,252);s.T['swell']=Texture(w,'rgba8',False,'swell')
        for o in s.W.o:
            n=o.nrm;s_=np.clip((n@LIGHT)*.5+.5,0,1);o.grp=o.grp or ''
        s.M=Meadow(s.W);f=HERE+'/../shared/data/pip02.npz'
        if not os.path.exists(f):import subprocess;subprocess.run([sys.executable,HERE+'/build_pip.py'],check=True)
        s.pd=Pip(np.load(f),s.T)
    # ---------------- camera ----------------
    def begin(s,eye,to,fov=36,t=0.,roll=0.,near=.1):
        s.pre=0;s.eye=np.array(eye,float);s.to=np.array(to,float);s.fov=fov;s.t=t;s.V=look(eye,to,(np.sin(roll),np.cos(roll),0));s.MV=persp(fov,near)@s.V;s.near=near;s.fwd=-s.V[2,:3];s.right=s.V[0,:3];s.up=s.V[1,:3];h=np.radians(fov)/2;v=np.arctan(np.tan(h)*4/3);s.half=np.arctan(np.hypot(np.tan(h),np.tan(v)));s.tv,s.th=np.tan(h),np.tan(v)
    def clear(s):s.g.begin(FOG[2])
    def count(s):
        """what this picture cost, the hero drawn once more for his shadow included"""
        d=s.g.stats();d['tris']+=s.pre;return d
    def sees(s,c,r):
        d=np.asarray(c)-s.eye;z=d@s.fwd;x=np.abs(d@s.right);y=np.abs(d@s.up);return (z>-r)&(x-z*s.th<r*np.hypot(1,s.th))&(y-z*s.tv<r*np.hypot(1,s.tv))
    # ---------------- sky ----------------
    def sky(s,t,sun=True,clouds=True,az0=0.):
        g=s.g;e=s.eye;M=persp(s.fov,1.,3000)@s.V
        P,U,T=[],[],[];na,ne=24,7;els=np.radians([-6,0,6,14,26,42,62,88])
        for j,el in enumerate(els):
            for i in range(na+1):a=i/na*2*np.pi;P.append((np.sin(a)*np.cos(el)*900,np.sin(el)*900,-np.cos(a)*np.cos(el)*900));U.append((i/na*4,1-np.clip(np.sin(el)*1.12,.006,.99)))
        for j in range(ne):
            for i in range(na):b=j*(na+1)+i;T+=[(b,b+1,b+na+1),(b+1,b+na+2,b+na+1)]
        W255=lambda n,c=(255,255,255,255):np.tile(np.array(c,np.uint8),(n,1));g.draw(M,np.array(P)+e,T,C_TEX,uv=[U],col=[W255(len(P))],tex=[s.T['sky']],wrap=['repeat'],cull='none',ztest=False,zwrite=False,name='sky')
        at=lambda az,el,r:np.array([np.sin(az)*np.cos(el)*r,np.sin(el)*r,-np.cos(az)*np.cos(el)*r])
        def card(az,el,w,h,r=800,rz=0.,u=(0,1)):
            c=at(az,el,r);n=norm(-c);R=norm(np.cross((0,1,0),n));Up=np.cross(n,R);R,Up=R*np.cos(rz)+Up*np.sin(rz),Up*np.cos(rz)-R*np.sin(rz);return [c-R*w/2-Up*h/2,c+R*w/2-Up*h/2,c-R*w/2+Up*h/2,c+R*w/2+Up*h/2],[(u[0],1),(u[1],1),(u[0],0),(u[1],0)]
        def cards(L,tex,col=(255,255,255,255),chain=C_TEX,blend='alpha',aref=100):
            P=np.concatenate([a for a,_ in L])+e;U=np.concatenate([b for _,b in L]);n=len(L);T=(np.arange(n)[:,None,None]*4+np.array([[0,1,2],[1,3,2]])).reshape(-1,3);g.draw(M,P,T,chain,uv=[U],col=[W255(len(P),col)],tex=[s.T[tex]],wrap=['clamp'],cull='none',ztest=False,zwrite=False,blend=blend,aref=aref,name='sky '+tex)
        cards([card(np.pi-.14+k*.62,.050,560,190,r=870) for k in range(5)],'mount');cards([card(az,.022,w,h,r=850) for az,w,h in((.95,280,100),(1.78,330,104),(2.35,220,80),(.22,210,76))],'isle')
        if sun:
            c=at(1.32,.2,820);n=norm(-c);R=norm(np.cross((0,1,0),n));Up=np.cross(n,R);cards([card(1.32,.2,420,420,r=815)],'glow',(255,236,170,150),C_GLOW,'add',0)
            def fan(r0,r1,n_,w,rot,col):
                P,T=[],[]
                for k in range(n_):a=k/n_*2*np.pi+rot;b=len(P);P+=[c+(R*np.cos(a-w)+Up*np.sin(a-w))*r0,c+(R*np.cos(a+w)+Up*np.sin(a+w))*r0,c+(R*np.cos(a)+Up*np.sin(a))*r1];T.append((b,b+1,b+2))
                g.draw(M,np.array(P)+e,T,C_COL,col=[W255(len(P),col)],cull='none',ztest=False,zwrite=False,name='sun')
            def disc(r,col,n_=28):P=np.array([c]+[c+(R*np.cos(a)+Up*np.sin(a))*r for a in np.linspace(0,2*np.pi,n_,endpoint=False)]);g.draw(M,P+e,[(0,i+1,(i+1)%n_+1) for i in range(n_)],C_COL,col=[W255(len(P),col)],cull='none',ztest=False,zwrite=False,name='sun')
            fan(44,84,12,.115,t*.11+.26,(255,196,60,255));fan(45,98,12,.12,-t*.16,(255,222,92,255));disc(43.5,(255,190,54,255));disc(40,(255,250,214,255))
        if clouds:
            r=np.random.default_rng(606);A,B=[],[]
            for az,el,w,k in((.62,.115,250,1),(.98,.075,190,2),(1.62,.10,235,1),(1.98,.16,270,1),(2.45,.09,220,2),(2.9,.13,260,1),(3.5,.10,250,1),(4.1,.14,300,1),(4.6,.09,230,2),(5.2,.13,290,1),(5.7,.08,200,2),(6.1,.15,260,1),(.25,.09,220,1)):(A if k==1 else B).append(card(az+t*.0035,el,w,w*(.5 if k==1 else .25),r=790))
            for az,el,w,k in((.75,.33,130,2),(1.12,.42,105,1),(1.78,.36,140,2),(2.3,.44,120,1),(3.0,.35,150,2),(3.9,.42,120,1),(4.9,.38,140,2),(5.8,.40,120,1),(.2,.36,120,1)):(A if k==1 else B).append(card(az+t*.006,el,w,w*(.5 if k==1 else .25),r=770))
            cards(A,'cloud1');cards(B,'cloud2')
    # ---------------- land ----------------
    def paint_row(s,mat):return {'leaf':'rampleaf','pine':'rampleaf','frond':'rampleaf'}.get(mat,'ramp3')
    def land(s,light=None,skip=(),shade=(166,158,208),lit=(255,252,240),inkfar=1.):
        g=s.g;L=LIGHT if light is None else light;by={};ink=[]
        for o in s.W.o:
            d=np.linalg.norm(o.c-s.eye)
            if not s.sees(o.c,o.r+.3) or d-o.r>o.far or d<o.near or o.mat in skip:continue
            by.setdefault(o.mat,[]).append(o)
            if o.ink and d-o.r<o.inkfar*inkfar:ink.append(o)
        s.nobj=sum(map(len,by.values()))
        def cat(L_,attrs):
            n=0;T=[];R=[np.concatenate([getattr(o,a) for o in L_]) for a in attrs]
            for o in L_:T.append(o.tri+n);n+=len(o.pos)
            return R,np.concatenate(T)
        for m,O in by.items():
            (P,N,U,C),T=cat(O,('pos','nrm','uv','col'));k=dict(fog=FOG,name=m)
            if m in('lamp','mist'):g.draw(s.MV,P,T,C_COL,col=[C],cull='none',**k);continue
            A=np.concatenate([np.full(len(o.pos),i) for i,o in enumerate(O)]) if 0 else None
            if m=='grass':N=N*0+[0,1,0]
            c=g.light(N,L,(1,1,1),signed=True);rs=np.stack([c[:,0]/255.,np.full(len(c),.5)],1);regs=dict(r0=shade,r1=lit)
            if m in('grass','sand','dirt','fringe'):rs[:,0]=np.maximum(rs[:,0],.8) if m!='sand' else np.maximum(rs[:,0],.66)
            if m in('leaf','pine','frond'):regs['r0']=(166,180,196)
            if m=='flat':g.draw(s.MV,P,T,C_FLAT,uv=[rs],col=[C],tex=[s.T['ramp3']],wrap=['clamp'],regs=regs,**k);continue
            g.draw(s.MV,P,T,C_TOON,uv=[U,rs],col=[C],tex=[s.T[m],s.T[s.paint_row(m)]],wrap=[s.wrap[m],'clamp'],regs=regs,cull='none' if m in('frond','fringe','door') else 'back',aref=110 if m in('frond','fringe') else -1,zoffset=-300 if m=='dirt' else 0,**k)
        if ink:
            (P,I),T=cat(ink,('pos','inkn'));th=np.concatenate([np.full(len(o.pos),o.ink) for o in ink]);d=np.linalg.norm(P-s.eye,axis=1);br=.80+.36*np.sin(P[:,0]*1.31+P[:,1]*2.17+P[:,2]*.63)*np.sin(P[:,2]*1.73-P[:,1]*1.1+P[:,0]*.41);k=36/s.fov
            g.draw(s.MV,P+I*(th*br*np.clip(d*.050/k,.75,4.2))[:,None],T,C_INK,col=[np.tile(np.array(INK+(255,),np.uint8),(len(P),1))],cull='front',fog=(FOG[0],FOG[1]*1.2,FOG[2]),name='ink')
    # ---------------- sea ----------------
    WAVES=((.98,.20,11.,2.05,.085),(.25,.97,8.4,1.75,.075),(-.80,.60,6.1,1.45,.055),(.55,-.83,4.3,1.20,.035))    # direction, length in steps, seconds, height: four waves added up
    def swell(s,x,z,t,amp=1.):
        y=np.zeros(np.shape(x));gx=y.copy();gz=y.copy()
        for a,b,L,T_,h in s.WAVES:k=2*np.pi/L;n=np.hypot(a,b);a,b=a/n,b/n;p=k*(a*x+b*z)-2*np.pi*t/T_/1.6;y+=h*np.cos(p);gx-=h*k*a*np.sin(p);gz-=h*k*b*np.sin(p)
        mx,mz,w=s.W.dist_at;i=np.clip(((x-mx)/w*256).astype(int),0,255);j=np.clip(((mz-z)/w*256).astype(int),0,255);d=np.where((x<mx)|(x>mx+w)|(z>mz)|(z<mz-w),255,s.W.dist[j,i])/255*8;f=(.30+.70*sm(0.,4.5,d))*amp;return y*f,gx*f,gz*f,d
    def sea(s,t,mid,amp=1.,step=.75,lines=(.075,.052)):
        g=s.g;n=65;cx=np.round(mid[0]/step)*step;cz=np.round(mid[1]/step)*step;x=cx+(np.arange(n)-32)*step;z=cz+(np.arange(n)-32)*step;X,Z=np.meshgrid(x,z);X=X.ravel();Z=Z.ravel();e=np.minimum(np.minimum(np.arange(n),n-1-np.arange(n))/6.,1);E=np.outer(e,e).ravel();y,gx,gz,d=s.swell(X,Z,t,amp);y=y*E
        j,i=np.mgrid[0:n-1,0:n-1];b=(j*n+i).ravel();T=np.concatenate([np.stack([b,b+n,b+1],1),np.stack([b+1,b+n,b+n+1],1)])
        def put(X,Y,Z,T,crest,name,far=0):
            mx,mz,w=s.W.dist_at;dist=np.hypot(X-s.eye[0],Z-s.eye[2]);ph=t/5.2+wd.noise(X*.21+3,Z*.21+60)*.75;nn=len(X);u0=np.stack([np.full(nn,.004),ph],1);u3=np.stack([(X-mx)/w,(mz-Z)/w],1)
            a=(255*np.clip(1-sm(60,175,dist),0,1)*(.25+.75*sm(1.2,5.,dist))).round().astype(np.uint8);C=np.stack([a*0+255,a*0+255,a*0+255,a],1).astype(np.uint8)
            uv=[u0,np.stack([X*lines[0]+t*.020,Z*lines[0]*1.0+t*.012],1),np.stack([Z*lines[1]-t*.016+.37,X*lines[1]+t*.019+.21],1),u3,np.stack([crest,np.full(nn,.5)],1),np.stack([X*.11+t*.05,Z*.11-t*.035],1)]
            g.draw(s.MV,np.stack([X,Y+WL,Z],1),T,C_SEA,uv=uv,col=[C],tex=[s.T['shore'],s.T['strokes'],s.T['dist'],s.T['wobble'],s.T['swell']],wrap=['repeat','repeat','clamp','repeat','clamp'],cull='none',fog=(FOG[0]*1.2,FOG[1]*1.5,(150,212,246)),name=name)
        # brighter towards the light and on top, darker in the trough: worked out per corner, cut into three steps by a little strip
        top=y/.21;sl=(-(gx*LIGHT[0]+gz*LIGHT[2]))*E*2.2;put(X,y,Z,T,np.clip(.47+.20*top+.26*sl,.02,.98),'sea');s.waves=(X.reshape(n,n),(y+WL).reshape(n,n),Z.reshape(n,n))
        # around the net: a flat sheet out to the horizon, in rings so that the wave lines keep their size
        a0,a1,b0,b1=x[0],x[-1],z[0],z[-1];xs=np.array([a0-900,a0-160,a0-40,a0,cx,a1,a1+40,a1+160,a1+900]);zs=np.array([b0-900,b0-160,b0-40,b0,cz,b1,b1+40,b1+160,b1+900]);XX,ZZ=np.meshgrid(xs,zs);T=[]
        for j in range(8):
            for i in range(8):
                if 3<=i<=4 and 3<=j<=4:continue
                b=j*9+i;T+=[(b,b+9,b+1),(b+1,b+9,b+10)]
        put(XX.ravel(),XX.ravel()*0,ZZ.ravel(),T,np.full(81,.47),'far sea')
    def net(s,k):
        """the net the sea is made of, drawn over the water as thin white lines (each a ribbon of two triangles, always about one dot wide)"""
        X,Y,Z=s.waves;P=np.stack([X,Y+.012,Z],-1);L=np.concatenate([np.stack([P[:,:-1],P[:,1:]],2).reshape(-1,2,3),np.stack([P[:-1],P[1:]],2).reshape(-1,2,3)]);m=L.mean(1);v=m-s.eye;d=np.linalg.norm(v,axis=1);on=(d<26)&((v@s.fwd)>.4);L,v,d=L[on],v[on],d[on];o=np.cross(L[:,1]-L[:,0],v);o/=np.maximum(np.linalg.norm(o,axis=1),1e-9)[:,None];o*=(d*.00115+.0006)[:,None];n=len(L);Q=np.stack([L[:,0]-o,L[:,0]+o,L[:,1]-o,L[:,1]+o],1).reshape(-1,3);b=np.arange(n)*4;T=np.concatenate([np.stack([b,b+1,b+2],1),np.stack([b+1,b+3,b+2],1)]);a=(205*k*np.clip(1-(d-12)/14,.12,1)).round().astype(np.uint8);C=np.stack([a*0+255,a*0+255,a*0+255,a],1);s.g.draw(s.MV,Q,T,C_COL,col=[np.repeat(C,4,0)],cull='none',blend='alpha',zwrite=False,zoffset=-40,name='net')
    def sparkle(s,t,n=170,near=6,far=90,big=1.):
        """little stars that blink on the water towards the drawn sun"""
        r=np.random.default_rng(77);d=near+(far-near)*r.random(n)**1.4;w=r.normal(0,1,n);az=np.arctan2(SUN[0],SUN[2]);cell=3.;a=az+w*(.05+.9/d);x=s.eye[0]+np.sin(a)*d;z=s.eye[2]+np.cos(a)*d;x=np.floor(x/cell)*cell+cell*((np.sin(np.floor(x/cell)*12.9+np.floor(z/cell)*78.2)*43758.5)%1);z=np.floor(z/cell)*cell+cell*((np.sin(np.floor(x/cell)*39.3+np.floor(z/cell)*11.1)*24634.6)%1)
        y,_,_,ds=s.swell(x,z,t);k=(ds>1.2);sd=(np.sin(x*3.7+z*5.1)*999)%1;p=(t*(.7+.6*sd)+sd*7)%1;b=np.sin(np.clip(p/.45,0,1)*np.pi);k&=b>.05;L=[];dd=np.hypot(x-s.eye[0],z-s.eye[2])
        for i in np.where(k)[0]:L.append(((x[i],WL+y[i]+.05,z[i]),(.10+.0082*dd[i])*b[i]*big,3,(255,255,238,255),0.))
        s.sprites(L,'sparkle')
    def sprites(s,L,name='puffs',blend='alpha',aref=40):
        """L: (place, half size, which drawing 0..7, colour, turn). Flat drawings that always face us: 2 triangles each"""
        if not L:return
        P,U,C=[],[],[]
        for p,h,k,c,r in L:
            p=np.array(p,float);R=(s.right*np.cos(r)+s.up*np.sin(r))*h;Up=(s.up*np.cos(r)-s.right*np.sin(r))*h;P+=[p-R-Up,p+R-Up,p-R+Up,p+R+Up];x,y=(k%4)/4,(k//4)/2;q=.004;U+=[(x+q,y+.5-q),(x+.25-q,y+.5-q),(x+q,y+q),(x+.25-q,y+q)];C+=[c]*4
        n=len(L);T=(np.arange(n)[:,None,None]*4+np.array([[0,1,2],[1,3,2]])).reshape(-1,3);s.g.draw(s.MV,P,T,C_TEX,uv=[U],col=[np.array(C,np.uint8)],tex=[s.T['fx']],wrap=['clamp'],cull='none',blend=blend,aref=aref,zwrite=False,name=name)
    def gulls(s,L):
        """L: (place, heading, flap, size). Six triangles each, white with dark wing tips"""
        P,C,T=[],[],[]
        for p,h,f,z in L:
            fw=np.array([np.sin(h),0,np.cos(h)]);rt=np.array([np.cos(h),0,-np.sin(h)]);u=np.array([0,1.,0]);b=len(P);p=np.array(p,float);a=np.sin(f)*.55+.12;m=np.sin(f-.9)*.5
            P+=[p+fw*.42*z,p-fw*.42*z,p+u*.07*z];C+=[(255,255,255,255)]*2+[(255,255,255,255)]
            for sg in(-1,1):
                w1=p+(rt*sg*.55+u*a*.55+fw*.12)*z;w2=w1+(rt*sg*.62*np.cos(m)+u*m*.62-fw*.20)*z;k=len(P);P+=[p+fw*.20*z,p-fw*.16*z,w1+fw*.10*z,w1-fw*.16*z,w2,w1+(w2-w1)*.55+fw*.03*z,w1+(w2-w1)*.55-fw*.10*z];C+=[(255,255,255,255)]*4+[(60,62,80,255)]+[(238,242,250,255)]*2;T+=[(k,k+1,k+2),(k+1,k+3,k+2),(k+2,k+3,k+5),(k+3,k+6,k+5),(k+5,k+6,k+4)]
            T+=[(b,b+1,b+2)]
        s.g.draw(s.MV,P,T,C_COL,col=[np.array(C,np.uint8)],cull='none',fog=FOG,name='gulls')
    # ---------------- on the ground ----------------
    def decals(s,far=95):
        g=s.g;P,U,C=[],[],[]
        for x,y,z,r,a,k in s.M.patch:
            if not s.sees((x,y,z),r*1.4) or np.hypot(x-s.eye[0],z-s.eye[2])>far:continue
            c,q=np.cos(a)*r,np.sin(a)*r;P+=[(x-c+q*.8,y+.012,z-q-c*.8),(x+c+q*.8,y+.012,z+q-c*.8),(x-c-q*.8,y+.012,z-q+c*.8),(x+c-q*.8,y+.012,z+q+c*.8)];U+=[(0,0),(1,0),(0,1),(1,1)];C+=[(176,242,92,82) if k else (36,130,58,92)]*4
        W=s.W
        for x,y,z,rx,rz in W.shadows:
            if not s.sees((x,y,z),rx*1.4) or np.hypot(x-s.eye[0],z-s.eye[2])>far*1.3:continue
            yy=y if y!=.02 else .02;P+=[(x-rx*1.15,yy,z-rz*1.15),(x+rx*1.15,yy,z-rz*1.15),(x-rx*1.15,yy,z+rz*1.15),(x+rx*1.15,yy,z+rz*1.15)];U+=[(0,0),(1,0),(0,1),(1,1)];C+=[(28,44,92,105)]*4
        if P:n=len(P)//4;T=(np.arange(n)[:,None,None]*4+np.array([[0,1,2],[1,3,2]])).reshape(-1,3);g.draw(s.MV,P,T,C_TEX,uv=[U],col=[np.array(C,np.uint8)],tex=[s.T['blob']],wrap=['clamp'],cull='none',blend='alpha',aref=20,zwrite=False,zoffset=-250,fog=FOG,name='flat shadows and patches')
    def meadow(s,t,bend=None,far=30,avoid=(),most=1500,extra=None,fextra=None):
        """avoid: (x0,z0,x1,z1,r) strips that stay clear of grass (before the lens, under the hero)"""
        M=s.M
        def pick(A,far,most):
            d=np.hypot(A[:,0]-s.eye[0],A[:,2]-s.eye[2]);k=(d<far)&s.sees(A[:,:3]+[0,.2,0],.6)
            for x0,z0,x1,z1,r in avoid:
                v=np.array([x1-x0,z1-z0]);L=max(v@v,1e-6);u=np.clip(((A[:,0]-x0)*v[0]+(A[:,2]-z0)*v[1])/L,0,1);k&=np.hypot(A[:,0]-x0-v[0]*u,A[:,2]-z0-v[1]*u)>r
            i=np.where(k)[0]
            if len(i)>most:i=i[np.argsort(d[i])[:most]]
            return A[i]
        A=pick(M.tuft,far,most);T=A if extra is None else np.concatenate([A,extra]);s.ntuft=len(T)
        if len(T):P,U,Tr=M.blades(T,t,bend,far,s.eye);n=len(P);s.g.draw(s.MV,P,Tr,C_TEX,uv=[U],col=[np.full((n,4),255,np.uint8)],tex=[s.T['blade']],wrap=['clamp'],cull='none',fog=FOG,name='grass')
        F=pick(M.flow,far*1.25,320);F=F if fextra is None else np.concatenate([F,fextra]);s.nflow=len(F)
        if len(F):
            P,Tr,H,U,Ht=M.flowers(F,t,s.eye);s.g.draw(s.MV,P,Tr,C_COL,col=[np.tile(np.array((58,142,56,255),np.uint8),(len(P),1))],cull='none',fog=FOG,name='stems');s.g.draw(s.MV,H,Ht,C_TEX,uv=[U],col=[np.full((len(H),4),255,np.uint8)],tex=[s.T['flower']],wrap=['clamp'],cull='none',aref=110,fog=FOG,name='flowers')
    # ---------------- the hero ----------------
    def hero_shadow_make(s,P,L,c,r=1.1):
        """his outline seen from the lamp, drawn black on white first, copied small, laid on the ground later"""
        g=s.g;c=np.array(c,float);L=norm(L);R=norm(np.cross((0,1,0),L));U=np.cross(L,R);m=np.zeros((4,4));m[0,:3]=R/(r*4/3);m[1,:3]=U/r;m[2,:3]=-L/20;m[:3,3]=-m[:3,:3]@(c+np.array([0,.65,0]));m[2,3]+=.5;m[3,3]=1;g.begin((255,255,255));n=len(P);g.draw(m,P,s.pd.D['tri'],C_COL,col=[np.tile(np.array((0,0,0,255),np.uint8),(n,1))],cull='none',name='hero for his shadow');a=g.copy('color','sh0');s.shm=m;s.sh=g.shrink(a,'sh1');s.shc=c;s.pre=g.stats()['tris']
    def hero_shadow_lay(s,y=.03,strength=(150,158,196)):
        c=s.shc;q=1.9;P=np.array([(c[0]-q,y,c[2]-q),(c[0]+q,y,c[2]-q),(c[0]-q,y,c[2]+q),(c[0]+q,y,c[2]+q)]);h=np.c_[P,np.ones(4)]@s.shm.T;U=np.stack([h[:,0]*.5+.5,.5-h[:,1]*.5],1);ch=Chain().step(c=('konst','half','tex','zero'),tex=0,coord=0,k=(0,0,0),cop=dict(clamp=0)) if 0 else Chain().step(c=('zero','zero','zero','tex'),tex=0,coord=0,cop=dict(bias=-.5,scale=4)).step(c=('r0','r1','prev','zero'));s.g.draw(s.MV,P,[(0,1,2),(1,3,2)],ch,uv=[U],tex=[s.sh],wrap=['clamp'],regs=dict(r0=strength,r1=(255,255,255)),cull='none',blend='mul',zwrite=False,zoffset=-280,name='hero shadow')
    def hero(s,PNI,Mh,light,eyes='open',brows='calm',mouth='smile',ink=True,colour=True,shade=(188,158,202),lit=(255,255,255),inkscale=1.,face=True,clip=None,inkclip=None,inkcol=None,inkshift=None):
        g=s.g;D=s.pd.D;P,N,I=PNI;c=g.light(N,norm(light),(1,1,1),signed=True);h5=lambda v:np.stack([v,np.full(len(v),.5)],1);rs=h5(c[:,0]/255.);regs=dict(r0=shade,r1=lit);W=np.full((len(P),4),255,np.uint8);hc=lambda Q,h:h5(np.clip(.53+(h-Q[:,1])*2.,0,1))
        if colour:
            for k,X in enumerate((s.pd.A,s.pd.B)):
                if clip is None:g.draw(s.MV,P,s.pd.t[k],C_TOON,uv=[s.pd.uv[k],rs],col=[W],tex=[X,s.T['ramp']],wrap=['clamp','clamp'],regs=regs,name='hero')
                else:g.draw(s.MV,P,s.pd.t[k],C_CUT,uv=[s.pd.uv[k],rs,hc(P,clip)],col=[W],tex=[X,s.T['ramp']],wrap=['clamp','clamp'],regs=regs,aref=128,name='hero')
        if ink:
            d=np.linalg.norm(P-s.eye,axis=1)*s.fov/36;w=D['inkw']*np.clip(d*.42,.62,4.)*inkscale;Q=P+I*w[:,None]
            if inkshift is not None:Q=Q+inkshift
            C=[np.tile(np.array((inkcol or (26,16,16))+(255,),np.uint8),(len(P),1))];zo=int(1200*min(1,2.4/max(np.median(d),.5)))
            if inkclip is None:g.draw(s.MV,Q,D['tri'],C_INK,col=C,cull='front',zoffset=zo,name='hero ink')
            else:g.draw(s.MV,Q,D['tri'],C_CUTINK,uv=[hc(P,inkclip)],col=C,tex=[s.T['ramp']],wrap=['clamp'],cull='front',aref=128,zoffset=zo,name='hero ink')
        if face and colour:
            for n,X in(('eyes',s.pd.eyes[eyes]),('brows',s.pd.brows[brows]),('mouths',s.pd.mouths[mouth])):
                p=D['face_%s_pos'%n]@Mh[:,:3].T+Mh[:,3];nn=D['face_%s_nrm'%n]@Mh[:,:3].T;c=g.light(nn,norm(light),(1,1,1),signed=True);rg=dict(regs)
                if n=='eyes':rg['r0']=(216,204,228)
                uv=[D['face_%s_uv'%n],h5(c[:,0]/255.)]+([hc(p,clip)] if clip is not None else [])
                g.draw(s.MV,p,D['face_%s_tri'%n],C_FACE if clip is None else C_CUTFACE,uv=uv,tex=[X,s.T['ramp']],wrap=['clamp','clamp'],regs=rg,blend='alpha',aref=8,zwrite=False,zoffset=-int(900*min(1,2.4/max(np.linalg.norm(p.mean(0)-s.eye)*s.fov/36,.5))),name='face')
    def hero95(s,M,above=None,ambient=1.):
        """the PlayStation Pip of the neighbour, on this machine: one bone a corner, colours painted on the corners, hard dots. above: only what is higher than this"""
        if not hasattr(s,'p95'):d=np.load(HERE+'/../shared/data/pip95.npz');s.p95={k:d[k] for k in d};s.p95t=Texture(s.p95['tex'],'rgb5a3',False,'PlayStation Pip')
        D=s.p95;B=M[D['bone']];P=np.einsum('nij,nj->ni',B[:,:,:3],D['pos'].astype(float))+B[:,:,3];P=np.round(P*256)/256;C=np.concatenate([np.clip(D['col'].astype(float)*ambient,0,255),np.full((len(P),1),255)],1).astype(np.uint8);h=np.full(len(P),1.) if above is None else np.clip(.53+(P[:,1]-above)*2.,0,1);s.g.draw(s.MV,P,D['tri'],C_PS,uv=[D['uv'],np.stack([h,np.full(len(P),.5)],1)],col=[C],tex=[s.p95t,s.T['ramp']],wrap=['clamp','clamp'],filt=[0,1],cull='none',aref=100,name='hero of 1995')
    def ring(s,c,y,r,strength=1.,t=0.):
        """a glowing hoop: a flat band of light, added on"""
        n=28;P,U,C,T=[],[],[],[];a=int(255*strength)
        for k,(r0,y0,r1,y1,col) in enumerate(((r*.86,0,r*1.22,0,(255,236,170,int(a*.75))),)):
            b=len(P)
            for i in range(n+1):
                q=i/n*2*np.pi
                for rr,yy,v in((r0,y0,.0),((r0+r1)/2,(y0+y1)/2 if k==0 else y0+.05,.5),(r1,y1,1.)):P.append((c[0]+np.cos(q)*rr,y+yy,c[2]+np.sin(q)*rr));U.append((v,.5));C.append(col)
            for i in range(n):
                for j in(0,1):e=b+i*3+j;T+=[(e,e+1,e+3),(e+1,e+4,e+3)]
        s.g.draw(s.MV,P,T,C_GLOW,uv=[U],col=[np.array(C,np.uint8)],tex=[s.T['glow']],wrap=['clamp'],cull='none',blend='add',aref=0,zwrite=False,name='hoop')
    def star(s,p,size,t,behind=True):
        """the travelling lamp: a small drawn sun with turning rays, and its glow"""
        p=np.array(p,float);W=lambda n,c:np.tile(np.array(c,np.uint8),(n,1))
        q=size*4.2;P=[p-s.right*q-s.up*q,p+s.right*q-s.up*q,p-s.right*q+s.up*q,p+s.right*q+s.up*q];s.g.draw(s.MV,P,[(0,1,2),(1,3,2)],C_GLOW,uv=[[(0,1),(1,1),(0,0),(1,0)]],col=[W(4,(255,224,130,170))],tex=[s.T['glow']],wrap=['clamp'],cull='none',blend='add',aref=0,zwrite=False,name='lamp glow')
        for n,r0,r1,w,rot,col in((9,1.05,1.85,.16,t*1.3,(255,196,60,255)),(9,1.05,1.6,.15,-t*1.1+.35,(255,226,100,255))):
            P,T=[],[]
            for k in range(n):a=k/n*2*np.pi+rot;f=lambda a,r:p+(s.right*np.cos(a)+s.up*np.sin(a))*r*size;b=len(P);P+=[f(a-w,r0),f(a+w,r0),f(a,r1)];T.append((b,b+1,b+2))
            s.g.draw(s.MV,P,T,C_COL,col=[W(len(P),col)],cull='none',name='lamp')
        for r,col,zo in((1.05,(255,186,50,255),-40),(.92,(255,250,214,255),-80)):P=[p]+[p+(s.right*np.cos(a)+s.up*np.sin(a))*r*size for a in np.linspace(0,2*np.pi,20,endpoint=False)];s.g.draw(s.MV,P,[(0,i+1,(i+1)%20+1) for i in range(20)],C_COL,col=[W(21,col)],cull='none',zoffset=zo,name='lamp')
    # ---------------- when the picture is drawn ----------------
    I4=np.eye(4)
    def full(s,chain,tex,uvs,blend,regs=None,name='',konst=None):
        P=np.array([(-1,1,.5),(1,1,.5),(-1,-1,.5),(1,-1,.5)]);U=np.array([(0,0),(1,0),(0,1),(1,1)],float);s.g.draw(s.I4,P,[(0,1,2),(1,3,2)],chain,uv=[U+np.array(o) for o in uvs],tex=tex,wrap=['clamp']*len(tex),filt=[1]*(len(tex)-1)+[0] if name=='soft distance' else None,cull='none',ztest=False,zwrite=False,blend=blend,regs=regs,name=name,konst=konst)
    def soften(s,start=34.,full=110.,most=1.,spread=1.7):
        """the soft distance: picture and depth list are copied at half size; the small picture, read at four shifted places, is laid back, the more the farther a dot is"""
        g=s.g;C=g.copy('color','c0');Zt=g.copy('z','z0');near=s.near;k16=65535.;low=lambda d:k16*(1-near/d)-65280.;a,b=low(start),low(full);sc=min(4.,255./max(1.,b-a));A0=a
        # the same chain of steps as in The Wind Waker's drawDepth(): is the upper half of the depth 255? then (lower half - start) * steepness is how much of the small picture is laid over
        q=spread/320;off=[(-q,-q*.6),(q,-q*.6),(-q*.6,q),(q*.8,q)];ch=Chain();m=int(round(255*min(1,sc*most/4.)))
        ch.step(c=('zero','zero','zero','zero'),a=('konst','tex','konst','zero'),tex=1,coord=0,swap=1,aop=dict(eq=1)).step(c=('zero','zero','zero','zero'),a=('zero','prev','tex','r0'),tex=1,coord=0).step(c=('zero','zero','zero','zero'),a=('zero','prev','konst','zero'),k=(0,0,0,m),aop=dict(scale=4))
        for i in range(4):ch.step(c=('zero','tex','konst','prev' if i else 'zero'),a=('zero','zero','zero','prev'),tex=0,coord=i+1,k=(64,64,64,255))
        s.full(ch,[C,Zt],[(0,0)]+off,'alpha',regs=dict(r0=(0,0,0,-int(round(A0)))),name='soft distance')
    def glow(s,th=196,amount=.20,tint=(255,244,226)):
        """the glow: a small copy, minus a threshold, read at eight shifted places and added"""
        g=s.g;C=g.copy('color','c1');a=g.shrink(C,'g1');b=g.shrink(a,'g2');r=2.3/80;P=[(np.cos(k/4*2*np.pi+.4)*r,np.sin(k/4*2*np.pi+.4)*r*4/3) for k in range(4)]+[(np.cos(k/3*2*np.pi)*r*.45,np.sin(k/3*2*np.pi)*r*.6) for k in range(3)];ch=Chain()
        for i in range(7):ch.step(c=('zero','tex','konst','prev' if i else 'zero'),tex=0,coord=i,k=(36,36,36))
        ch.step(c=('konst','zero','zero','prev'),k=(th,th,th),cop=dict(sub=1,scale=1)).step(c=('zero','prev','konst','zero'),k=tuple(int(v*min(1,amount)) for v in tint),a=('zero','zero','zero','konst'),cop=dict(scale=4))
        s.full(ch,[b],P,'add',name='glow')
    def finish(s):return s.g.display(True,True)
