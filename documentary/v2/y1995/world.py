"""The valley of Region 2 again, for a machine that can draw 3,000 triangles: same places, bigger triangles, light painted onto the corners.
   build(T) -> list of parts; everything here happens in the studio, long before the console starts."""
import json, math, os, numpy as np, hashlib, pickle
import psx
H=os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(H+'/data/valley.json'):                                   # the layout is taken out of the game once
    import subprocess; subprocess.check_call(['node',H+'/export.js'],env=dict(os.environ,NODE_PATH=os.environ.get('NODE_PATH') or subprocess.check_output(['npm','root','-g'],text=True).strip()))
D=json.load(open(H+'/data/valley.json')); N=40; X0,Z0,CS=D['X0'],D['Z0'],D['cs']; F0,WL=D['F'],D['WL']; TT=np.array(D['TT']); VX=np.array(D['VX']); VZ=np.array(D['VZ'])
HV={int(k):np.array([np.nan if x is None else x for x in v],float).reshape(N+1,N+1) for k,v in D['hv'].items()}
CLIFF,FLOOR,WATER,PORCH,RAMP,PASS,LEDGE,LOOK,CAVE,ALC,CRAG,ISLE,CHAN,UP=range(14)
SUN=np.array([-.74,.45,.50]); SUN/=np.linalg.norm(SUN); SUNC=np.array([.92,.68,.32]); SKYC=np.array([.40,.46,.72]); LIGHTS=[dict(l,p=np.array([l['x'],l['y'],l['z']]),c=np.array(l['c'])) for l in D['lights']]
HAZE=np.array([206,196,206.])
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def h2(i,j): s=math.sin(i*91.7+j*47.3)*43758.5453; return s-math.floor(s)
def noise(x,z):
    i,j=math.floor(x),math.floor(z); f,g=smooth(x-i),smooth(z-j); return (h2(i,j)*(1-f)+h2(i+1,j)*f)*(1-g)+(h2(i,j+1)*(1-f)+h2(i+1,j+1)*f)*g
class Part:
    """polygons with their light still as numbers. P: corners, uv in dots, picture, colour (light x paint), sorting class, options"""
    def __init__(s): s.p=[]
    def add(s,pts,uv,tex,col,cls=0,sub=0,fl=0,n=None,tag=''): s.p.append(dict(pts=np.array(pts,float),uv=None if uv is None else np.array(uv,float),tex=tex,col=np.array(col,float) if col is not None else None,cls=cls,sub=sub,fl=fl,n=n,tag=tag))
# ------------------------------------------------------------------ what the ground is made of
def top(t,i,j):
    if t==WATER: return WL
    if t in(ALC,CHAN): return 5.28
    if t==CAVE: return HV[CLIFF][j,i]
    return HV[t][j,i]
def kind(i,j): return CLIFF if i<0 or j<0 or i>=N or j>=N else int(TT[j,i])
KEY={CLIFF:'grass',FLOOR:'grass',PORCH:'grass',RAMP:'dirt',PASS:'dirt',LEDGE:'grass',LOOK:'grass',CRAG:'grass',ISLE:'grass',UP:'grass',CAVE:'grass',ALC:'water',CHAN:'water',WATER:'water'}
SIZE=dict(grass=7.5,dirt=6.,water=5.,cliff=10.,lip=10.,bank=5.,cave=6.4,stone=4.,stonetop=4.,planks=3.2,rock=3.,bark=1.6,roof=2.)
TILE=dict(grass=128,dirt=128,cliff=128,lip=128,cave=128,planks=128)
def dots(k,s=None): return TILE.get(k,64)/(s or SIZE[k])                       # dots of picture to a unit of ground
def same(a,b):
    """grounds that share one unbroken surface"""
    return a==b or {a,b}<={CLIFF,CAVE}
class Light:
    """sun with a soft edge, the blue sky, light thrown back by the ground, torches and crystals"""
    def __init__(s,tris,alb,seed=3):
        s.v=np.array(tris,float).reshape(-1,3); s.wake(); s.alb=np.array(alb); r=np.random.RandomState(seed)
        a=r.normal(size=(24,3)); s.sd=SUN+a*.030; s.sd/=np.linalg.norm(s.sd,axis=1,keepdims=True)
        k=np.arange(96)+.5; ph=k*2.399963; z=1-2*k/96; q=np.sqrt(1-z*z); s.hd=np.stack([q*np.cos(ph),z,q*np.sin(ph)],1)
        T=s.v.reshape(-1,3,3); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s.fn=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); s.fl=None
        c=T.mean(1); s.fl=np.zeros((len(T),3)); s.fl=np.array([s.at(p+m*.05,m,ins=0) for p,m in zip(c,s.fn)])
    def wake(s): s.ix=np.arange(len(s.v)).reshape(-1,3); s.R=psx.Rays(s.v,s.ix); return s
    def sun(s,p,n=None):
        t,_,_=s.R(p,s.sd,.02,90); return float((t<0).mean())
    def at(s,p,n,ins=0.,two=False,ptk=1.):
        p=np.array(p,float); n=np.array(n,float); n=n if n@n>.5 else np.array([0,1.,0]); nd=abs(n@SUN) if two else max(0.,n@SUN); L=np.zeros(3)
        if nd>0 and ins<1: L+=SUNC*min(1.,nd*1.35+.12)*s.sun(p)*(1-ins)
        w=s.hd@n; w=np.where(w>0,w,0) if not two else np.ones(len(w)); t,q,_=s.R(p,s.hd,.02,30); miss=t<0; up=.62+.38*s.hd[:,1]
        sky=(w*miss*up).sum()/w.sum(); L+=SKYC*sky*1.18*(1-ins)
        if s.fl is not None and not ins:
            h=~miss; L+=((s.alb[q[h]]*s.fl[q[h]])*(w[h]*(1.-.25*np.clip(t[h]/30,0,1)))[:,None]).sum(0)/w.sum()*.85
        L+=np.array([.15,.165,.22])*(1-ins)
        return L+s.lamps(p,None if two else n)*ptk
    def lamps(s,p,n,ls=None):
        L=np.zeros(3)
        for l in(ls or LIGHTS):
            d=l['p']-p; r=np.linalg.norm(d)
            if r>l['r']*3: continue
            nl=.8 if n is None else max(0.,float(n@d)/max(r,1e-6))*.8+.2; c=1-r/(l['r']*3); L+=l['c']*nl*c*c/(1+r*r/(l['r']**2)*1.4)
        return L
def rgb(L,tint=(1,1,1)): return np.clip(128*np.asarray(L)*np.asarray(tint),0,255)
# ------------------------------------------------------------------ boxes, posts, stones: things that stand in the valley
def box(P,x0,x1,z0,z1,tp,bt,key,s=None,topkey=None,sides='nsew',topface=True,sub=1,cls=0,tag='',tint=(1,1,1)):
    xa,xb=min(x0,x1),max(x0,x1); za,zb=max(z0,z1),min(z0,z1); q=dots(key,s)
    def side(a,b,n):                                                            # a to b: left to right seen from outside
        L=math.hypot(b[0]-a[0],b[1]-a[1]); u=(a[0]+a[1])*0
        P.add([(a[0],tp,a[1]),(b[0],tp,b[1]),(a[0],bt,a[1]),(b[0],bt,b[1])][0:4],[(u,-tp*q),(u+L*q,-tp*q),(u,-bt*q),(u+L*q,-bt*q)],key,None,cls,sub,0,n,tag); P.p[-1]['tint']=tint
    if 's' in sides: side((xa,za),(xb,za),(0,0,1))
    if 'e' in sides: side((xb,za),(xb,zb),(1,0,0))
    if 'n' in sides: side((xb,zb),(xa,zb),(0,0,-1))
    if 'w' in sides: side((xa,zb),(xa,za),(-1,0,0))
    if topface: k=topkey or key; q=dots(k) if topkey else q; P.add([(xa,tp,zb),(xb,tp,zb),(xa,tp,za),(xb,tp,za)],[(xa*q,zb*q),(xb*q,zb*q),(xa*q,za*q),(xb*q,za*q)],k,None,cls,sub,0,(0,1,0),tag); P.p[-1]['tint']=tint
def orient(P0,n): a,b,c=P0[0],P0[1],P0[2]; return np.dot(np.cross(b-a,c-a),n)
def prism(P,x,z,r,tp,bt,n,key,topkey=None,rot=0.,taper=1.,tag='',tint=(1,1,1)):
    A=[rot+k/n*2*math.pi for k in range(n)]; q=dots(key); q2=dots(topkey or key)
    for k in range(n):
        a,b=A[k],A[(k+1)%n]; pa=(x+math.sin(a)*r,z+math.cos(a)*r); pb=(x+math.sin(b)*r,z+math.cos(b)*r); qa=(x+math.sin(a)*r*taper,z+math.cos(a)*r*taper); qb=(x+math.sin(b)*r*taper,z+math.cos(b)*r*taper); m=(a+b)/2 if b>a else (a+b)/2+math.pi; L=2*r*math.sin(math.pi/n); u=k*L*q
        P.add([(pa[0],tp,pa[1]),(pb[0],tp,pb[1]),(qa[0],bt,qa[1]),(qb[0],bt,qb[1])],[(u,-tp*q),(u+L*q,-tp*q),(u,-bt*q),(u+L*q,-bt*q)],key,None,0,1,0,(math.sin(m),0,math.cos(m)),tag); P.p[-1]['tint']=tint
    R=[(x+math.sin(a)*r,tp,z+math.cos(a)*r) for a in A]; a,b=0,n-1; k=0                         # lid
    while b-a>1:
        t=(a,a+1,b) if k%2==0 else (a,b-1,b); a,b=(a+1,b) if k%2==0 else (a,b-1); k+=1; w=[R[i] for i in t]; P.add(w,[(p[0]*q2,p[2]*q2) for p in w],topkey or key,None,0,1,0,(0,1,0),tag); P.p[-1]['tint']=tint
def stone(P,x,y,z,sx,sy,sz,seed,key='rock',tint=(1,1,1)):
    r=np.random.RandomState(seed); n=5; a0=r.rand()*6; lo=[];md=[]
    for k in range(n): a=a0+k/n*2*math.pi+r.uniform(-.2,.2); lo.append((x+math.sin(a)*sx*1.02,y-.35*sy,z+math.cos(a)*sz*1.02)); b=a+.5; w=r.uniform(.72,.9); md.append((x+math.sin(b)*sx*w,y+sy*r.uniform(.55,.8),z+math.cos(b)*sz*w))
    tp=(x+r.uniform(-.15,.15)*sx,y+sy*1.12,z+r.uniform(-.15,.15)*sz); c=np.array((x,y+sy*.2,z)); q=dots(key)
    def f(*w): w=[np.array(p) for p in w]; m=np.cross(w[1]-w[0],w[2]-w[0]); w=[w[0],w[2],w[1]] if m@(sum(w)/3-c)<0 else w; m=np.cross(w[1]-w[0],w[2]-w[0]); m/=np.linalg.norm(m); P.add(w,[((p[0]+p[2]*.7)*q,(-p[1]+p[2]*.4)*q) for p in w],key,None,0,1,0,m,'stone'); P.p[-1]['tint']=tint; P.p[-1]['smooth']=(np.array((x,y,z)),(sx,sy,sz))
    for k in range(n): f(lo[k],lo[(k+1)%n],md[k]); f(lo[(k+1)%n],md[(k+1)%n],md[k]); f(md[k],md[(k+1)%n],tp)
# ------------------------------------------------------------------ the valley's own surface
def triangulate(P2,keep):
    """cuts a flat many-cornered block into triangles with the shortest inner lines; corners on a straight side are allowed"""
    n=len(P2); 
    if n==3: return [(0,1,2)]
    area=lambda a,b,c: (P2[b][0]-P2[a][0])*(P2[c][1]-P2[a][1])-(P2[c][0]-P2[a][0])*(P2[b][1]-P2[a][1]); d=lambda a,b: math.hypot(P2[a][0]-P2[b][0],P2[a][1]-P2[b][1]); C={};S={}
    for l in range(2,n):
        for a in range(n-l):
            b=a+l; best=1e18
            for k in range(a+1,b):
                A=abs(area(a,k,b)); 
                if A<1e-3: continue
                e=(C[(a,k)] if k-a>1 else 0)+(C[(k,b)] if b-k>1 else 0)+(d(a,k)+d(k,b)+d(a,b))**2/A
                if e<best: best=e;S[(a,b)]=k
            C[(a,b)]=best
    o=[]; st=[(0,n-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        k=S[(a,b)]; o.append((a,k,b)); st+=[(a,k),(k,b)]
    return o
def valley(tol=16.):
    """returns parts, each a Part with its light baked"""
    keyf=hashlib.md5((open(__file__).read()+str(tol)).encode()).hexdigest()[:12]; cf=f'{H}/build/valley-{keyf}.pkl'
    if os.path.exists(cf): return pickle.load(open(cf,'rb'))
    PR=Part(); make_things(PR)
    # ---- first pass: every small square and wall as blockers for the light
    blk=[];alb=[]; AL=dict(grass=(.30,.42,.12),dirt=(.62,.42,.24),water=(.16,.42,.46),cliff=(.46,.34,.26),lip=(.4,.38,.2),bank=(.5,.4,.2),stone=(.62,.62,.62),stonetop=(.6,.6,.58),planks=(.5,.28,.14),rock=(.5,.48,.5),bark=(.4,.22,.12),roof=(.6,.2,.14),cave=(.5,.46,.52))
    nd=lambda i,j,y:(VX[j,i],y,VZ[j,i])
    for j in range(N):
        for i in range(N):
            t=kind(i,j); a,b,c,d=nd(i,j,top(t,i,j)),nd(i+1,j,top(t,i+1,j)),nd(i,j+1,top(t,i,j+1)),nd(i+1,j+1,top(t,i+1,j+1)); blk+=[(a,b,c),(b,d,c)]; alb+=[AL[KEY[t]]]*2
            for (i2,j2,p,q) in((i+1,j,(i+1,j),(i+1,j+1)),(i,j+1,(i,j+1),(i+1,j+1))):
                if i2>=N or j2>=N: continue
                u=kind(i2,j2)
                if same(u,t): continue
                A,B,C,D_=nd(*p,top(t,*p)),nd(*q,top(t,*q)),nd(*p,top(u,*p)),nd(*q,top(u,*q)); k='bank' if WATER in(u,t) and max(top(u,*p),top(t,*p))<F0+.8 else 'cliff'
                if abs(A[1]-C[1])+abs(B[1]-D_[1])<.02: continue
                n=np.cross(np.array(B)-A,np.array(C)-A); ec=np.array([(VX[j2,i2]+VX[j2+1,i2+1])/2,0,(VZ[j2,i2]+VZ[j2+1,i2+1])/2]); low=ec if top(u,*p)+top(u,*q)<top(t,*p)+top(t,*q) else np.array([(VX[j,i]+VX[j+1,i+1])/2,0,(VZ[j,i]+VZ[j+1,i+1])/2])
                s=(n@(low-np.array([A[0],0,A[2]])))<0; f=[(A,B,C),(B,D_,C)]; f=[(a_,c_,b_) for a_,b_,c_ in f] if s else f; blk+=f; alb+=[AL[k]]*2
    for a,b,c,d,ys in(((-22.5,-61),(22.5,-61),(-22.5,-20),(22.5,-20),0.),): blk+=[((a[0],0,a[1]),(b[0],0,b[1]),(c[0],0,c[1])),((b[0],0,b[1]),(d[0],0,d[1]),(c[0],0,c[1]))]; alb+=[AL['grass']]*2
    # the land west of the valley goes on at cliff height
    for z in range(-61,-161,-20): blk+=[((-50,7.5,z),(-50,7.5,z-20),(-110,14,z)),((-50,7.5,z-20),(-110,14,z-20),(-110,14,z))]; alb+=[AL['grass']]*2
    for q in PR.p:
        w=q['pts']; T=[(w[0],w[2],w[1])] if len(w)==3 else [(w[0],w[1],w[2]),(w[1],w[3],w[2])]
        for t in T: t=np.array(t); m=np.cross(t[1]-t[0],t[2]-t[0]); t=t if m@np.array(q['n'])>0 else t[[0,2,1]]; blk.append(t); alb.append(AL[q['tex']])
    L=Light(np.array([np.array(t) for t in blk]),alb)
    # ---- light on every grid corner, once for each kind of ground that meets there
    tint=lambda t,x,z:(lambda n:np.array([.80+.42*n,.90+.20*n,1.02-.34*n]) if KEY[t]=='grass' else np.array([.98+.12*(n-.5)]*3))(noise(x/9+3,z/9))
    gc={}
    def ground(t,i,j):
        k=(t if t!=CAVE else CLIFF,i,j)
        if k in gc: return gc[k]
        cs=[((VX[b,a]+VX[b+1,a+1]+VX[b+1,a]+VX[b,a+1])/4,(VZ[b,a]+VZ[b+1,a+1]+VZ[b+1,a]+VZ[b,a+1])/4) for a,b in((i-1,j-1),(i,j-1),(i-1,j),(i,j)) if 0<=a<N and 0<=b<N and same(kind(a,b),t)]
        x,z=VX[j,i],VZ[j,i]; cx,cz=np.mean([c[0] for c in cs]),np.mean([c[1] for c in cs]); x1,z1=x+(cx-x)*.22,z+(cz-z)*.22; y=top(t,i,j); n={RAMP:(0,.93,.37),PASS:(0,.95,.31)}.get(t,(0,1,0)); n=np.array(n)/np.linalg.norm(n)
        l=L.at((x1,y+.08,z1),n); 
        if t in(WATER,CHAN,ALC):
            shore=any(kind(a,b) not in(WATER,CHAN,ALC) for a,b in((i-1,j-1),(i,j-1),(i-1,j),(i,j))); foot=math.hypot(x+17.5,z+150.2)<3.6; sv=L.sun((x1,y+.1,z1)); m=noise(x/6,z/6); base=np.array([1.35,1.42,1.36]) if shore or foot else np.array([.72+.16*m,.86+.10*m,.98]); c=base*(np.array([.66,.76,1.0])*(1-sv)+np.array([1.10,1.04,.96])*sv); gc[k]=(rgb(c),sv,shore)
        else:
            c=l*tint(t,x,z)
            if t==PORCH: pass
            if t in(FLOOR,ISLE,UP) and any(kind(a,b)==WATER for a,b in((i-1,j-1),(i,j-1),(i-1,j),(i,j))): c=c*np.array([1.12,1.0,.72])
            gc[k]=(rgb(c),0,False)
        return gc[k]
    # ---- blocks of one kind of ground, joined where light and height run straight
    leaf={}; lv=np.zeros((N,N),int); why={}
    for size in(4,2,1):
        for j in range(0,N,size):
            for i in range(0,N,size):
                if lv[j,i]: continue
                ks={kind(a,b) for a in range(i,i+size) for b in range(j,j+size)}
                if size>1:
                    if len(ks)>1 or any(lv[b,a] for a in range(i,i+size) for b in range(j,j+size)): continue
                    t=ks.pop(); 
                    if size==4 and t not in(FLOOR,CLIFF,CRAG,PORCH,WATER): continue
                    ok=True; c0=[ground(t,a,b)[0] for a,b in((i,j),(i+size,j),(i,j+size),(i+size,j+size))]; y0=[top(t,a,b) for a,b in((i,j),(i+size,j),(i,j+size),(i+size,j+size))]; hi_=t in(CLIFF,CRAG)
                    for b in range(size+1):
                        for a in range(size+1):
                            u,v=a/size,b/size; w=((1-u)*(1-v),u*(1-v),(1-u)*v,u*v); 
                            if abs(sum(q*y for q,y in zip(w,y0))-top(t,i+a,j+b))>(1.1 if hi_ else .2): why['h']=why.get('h',0)+1; ok=False
                            if np.abs(sum(q*c for q,c in zip(w,c0))-ground(t,i+a,j+b)[0]).max()>(40 if t==WATER else 40 if hi_ else tol)*(1 if size==2 else .9): why['c']=why.get('c',0)+1; ok=False
                            # a straight side only where the grid itself is straight enough
                            px=sum(q*VX[jj,ii] for q,(ii,jj) in zip(w,((i,j),(i+size,j),(i,j+size),(i+size,j+size)))); pz=sum(q*VZ[jj,ii] for q,(ii,jj) in zip(w,((i,j),(i+size,j),(i,j+size),(i+size,j+size))))
                            border=a in(0,size) or b in(0,size)
                            if border and math.hypot(px-VX[j+b,i+a],pz-VZ[j+b,i+a])>.8: why['shape']=why.get('shape',0)+1; ok=False
                    if not ok: continue
                else: t=ks.pop()
                lv[j:j+size,i:i+size]=size; leaf[(i,j)]=(size,t)
    used=np.zeros((N+1,N+1),bool)
    for (i,j),(s,t) in leaf.items(): used[j,i]=used[j,i+s]=used[j+s,i]=used[j+s,i+s]=True
    P=Part(); PW=Part()                                                        # land and water
    for (i,j),(s,t) in leaf.items():
        if t in(ALC,): continue
        ring=[(i+a,j) for a in range(s)]+[(i+s,j+a) for a in range(s)]+[(i+s-a,j+s) for a in range(s)]+[(i,j+s-a) for a in range(s)]; ring=[q for q in ring if used[q[1],q[0]]]
        pts=[(VX[b,a],top(t,a,b),VZ[b,a]) for a,b in ring]; col=[ground(t,a,b) for a,b in ring]; k=KEY[t]; q=dots(k); uv=[(p[0]*q,p[2]*q) for p in pts]; dst=PW if k=='water' else P; c=120 if k!='water' else 440
        def put(ix):
            dst.add([pts[a] for a in ix],[uv[a] for a in ix],k,[col[a][0] for a in ix],c,3,0,(0,1,0),'water' if k=='water' else 'ground')
            if k=='water': dst.p[-1]['sv']=[0 if col[a][2] else col[a][1] for a in ix]
        if len(ring)==4: put([0,1,3,2])
        else:
            for a,b,c_ in triangulate([(p[0],p[2]) for p in pts],None): put([a,b,c_])
    # ---- walls between grounds of different height
    segs=[]
    for hor in(0,1):
        for l in range(N+1):
            m=0
            while m<N:
                g=lambda m:((m,l),(m+1,l)) if hor else ((l,m),(l,m+1)); sides=lambda m:((kind(m,l-1),kind(m,l)) if hor else (kind(l-1,m),kind(l,m))); s0=sides(m); a=m; m+=1
                while m<N and not used[(l if hor else m),(m if hor else l)]: m+=1
                if l in(0,N): continue
                if same(*s0) or {s0[0],s0[1]}<={WATER} : continue
                p,q=((a,l),(m,l)) if hor else ((l,a),(l,m)); segs.append((p,q,s0,hor,l,a))
    # direction in which a cliff corner may bulge
    vn={}; sig={}
    def walln(p,q,lowside): 
        dx,dz=VX[q[1],q[0]]-VX[p[1],p[0]],VZ[q[1],q[0]]-VZ[p[1],p[0]]; n=np.array([-dz,0,dx]); n/=np.linalg.norm(n); return n*(1 if n@lowside>0 else -1)
    W=[]
    for p,q,(A,B),hor,l,a in segs:
        ha=top(A,*p)+top(A,*q); hb=top(B,*p)+top(B,*q)
        if abs(ha-hb)<.08: continue
        hiK,loK=(A,B) if ha>hb else (B,A); sg=1 if ha>hb else -1                     # +: the low side has the larger index
        low=np.array([0,0,-1.]) if hor else np.array([1.,0,0]); low=low*sg; n=walln(p,q,low); W.append((p,q,hiK,loK,n))
        for c in(p,q):
            if abs(ha-hb)>5: vn.setdefault(c,[]).append(n); sig.setdefault(c,set()).add((round(top(hiK,*c),1),round(top(loK,*c),1),min(abs(top(hiK,*p)-top(loK,*p)),abs(top(hiK,*q)-top(loK,*q)))>4.5))
    for c in vn: v=sum(vn[c]); vn[c]=v/max(1.,np.linalg.norm(v))
    # the picture runs on round every corner of a cliff: length along the chain of walls instead of x or z
    nb={}
    for k,(p,q,hi,lo,n) in enumerate(W): nb.setdefault(p,[]).append(k); nb.setdefault(q,[]).append(k)
    def left_right(p,q,n): return (p,q) if np.cross([VX[q[1],q[0]]-VX[p[1],p[0]],0,VZ[q[1],q[0]]-VZ[p[1],p[0]]],n)[1]<0 else (q,p)
    lr=[left_right(p,q,n) for p,q,hi,lo,n in W]; ln=[math.hypot(VX[a[1],a[0]]-VX[b[1],b[0]],VZ[a[1],a[0]]-VZ[b[1],b[0]]) for a,b in lr]; U0={}; bankk=lambda k: W[k][3]==WATER and W[k][2] in(FLOOR,ISLE,UP)
    for k in range(len(W)):
        if k in U0: continue
        a=k                                                                    # back to the beginning of the chain
        for _ in range(400):
            c=[j for j in nb[lr[a][0]] if j!=a and lr[j][1]==lr[a][0] and bankk(j)==bankk(a) and j not in U0]
            if not c or c[0]==k: break
            a=c[0]
        u=0.; b=a
        while b not in U0:
            U0[b]=u; u+=ln[b]; c=[j for j in nb[lr[b][1]] if j!=b and lr[j][0]==lr[b][1] and bankk(j)==bankk(b) and j not in U0]
            if not c: break
            b=c[0]
    wc={}
    def corner(c,y,n,row,tp,bt):
        b=0.
        if c in vn and c not in((6,15),(6,16),(6,17)) and len(sig[c])==1 and tp-bt>4 and not(abs(VX[c[1],c[0]]+17.5)<3.2 and VZ[c[1],c[0]]<-148): r=h2(c[0]*3+row*7,c[1]*5+1); b={0:.32+.25*r,1:-.25+.75*r,2:.05+.30*r,3:0.}[row]
        d=vn.get(c,n) if b else n; return np.array([VX[c[1],c[0]]+d[0]*b,y,VZ[c[1],c[0]]+d[2]*b])
    def straight(c): return not(c in vn and len(sig[c])==1 and c not in((6,15),(6,16),(6,17)))
    ys_={}
    for pas in(0,1):
      for wk,(p,q,hi,lo,n) in enumerate(W):
        tp=[top(hi,*p),top(hi,*q)]; bt=[top(lo,*p),top(lo,*q)]
        if lo==WATER: bt=[WL-.35]*2
        if hi in(CHAN,ALC) and lo==WATER: tp=[5.25,5.25]
        if lo in(CHAN,ALC) and hi in(CLIFF,CRAG): bt=[5.0,5.0]
        if hi==WATER or (hi in(CHAN,ALC) and lo in(CHAN,ALC)): continue
        mouth=(CAVE in(kind(p[0]-1,p[1]),)) and lo==FLOOR and p[0]==q[0]==6 and p[1]>=15 and q[1]<=17
        if mouth: bt=[F0+4.1]*2
        tall=max(tp[0]-bt[0],tp[1]-bt[1]); bank=lo==WATER and max(tp)<F0+.9
        # left to right seen from the low side
        L_,R_=(p,q) if np.cross([VX[q[1],q[0]]-VX[p[1],p[0]],0,VZ[q[1],q[0]]-VZ[p[1],p[0]]],n)[1]<0 else (q,p); iL=0 if L_==p else 1; TL,TR=tp[iL],tp[1-iL]; BL,BR=bt[iL],bt[1-iL]
        rows=[(0,1)] if tall<4.5 else [(0,.62),(.62,1)]; rid={0:0,.62:1,1:3}
        for f0,f1 in rows:
            y=lambda b,t,f:b+(t-b)*f; pts=[corner(L_,y(BL,TL,f1),n,rid[f1],TL,BL),corner(R_,y(BR,TR,f1),n,rid[f1],TR,BR),corner(L_,y(BL,TL,f0),n,rid[f0],TL,BL),corner(R_,y(BR,TR,f0),n,rid[f0],TR,BR)]
            lip=f1==1 and not bank and KEY[hi]=='grass' and tall>1.0; k='bank' if bank else 'lip' if lip else 'cliff'; qx=dots(k); hx=abs(n[2])>abs(n[0]); ua,ub=(U0[wk]*qx)%128,(U0[wk]*qx)%128+ln[wk]*qx
            if pas==0:                                                          # first round: which heights are used on every upright edge
                ys_.setdefault(L_,set()).update((round(pts[0][1],3),round(pts[2][1],3))); ys_.setdefault(R_,set()).update((round(pts[1][1],3),round(pts[3][1],3))); continue
            if lip: uv=[(ua,0),(ub,0),(ua,min(63,(pts[0][1]-pts[2][1])*12.8)),(ub,min(63,(pts[1][1]-pts[3][1])*12.8))]
            else: uv=[(uu,-w[1]*qx) for w,uu in zip(pts,(ua,ub,ua,ub))]
            cs=[]
            for c,w,f in((L_,pts[0],f1),(R_,pts[1],f1),(L_,pts[2],f0),(R_,pts[3],f0)):
                kk=(c,round(w[1],2),round(n[0],1),round(n[2],1),k=='bank')
                if kk not in wc:
                    o=(pts[0]+pts[1])/2; w2=w+(o-w)*np.array([.12,0,.12]); w2[1]=w[1]+(.35 if f==0 else -.12 if f==1 else 0); m=n+(vn.get(c,n)-n)*.8; m=m+np.array([0,.25,0])*(f>.5); m/=np.linalg.norm(m); l=L.at(w2+m*.55,m); v=.90+.22*h2(round(w[0]*3)+round(w[1]*.6)*17,round(w[2]*3)); g=(.74 if f==0 else 1.); l=l*v*np.array([g,g,.5+.5*g]); l=l*np.array([.84,.84,.80]) if f==1 else l; wc[kk]=rgb(l,(1.10,1.06,1.08))
                cs.append(wc[kk])
            ex=[[y_ for y_ in sorted(ys_[c]) if lo_+.12<y_<hi_-.12] if straight(c) else [] for c,lo_,hi_ in((L_,pts[2][1],pts[0][1]),(R_,pts[3][1],pts[1][1]))]
            if not ex[0] and not ex[1]:
                P.add(pts,uv,k,cs,90 if bank else 0,2,0,n,'wall')
                if lip: P.p[-1]['two']=(0,0,1,1)
            else:                                                               # corners of neighbours on this edge become corners here too: no cracks
                at_=lambda a,b,f:(pts[a]*(1-f)+pts[b]*f,np.array(uv[a])*(1-f)+np.array(uv[b])*f,np.array(cs[a])*(1-f)+np.array(cs[b])*f,f)
                rg=[at_(0,1,0.)[:3]+(0.,),at_(1,0,0.)[:3]+(0.,)]+[at_(1,3,(pts[1][1]-y_)/(pts[1][1]-pts[3][1])) for y_ in ex[1][::-1]]+[at_(3,1,0.)[:3]+(1.,),at_(2,0,0.)[:3]+(1.,)]+[at_(0,2,(pts[0][1]-y_)/(pts[0][1]-pts[2][1])) for y_ in ex[0]]
                flat2=[(0. if j_ in(0,)+tuple(range(len(rg)-len(ex[0])-1,len(rg))) else 1.,g[3]) for j_,g in enumerate(rg)]
                for a,b,c_ in triangulate([(x_*2,y_*3) for x_,y_ in flat2],None):
                    P.add([rg[i_][0] for i_ in(a,b,c_)],[rg[i_][1] for i_ in(a,b,c_)],k,[rg[i_][2] for i_ in(a,b,c_)],90 if bank else 0,2,0,n,'wall')
                    if lip: P.p[-1]['two']=tuple(rg[i_][3] for i_ in(a,b,c_))
    # ---- the path, a ribbon of his dirt over the grass
    path=[(0,-60.5),(0,-68.5),(0,-81),(1.4,-90),(.6,-99),(0,-105.2),(0,-121.9),(-1,-130),(0,-138),(0,-143.5),(0,-160.9)]; pts=[]
    for a,b in zip(path,path[1:]): m=max(1,round(math.hypot(b[0]-a[0],b[1]-a[1])/3.6)); pts+=[(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m) for k in range(m)]
    pts.append(path[-1]); G=surface(); rows=[]
    for k,(x,z) in enumerate(pts):
        a=pts[max(0,k-1)];b=pts[min(len(pts)-1,k+1)]; d=np.array([b[0]-a[0],b[1]-a[1]]); d/=np.linalg.norm(d); w=1.62+.25*(h2(k,3)-.5); r=[]
        for s in(-1,1): px,pz=x-d[1]*s*w*-1*-1,z+d[0]*s*w*-1*-1; y=G(px,pz)+.03; l=L.at((px*.9+x*.1,y+.08,pz*.9+z*.1),(0,1,0)); r.append(((px,y,pz),rgb(l,np.array([.98,.92,.84])*(.94+.14*h2(k,s+5)))))
        r.sort(key=lambda q:q[0][0]); rows.append((r,k))
    for (r0,k0),(r1,k1) in zip(rows,rows[1:]):
        zc=(r0[0][0][2]+r1[0][0][2])/2; xc=(r0[0][0][0]+r0[1][0][0])/2; t=kind(int((xc-X0)/CS),int((Z0-zc)/CS))
        if t in(WATER,RAMP,PASS): continue
        w=[r1[0],r1[1],r0[0],r0[1]]; q=dots('dirt'); P.add([a[0] for a in w],[(28 if a is r1[0] or a is r0[0] else 98,a[0][2]*q) for a in w],'dirt',[a[1] for a in w],60,3,0,(0,1,0),'path')
    # the mouth of the grotto: broken corners instead of a door
    ma,mb=np.array([VX[15,6],0,VZ[15,6]]),np.array([VX[17,6],0,VZ[17,6]]); tpy=F0+4.12; dv=(mb-ma)/np.linalg.norm(mb-ma); out_=np.array([.10,0,0]); q_=dots('cliff')
    for e,sg,w1,h1,w2,h2_ in((ma,1,1.5,1.0,.55,2.3),(mb,-1,1.1,1.3,.45,2.6)):
        a=e+out_+[0,tpy,0]; b=a+dv*sg*w1; c=a-[0,h1,0]+dv*sg*w2*.9; d=a-[0,h2_,0]+dv*sg*.02
        for t_ in((a,b,c),(a,c,d)): P.add(t_,[(p[2]*-q_,-p[1]*q_) for p in t_],'cliff',[rgb(L.at(p+np.array([.5,0,0]),(1,0,0)),(.92,.88,.9)) for p in t_],-6,1,0,(1,0,0),'mouth')
    # ---- things
    for q in PR.p:
        n=np.array(q['n'],float); c=q['pts'].mean(0); cs=[]
        for w in q['pts']:
            m=n
            if 'smooth' in q: o,s=q['smooth']; m=(w-o)/np.array(s); m/=np.linalg.norm(m); m=m*.7+n*.3; m/=np.linalg.norm(m)
            low=w[1]<c[1]-.05; w2=w+(c-w)*.14+m*.10; l=L.at(w2,m); cs.append(rgb(l,np.array(q.get('tint',(1,1,1)))*(np.array([.82,.82,.9]) if low else 1)))
        q['col']=np.array(cs); P.p.append(q)
    grot=Part(); grotto(grot,L)
    out=dict(land=P,water=PW,grotto=grot,light=L,leaf=leaf); os.makedirs(H+'/build',exist_ok=True)
    for f in os.listdir(H+'/build'):
        if f.startswith('valley-') and f.endswith('.pkl'): os.remove(H+'/build/'+f)
    L.R=None; pickle.dump(out,open(cf+f'.{os.getpid()}','wb')); os.replace(cf+f'.{os.getpid()}',cf); return out
def surface():
    """height of the ground under a point (the same triangles Pip walks on in the game)"""
    def bary(px,pz,a,b,c): d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]); u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(pz-c[1]))/d; v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(pz-c[1]))/d; return u,v,1-u-v
    def f(x,z,want=None):
        i0=int(np.clip((x-X0)//CS,0,N-1)); j0=int(np.clip((Z0-z)//CS,0,N-1)); best=(-1e9,)
        for dj in(0,-1,1):
            for di in(0,-1,1):
                i,j=i0+di,j0+dj
                if not(0<=i<N and 0<=j<N): continue
                q=lambda a,b:(VX[b,a],VZ[b,a])
                for tri in(((i,j),(i+1,j),(i,j+1)),((i+1,j),(i+1,j+1),(i,j+1))):
                    w=bary(x,z,*[q(*c) for c in tri]); m=min(w)
                    if m>best[0]: best=(m,tri,w,kind(i,j))
        _,tri,w,t=best; t2=t
        if t==CAVE: return F0
        return sum(max(0,min(1,u))*(top(t2,*c) if t2!=WATER else WL) for u,c in zip(w,tri))
    return f
def make_things(P):
    F=F0
    # bridge: one long deck of big planks, posts, rails
    for za,zb in((-105.4,-110.9),(-110.9,-116.4),(-116.4,-121.9)): box(P,-1.6,1.6,za,zb,F+.3,F+.02,'planks',sides='ew',sub=0,tag='deck',cls=70)
    box(P,-1.6,1.6,-105.4,-106,F+.3,F-.4,'planks',sides='s',topface=False,sub=1,tag='deckside')
    for z in(-105.6,-111,-116.4,-121.7):
        for x in(-1.75,1.75): box(P,x-.17,x+.17,z+.17,z-.17,F+1.12,F+.30,'bark',s=1.6,sub=1,tag='post'); box(P,x-.17,x+.17,z+.17,z-.17,F+.30,F-1.2,'bark',s=1.6,sub=1,tag='post',topface=False,cls=84)
    for za,zb in((-105.6,-111),(-111,-116.4),(-116.4,-121.7)):
        for x in(-1.75,1.75): box(P,x-.07,x+.07,za-.17,zb+.17,F+.95,F+.80,'bark',s=1.6,sides='ew',sub=1,tag='rail')
    prism(P,5.2,-110.6,1.45,F-.25,WL-.5,6,'rock',rot=.4,taper=1.2)
    # the ruined hut
    a,b,c,d=23.5,31.5,-79,-86.5
    for x0,x1,z0,z1,t,s in((a,a+1,c,-81.5,3.1,'nsew'),(a,a+1,-83.7,d,2.2,'nsew'),(a+1,27.4,d+1,d,3.4,'nse'),(27.4,b-1,d+1,d,1.5,'ns'),(b-1,b,c,d,2.9,'nsew'),(a+1,26,c,c-1,2.5,'nse'),(26,29,c,c-1,1.2,'ns'),(29,b-1,c,c-1,2.5,'nsw'),(29.2,30.9,-84.3,-85.9,4.5,'nsew')): box(P,x0,x1,z0,z1,F+t,F-.2,'stone',topkey='stonetop',sides=s,sub=1,tag='hut')
    P.add([(a-.3,F+3.3,d-.3),(26,F+4.9,d-.3),(a-.3,F+3.0,-82.9),(26,F+4.7,-83.2)],[(0,0),(0,63),(63,0),(63,63)],'roof',None,0,1,psx.TWO,(-.55,.83,0),'hut'); P.add([(26,F+4.9,d-.3),(27.9,F+3.6,d-.3),(26,F+4.7,-83.2),(28.2,F+3.5,-84.6)],[(0,0),(0,60),(40,0),(40,60)],'roof',None,0,1,psx.TWO,(.55,.83,0),'hut')
    # shrine
    sx,sz=-33.5,-133; prism(P,sx,sz,4.3,F+.45,F-.3,8,'stone','stonetop',rot=.39)
    for k,h in((0,.75),(1,1.75),(2,3.05),(3,4.35),(4,5.65),(5,2.2)): w=2.2+k*math.pi/3; prism(P,sx+math.sin(w)*3.05,sz+math.cos(w)*3.05,.88,F+.45+h,F+.4,5,'stone','stonetop',rot=k,taper=1.1)
    for x0,x1,z0,z1,t in((34.6,37.5,-130.4,-133.4,2.7),(34.6,37.5,-133.4,-136.4,4.0),(35.4,37.5,-136.4,-139.2,5.2)): box(P,x0,x1,z0,z1,F+t,F+1.2,'stone',topkey='stonetop',sides='sw',tag='steps')
    for x,z,r in((29.3,-100.7,1),(30.7,-103.5,.95),(31.1,-113.3,.95),(29.9,-116.3,1),(-14.1,-142.9,1),(-15.4,-145.9,.95)): prism(P,x,z,r,WL+.42,WL-.3,5,'rock',rot=x,taper=1.2)
    # log over the stream
    x0,x1,zc,yc,r=-22.4,-12.6,-131.05,F-.13,.56
    for k in range(6):
        a_,b_=k*math.pi/3+.52,(k+1)*math.pi/3+.52; m=(a_+b_)/2
        if math.cos(m)<-.6: continue
        w=lambda x,q:(x,yc+math.cos(q)*r,zc+math.sin(q)*r); g=[w(x0,b_),w(x1,b_),w(x0,a_),w(x1,a_)]; P.add(g,[(0,0),(160,0),(0,20),(160,20)],'bark',None,0,1,0,(0,math.cos(m),math.sin(m)),'log')
    G=surface()
    for n,(x,z,s) in enumerate(((-9,-73,1.3),(11,-76,1),(-31,-88,1.5),(14,-95,1.1),(-8,-100,.9),(36,-73.5,1.6),(-39,-112,1.4),(-4.5,-125,.8),(13,-128,1.2),(24,-124,1),(-26,-146,1.3),(11.5,-140,1.1),(40,-97.5,1.3),(-36,-70,1.7),(-20,-108,1),(33,-142,1.2),(-41,-140,1.5))): stone(P,x,G(x,z)-.1,z,s*1.3,s*.95,s*1.1,n)
    for n,(x,z,a_,b_,c_) in enumerate(((-34.3,-95.9,1.25,1.5,1.0),(-34.2,-106.3,1.4,1.15,1.1),(-33.6,-107.6,.8,.6,.8))): stone(P,x,F-.15,z,a_,b_,c_,70+n)
    for n,(x,z,s) in enumerate(((-9.5,-112,1),(8,-116.5,.8),(24,-102,.9),(35,-114,1),(-20.5,-143.5,.9),(-13.5,-149.3,.8),(-21.5,-149,1))): stone(P,x,WL-.35,z,s*1.2,s*.9,s,40+n)
GX=(-47.5,-35.0); GZ=(-96.0,-106.0)
def grotto(P,L):
    """the cave: a finer net than outside, because its light is only corner colours"""
    F=F0; nx,nz=11,9; ls=[l for l in LIGHTS if l['x']<-38 and -108<l['z']<-95]; xs=np.linspace(-34.2,-47.6,nx+1); r=lambda a,b,c:h2(a*3.1+c*11,b*5.7+c*3)-.5
    def wall_z(sg,x): t=np.clip((-35.2-x)/3.0,0,1); return -101-sg*((2.55+2.15*smooth(t)) if x>-46 else (4.7-1.3*(x+46)/-1.6))*-1    # sides open out behind the mouth
    fl=np.zeros((nx+1,nz+1,3)); ce=np.zeros((nx+1,nz+1,3))
    for i in range(nx+1):
        za,zb=wall_z(-1,xs[i]),wall_z(1,xs[i]); za,zb=max(za,zb),min(za,zb)
        for j in range(nz+1):
            t=j/nz; z=za+(zb-za)*t; e=4*t*(1-t); mid=0<j<nz; fl[i,j]=(xs[i]+(r(i,j,1)*.5 if mid and 0<i<nx else 0),F+(r(i,j,2)*.22 if mid and i>1 else 0)+(.25*(1-e)**6 if i>1 else 0),z+(r(i,j,3)*.4 if mid else 0)); ce[i,j]=(xs[i]+(r(i,j,4)*.7 if mid and 0<i<nx else 0),F+4.0+e**.5*.9+r(i,j,5)*.9-(.9 if i==0 else 0)*(1-e**.5),z+(r(i,j,6)*.5 if mid else 0))
    for j in range(nz+1):                                                      # the first ring is exactly the hole in the cliff
        t=j/nz*2; a=min(1,int(t)); f=t-a; x=VX[15+a,6]*(1-f)+VX[16+a,6]*f; z=VZ[15+a,6]*(1-f)+VZ[16+a,6]*f; fl[0,j]=(x+.14,F-.02,z); ce[0,j]=(x+.05,F+4.12,z)
    ins=lambda p:float(np.clip((-34.8-p[0])/6.5,0,1))
    def lit(p,n):
        i=ins(p); amb=np.array([.40,.44,.74])*(1-i)**1.3*.95+np.array([.115,.11,.22]); return amb+L.lamps(p+n*.05,n,ls)*1.18
    def quad(a,b,c,d,k,s,uvf,tag,n0):
        w=[np.array(q) for q in(a,b,c,d)]; n=np.cross(w[1]-w[0],w[2]-w[0]); n/=np.linalg.norm(n)
        if n@n0<0: w=[w[1],w[0],w[3],w[2]]; n=-n
        cs=[lit(q,n*.55+np.array(n0)*.45) for q in w]; P.add(w,[uvf(q) for q in w],k,cs,60 if tag=='floor' else 0,1,psx.TWO,n,tag)
    q=dots('cave')
    for i in range(nx):
        for j in range(nz):
            quad(fl[i+1,j],fl[i,j],fl[i+1,j+1],fl[i,j+1],'cave',4,lambda p:(p[0]*q,p[2]*q),'floor',(0,1,0)); quad(ce[i+1,j],ce[i,j],ce[i+1,j+1],ce[i,j+1],'cave',4,lambda p:(p[0]*q,p[2]*q),'ceil',(0,-1,0))
        for j,n0 in((0,(0,0,-1)),(nz,(0,0,1))):
            m=[(fl[i+s,j]*(1-t)+ce[i+s,j]*t)+np.array([0,0,n0[2]*(-.35*math.sin(t*3.14)+r(i+s,int(t*9)+j,7)*.7*(0<t<1))])*(0 if i+s in(0,nx) else .4 if i+s==1 else 1) for t in(0,.36,.7,1) for s in(0,1)]
            for a in range(3): quad(m[a*2+2],m[a*2+3],m[a*2],m[a*2+1],'cave',4,lambda p:(p[0]*q,-p[1]*q),'cwall',n0)
    m=[[fl[nx,j]*(1-t)+ce[nx,j]*t+np.array([-.6*math.sin(t*3.14)+r(j,int(t*9),8)*.8*(0<t<1),0,0])*(0<j<nz) for j in range(nz+1)] for t in(0,.36,.7,1)]
    for a in range(3):
        for j in range(nz): quad(m[a+1][j],m[a+1][j+1],m[a][j],m[a][j+1],'cave',4,lambda p:(p[2]*q,-p[1]*q),'cwall',(1,0,0))
    # soften: a corner keeps a third of its own facet and takes the rest from its neighbours
    av={}
    for q in P.p:
        for w,c in zip(q['pts'],q['col']): av.setdefault(tuple(np.round(w,2)),[]).append(c)
    for q in P.p: q['col']=np.array([rgb(c*.30+np.mean(av[tuple(np.round(w,2))],0)*.70,(1.0,.96,1.02)) for w,c in zip(q['pts'],q['col'])])
if __name__=='__main__':
    import time, world; t=time.time(); o=world.valley(); print('built in',round(time.time()-t,1),'s')
    for k in('land','water','grotto'):
        c={}
        for q in o[k].p: c[q['tag']]=c.get(q['tag'],0)+len(q['pts'])-2
        print(k,sum(c.values()),c)
    s={}
    for v,t in o['leaf'].values(): s[v]=s.get(v,0)+1
    print('blocks',s)
