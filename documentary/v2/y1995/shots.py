"""The five shots. u: share of the shot, 0 to 1. t: seconds. Everything that happens is tied to u, so a shot can become longer or shorter."""
from scenery import *
E3=lambda t: smooth(t)
def seg(u,a,b): return max(0.,min(1.,(u-a)/(b-a)))
def path(u,keys):
    """camera through a few places, soft (Catmull-Rom)"""
    k=[q[0] for q in keys]; P=[np.array(q[1],float) for q in keys]; i=max(0,min(len(k)-2,sum(1 for x in k if x<=u)-1)); t=(u-k[i])/(k[i+1]-k[i]); p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
    return .5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
def turn(M,b,yaw=0.,pitch=0.,roll=0.,kids=()):
    """an extra turn of one piece (and what hangs on it) about its joint"""
    M=M.copy(); j=JOINT[b]; cy,sy,cp,sp=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch); R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); o=M[b][:,:3]@j+M[b][:,3]
    for i in(b,)+tuple(kids): M[i]=np.concatenate([R@M[i][:,:3],(R@(M[i][:,3]-o)+o)[:,None]],1)
    return M
JOINT={4:np.array([0,.76,-.02]),3:np.array([0,.45,0.])}
HEAD=(5,6)
STAND=lambda t: units(POSE15('stand',t))
def RUN(phase): return units(pose('run',(math.floor(phase*12)/12)%1))         # twelve stored poses to a stride
def walk(phase,k=.5): q=(math.floor(phase*12)/12)%1; return units(mix(pose('stand',2.),pose('run',q),k))
def valley(s,t,shadows=True,plants=34,lamps=True,mid=62,mill=True,leaves=None,drift=0.):
    s.sails=t*.8; s.sky(drift=drift); s.far(mill); s.world(s.land); s.creek(t)
    if shadows: s.tree_shadows()
    s.trees_(mid=mid); s.plants_(plants); s.waterfall(t); 
    if lamps: s.lamps_(t); s.crystals(t,(6,7))
    if leaves: s.leaves_(t,leaves)
def who95(s,u,t,secs):
    a=math.radians(20); d=2.6; P=np.array([0,0,-64.]); eye=P+[math.sin(a)*d,.70,math.cos(a)*d]; s.begin(eye,P+[0,.70,0],fov(36)); s.blink(.60<u<.68)
    valley(s,t+1,drift=22,mill=False); s.shadow(P,.36); M=STAND(t+2.); s.character(s.pip,M,P,0.,s.light_on(P,vis=1.)); return s.end()

# ------------------------------------------------------------------ puppet: a drawing becomes a figure of nineteen stiff pieces
def cut_below(s,ch,mats,pos,yaw,y):
    """only the faces below a height, face by face (the console cannot cut a polygon along the ring, so whole ones appear)"""
    c,sn=math.cos(yaw),math.sin(yaw); keep={}
    for b,m in ch.P.items():
        P=m.V/CH@mats[b][:,:3].T+mats[b][:,3]; h=np.array([P[[k for k in f['v'] if k>=0],1].mean() for f in m.F]); q=Mesh(); q.V=m.V; k=h<y; q.F=m.F[k].copy(); q.N=m.N[k].copy(); q.c=m.c
        if k.any(): keep[b]=q
    o=Mesh(); o.P=keep; return o
CHAIN=((3,None),(1,3),(4,3),(5,4),(6,4),(7,3),(8,7),(9,3),(10,9),(11,1),(13,11),(14,1),(16,14),(18,1),(19,18),(20,19),(21,20),(22,3),(23,1))
def drift(ch,M,gap,t):
    """every piece moves a little away from the piece it hangs on"""
    c={b:M[b][:,:3]@m.c+M[b][:,3] for b,m in ch.P.items()}; o={}
    for b,q in CHAIN:
        if q is None: o[b]=np.array([0,2.45*gap,0]); continue
        d=c[b]-c[q]; d=d/np.linalg.norm(d); k={22:(0,-.35,.9),23:(.25,-.25,.95),1:(0,-1,0),4:(0,1,0),7:(.9,-.25,0),9:(-.9,-.25,0),11:(.35,-.93,0),14:(-.35,-.93,0),13:(.12,-1,0),16:(-.12,-1,0)}.get(b); d=np.array(k,float) if k else d; o[b]=o[q]+d*gap*(1. if b!=22 else 1.3)
    return {b:v+np.array([0,.10*gap*math.sin(t*2.4+b*1.7),0]) for b,v in o.items()}
WAIT=((0,0),(.18,.08),(.355,.28),(.43,.35),(.50,.45),(.76,.59),(.84,.69),(1,1))
def puppet(s,u,t,secs):
    u=warp(u,WAIT); secs=6.6                                                    # secs: what the run at the end is reckoned with, 6.4 units a second
    P=np.array([0,0,-64.6]); cam=path(u,[(0,(2.30,1.00,2.30)),(.32,(1.45,.95,2.85)),(.52,(1.05,1.10,3.35)),(.74,(.95,1.15,3.2)),(.86,(1.05,1.40,3.1)),(1,(1.35,2.75,3.0))]); at=path(u,[(0,(0,.72,0)),(.32,(0,.74,0)),(.50,(0,.92,0)),(.70,(0,.80,0)),(.80,(0,.76,0)),(.88,(-.05,.70,-.6)),(1,(-.1,.10,-4.4))])
    s.begin(P+cam,P+at,fov(38)); s.blink(False); 
    ring=seg(u,.08,.28); y=-.05+1.50*(ring*.85+.15*E3(ring)); run=seg(u,.83,1.0); ap=E3(seg(u,.35,.45))*(1-E3(seg(u,.59,.69))); tt=t+3.
    # the turning: a little while he is apart, right round when he leaves
    rc=math.atan2(cam[0],cam[2]); yaw=.34*math.sin(seg(u,.37,.69)*2*math.pi)+rc*(1-E3(seg(u,.28,.42))); off=E3(seg(u,.79,.855)); yaw+=off*math.pi*1.0
    M=STAND(tt); head=.66*math.sin(seg(u,.69,.81)*2*math.pi)*(1-off); M=turn(M,4,head,-.10*ap,0,HEAD)
    d=max(0.,(u-.83)*secs*6.4-.0)*E3(seg(u,.82,.90)); pos=P+np.array([0,0,-d]); pos[1]=s.surface(pos[0],pos[2]) if d>0 else 0.
    if u>.825: k=E3(seg(u,.825,.875)); M=units(mix(M,RUN(d/META['pip_stride']),k))
    valley(s,t+1,drift=14,mill=u>.0)
    if u<.29:                                                                   # the drawing: one card of two triangles, facing the way he faces
        w=1.40*44/(59*1.2); h=1.40*60/59; k=max(0.,min(1.,(y+.02)/h)); a,b=s.T['card93'].w-1,s.T['card93'].h-1; r=rc; dx=np.array([math.cos(r),0,-math.sin(r)])*w/2; q=[P-dx+[0,h-.02,0],P+dx+[0,h-.02,0],P-dx+[0,h*k-.02,0],P+dx+[0,h*k-.02,0]]
        if k<.985: s.quad(q,[(0,0),(a,0),(0,b*(1-k)),(a,b*(1-k))],'card93',(128,128,128),bias=0 if ring<=0 else 3)
    if ring>0:
        L=s.light_on(pos,vis=1.); ch=s.pip if u>=.285 else cut_below(s,s.pip,M,P,yaw,y); apart=None
        if ap>0:
            apart=drift(s.pip,M,ap*.105,t)
        s.shadow(pos,.36,(.9-.25*ap)*min(1.,ring*5)); s.character(ch,M,pos,yaw,L,apart=apart)
    if 0<ring<1.:                                                              # the ring, laid flat, adding its light
        g=1-seg(u,.255,.285); R_=.62-.10*ring
        for k,(rr,b) in enumerate(((R_,1.),(R_*1.18,.45))): c=np.array([150,136,90])*g*b; q=[P+[-rr,y,-rr],P+[rr,y,-rr],P+[-rr,y,rr],P+[rr,y,rr]]; s.quad(q,[(0,0),(63,0),(0,31),(63,31)],'ring',c,-30,1)
        r=np.random.RandomState(4)
        for k in range(14): a=r.uniform(0,6.28)+t*.9; ph=(t*.9+r.rand())%1; e=math.sin(ph*math.pi)*g; s.sprite(P+[math.sin(a)*(R_+.05),y+ph*.42-.05,math.cos(a)*(R_+.05)],.13*e+.02,.13*e+.02,'star',np.array([140,128,90])*e,mode=1,bias=-34,anchor=.5)
    return s.end()
# ------------------------------------------------------------------ painter: the ordering table, far to near
PACE=((0,0),(.12,.018),(.30,.080),(.50,.245),(.70,.50),(.82,.67),(.92,.84),(1,1))
def warp(x,K):
    """a smooth road through (share of the shot, share of the action) that never turns back, so that the action can wait for the words"""
    X=[p[0] for p in K];Y=[p[1] for p in K]; d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(len(X)-1)]; m=[d[0]]+[2*a*b/(a+b) for a,b in zip(d,d[1:])]+[d[-1]]; i=max(0,min(len(d)-1,sum(1 for v in X if v<=x)-1)); h=X[i+1]-X[i]; t=(x-X[i])/h
    return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1]
def pace(x):
    """share of the list that is painted: a few triangles a picture at first, about fifty at the end"""
    X=[p[0] for p in PACE];Y=[p[1] for p in PACE]; d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(len(X)-1)]; m=[d[0]]+[2*a*b/(a+b) for a,b in zip(d,d[1:])]+[d[-1]]; i=max(0,min(len(d)-1,sum(1 for v in X if v<=x)-1)); h=X[i+1]-X[i]; t=(x-X[i])/h
    return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1]
def painter(s,u,t,secs):
    paint=.80; a=seg(u,paint,1.); live=max(0.,t-paint*secs); g=E3(a); m=a*a*(1.6-.6*a); eye=np.array([-.9,3.6,-60.3])+np.array([1.9,.35,.1])*m; at=np.array([.6,-.62,-104.])+np.array([.8,-.2,0])*m; s.begin(eye,at,fov(50))
    valley(s,2.+live,plants=40); 
    s.birds(live,(-8.5,8.3,-82),4,1.1); s.leaves_(live+3,((-7,7),(-1.5,5.5),(-78,-68)))
    P=np.array([-2.0,0.,-66.9]); M=STAND(live+4.); M=turn(M,4,.45*math.sin(live*1.5),0,0,HEAD); s.shadow(P,.36); s.character(s.pip,M,P,math.pi-.25,s.light_on(P,vis=1.))
    s.bug_at(live,(8.5,-79),(3.8,-84.5),2.)
    if u>=paint: s.count=None; return s.end()
    # first count what the list holds, then send it again and stop after n triangles. The first ones are the empty sky
    f=s.end(limit=-1); s.buf^=1; N=s.n; n0=s.skyvis; n=int(n0+(N-n0)*pace(u/paint)); s.count=(n,N)
    f=s.end(limit=n); s.st['tris']=N; return f
# ------------------------------------------------------------------ swim: planks that bend, corners that jump
def swim(s,u,t,secs):
    """0 the empty bridge, planks swimming; .09 to .62 Pip runs across; .63 to .72 he stops at the far end and turns to us"""
    x=-1.12+2.25*(.35*u+.65*E3(u)); eye=np.array([x,-3.62+.10*math.sin(u*3.14),-106.1-6.9*E3(seg(u,.12,1.))]); at=np.array([.05,-4.62+.42*E3(seg(u,.12,.8)),-112.3-6.*E3(seg(u,.15,1.))]); s.begin(eye,at,fov(52)); valley(s,t+4,drift=6)
    a,b=.09,.62; L=15.8; k=seg(u,a,b); d=L*(k if k<.86 else .86+.14*math.sin((k-.86)/.14*math.pi/2)*(1.)); z=-102.8-d; stop=E3(seg(u,b-.035,b+.02)); px=.62*(1-E3(seg(d,2.,8.)))+.10; pos=np.array([px,F_+.30 if z<-105.2 else s.surface(px,z)+.02,z])
    if u>=a:
        M=units(mix(RUN(d/META['pip_stride']),STAND(t+1.),stop)) if stop>0 else RUN(d/META['pip_stride']); yaw=math.pi*(1-E3(seg(u,.63,.72)))+.10; 
        if stop>=1: M=turn(M,4,.25*math.sin((u-.6)*9),0,0,HEAD)
        s.blink(.82<u<.835,far=u>.55); (s.shadow_flat if z<-105.2 else s.shadow)(pos,.34); s.character(s.pip,M,pos,yaw,s.light_on(pos,vis=1.),bias=-6)
    s.bug_at(t,(6.5,-125.5),(2.6,-128.5),1.2)
    return s.end()
# ------------------------------------------------------------------ torch: light that is only colour on corners
def torch(s,u,t,secs):
    """0 to .15 outside in blue shade; .25 past the first torch, orange; from .6 the blue crystal; .86 he stands before it"""
    way=[(0,(-32.9,-101.2)),(.30,(-37.3,-101.1)),(.62,(-41.4,-102.0)),(.88,(-43.6,-103.2)),(1,(-43.65,-103.25))]; q=path(u,way); e=.004; g=path(min(1,u+e),way)-path(max(0,u-e),way); n=60; ds=sum(np.linalg.norm(path(u*(i+1)/n,way)-path(u*i/n,way)) for i in range(n)); pos=np.array([q[0],F_,q[1]]); stop=E3(seg(u,.80,.89)); yaw=math.atan2(g[0],g[1]) if u<.86 else math.atan2(-2.45,-1.05); yaw=yaw if u<.80 else yaw
    if u>=.80: y0=math.atan2(*(path(.804,way)-path(.796,way))); y1=math.atan2(-.80,.62); dy=(y1-y0+math.pi)%(2*math.pi)-math.pi; yaw=y0+dy*E3(seg(u,.80,.90))
    eye=path(u,[(0,(-29.4,-2.95,-100.1)),(.28,(-33.5,-3.2,-100.2)),(.60,(-38.6,-3.45,-99.9)),(.85,(-42.0,-3.85,-100.1)),(1,(-42.5,-3.92,-100.45))]); at=path(u,[(0,(-40.5,-3.7,-101.4)),(.28,(-42.,-3.7,-101.6)),(.60,(-44.5,-3.95,-102.9)),(.85,(-44.2,-4.16,-103.7)),(1,(-44.15,-4.18,-103.8))]); s.begin(eye,at,fov(56))
    s.sky(); s.world(s.land); s.world(s.grotto,fade=(100,200),flat=250); s.trees_(); s.plants_(20); s.lamps_(t,only=(0,1),sz=1.05,halo=2.0); s.crystals(t,(2,3))
    M=units(mix(walk(ds/1.9,.62),STAND(t),stop)); M=turn(M,4,.22*math.sin(u*7.+.4)*(1-stop),.16*stop*-1,0,HEAD); s.blink(.93<u<.955)
    out=1-seg(-pos[0],34.4,35.6); s.shadow_flat(pos,.34,.9,(110,104,120)); s.character(s.pip,M,pos,yaw,s.light_on(pos,indoor=True),bias=-4)
    r=np.random.RandomState(6)
    for k in range(7): a=r.uniform(0,6.28,3); p=np.array([-41.5+2.6*math.sin(t*.35+a[0]),-3.0+.5*math.sin(t*.6+a[1]),-101.5+2.8*math.cos(t*.3+a[2])]); e=.5+.5*math.sin(t*1.7+a[0]*3); s.sprite(p,.16,.16,'glow',np.array([90,130,50])*e,mode=1,bias=-4)
    return s.end()
F_=world.F0
SHOTS=dict(who95=who95,puppet=puppet,painter=painter,swim=swim,torch=torch)
