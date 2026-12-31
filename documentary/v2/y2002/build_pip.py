"""The cartoon hero of 2002: his painting and the shared sculpt, rebuilt by hand as a clean model of separate parts (head, ears, tufts, scarf, bag ...),
smooth corner directions, two flat-colour pictures of 256 x 256, face drawings to be exchanged. Bones: the shared skeleton of 24.
python3 build_pip.py  ->  ../shared/data/pip02.npz"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/../shared')
from actors import A,META
from PIL import Image,ImageDraw
BN={b['name']:i for i,b in enumerate(META['pip_bones'])}
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
lerp=lambda a,b,t:a+(b-a)*t
# ---- colours, from his painting, made flat ----
OR=(250,134,34);ORD=(232,108,26);CR=(255,234,204);CRD=(246,212,176);TE=(40,158,146);TED=(22,112,108);TEL=(82,192,172);BRD=(96,52,42);GL=(122,62,46);LE=(158,84,50);LED=(112,56,36);BO=(134,74,48);CU=(162,92,58);SO=(74,42,32);GO=(255,196,58);NO=(66,36,30);PK=(255,168,138);INN=(246,196,158)
P=[];UV=[];T=[];Bn=[];Wt=[];Nr=[];In=[];Iw=[];Fl=[];PART=[]
parts={}
def add(name,pos,uv,tri,w,inkw=.0085,nrm=None,flow=None,flip=None):
    """w: list of (bone name, weights array or number)"""
    pos=np.asarray(pos,float);uv=np.asarray(uv,float);tri=np.asarray(tri,int);n=len(pos)
    a,b,c=(pos[tri[:,i]] for i in range(3));fn=np.cross(b-a,c-a);keep=np.linalg.norm(fn,axis=1)>1e-9;tri=tri[keep]
    a,b,c=(pos[tri[:,i]] for i in range(3))
    if flip is None:flip=np.einsum('ij,ij',a-pos.mean(0),np.cross(b-pos.mean(0),c-pos.mean(0)))<0
    if flip:tri=tri[:,[0,2,1]];a,b,c=(pos[tri[:,i]] for i in range(3))
    # smooth corner directions: touching corners share one, weighted by the angle
    key=np.round(pos*1e5).astype(int);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();N=np.zeros((len(u),3));fn=np.cross(b-a,c-a);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    for i,(p,q,r) in enumerate(((a,b,c),(b,c,a),(c,a,b))):
        e=q-p;f=r-p;ang=np.arccos(np.clip(np.einsum('ij,ij->i',e,f)/np.maximum(np.linalg.norm(e,axis=1)*np.linalg.norm(f,axis=1),1e-12),-1,1));np.add.at(N,inv[tri[:,i]],fn*ang[:,None])
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);g=N[inv]
    W=np.zeros((n,24))
    for bn,x in w:W[:,BN[bn]]+=x
    W=np.maximum(W,0);W/=W.sum(1,keepdims=True);o=np.argsort(-W,axis=1)[:,:4];ww=np.take_along_axis(W,o,1);ww/=ww.sum(1,keepdims=True)
    off=sum(len(p) for p in P);P.append(pos);UV.append(uv);T.append(tri+off);Bn.append(o);Wt.append(ww);In.append(g)
    if nrm is not None:nrm=np.asarray(nrm,float);nrm=nrm/np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-9)
    Nr.append(g if nrm is None else nrm);Iw.append(np.broadcast_to(np.asarray(inkw,float),(n,)).copy());Fl.append(np.zeros(n) if flow is None else flow);parts[name]=(sum(len(t) for t in T)-len(tri),len(tri))
def loft(rings,us,vs,close=True,cap0=False,cap1=False):
    """rings m x k x 3. us: k (+1 when closed) values, vs: m values or m x (k+1) x 2 picture places"""
    R=np.asarray(rings,float);m,k,_=R.shape;kk=k+1 if close else k;pos=[];uv=[];tri=[]
    for i in range(m):
        for j in range(kk):pos.append(R[i,j%k]);uv.append((us[j],vs[i]) if np.ndim(us)==1 else us[i][j])
    for i in range(m-1):
        for j in range(kk-1):a=i*kk+j;tri+=[(a,a+1,a+kk),(a+1,a+kk+1,a+kk)]
    for cap,i,s in ((cap0,0,1),(cap1,m-1,-1)):
        if cap:
            c=len(pos);pos.append(R[i].mean(0));uv.append(tuple(np.mean([uv[i*kk+j] for j in range(kk-1)],0)))
            for j in range(kk-1):tri.append((c,i*kk+j+1,i*kk+j) if s>0 else (c,i*kk+j,i*kk+j+1))
    return pos,uv,tri
# ---- the two pictures: A the head, B everything else. Places in the joined picture: A is the left half, B the right half ----
SS=5;TA=np.zeros((256,256,4),np.uint8);TB=np.zeros((256,256,4),np.uint8);TA[...,3]=TB[...,3]=255
def paint(img,x,y,w,h,fn,pad=3):
    """fill a field of the picture from a function of (u,v) in 0..1, five by five samples a dot, a little beyond its edge so that filtering finds the right colour"""
    X0,X1,Y0,Y1=max(0,x-pad),min(256,x+w+pad),max(0,y-pad),min(256,y+h+pad);xs=(np.arange((X1-X0)*SS)+.5)/SS+X0;ys=(np.arange((Y1-Y0)*SS)+.5)/SS+Y0;u,v=np.meshgrid((xs-x)/w,(ys-y)/h)
    c=np.asarray(fn(u,v),float);c=c.reshape(Y1-Y0,SS,X1-X0,SS,3).mean((1,3));img[Y0:Y1,X0:X1,:3]=np.clip(np.round(c),0,255)
def layer(shape,base):return np.broadcast_to(np.array(base,float),shape+(3,)).copy()
def over(c,col,m):m=np.asarray(m,float)[...,None];return c*(1-m)+np.array(col,float)*m
def zig(x,n,amp,seed=0,sharp=1.):
    """a fur edge: n uneven saw teeth between 0 and 1"""
    r=np.random.default_rng(seed);k=np.sort(np.r_[0,(np.arange(1,n)+r.uniform(-.25,.25,n-1))/n,1]);h=r.uniform(.65,1,n);i=np.clip(np.searchsorted(k,np.clip(x,0,.9999),'right')-1,0,n-1);f=(np.clip(x,0,1)-k[i])/(k[i+1]-k[i]);return amp*h[i]*(1-np.abs(2*f-1))**sharp
ua=lambda u:(2+np.asarray(u)*252)/512                       # u in picture A -> joined
F={}                                                # fields of picture B: name -> x,y,w,h
def field(n,x,y,w,h,fn):F[n]=(x,y,w,h);paint(TB,x,y,w,h,fn)
def fuv(n,u,v):x,y,w,h=F[n];return (x+np.asarray(u,float)*w)/512+.5,(y+np.asarray(v,float)*h)/256
def swatch(n,i,c):field(n,4+(i%8)*14,240-(i//8)*14,8,8,lambda u,v:layer(u.shape,c))
for i,(n,c) in enumerate(dict(orange=OR,cream=CR,nose=NO,gold=GO,glove=GL,leather=LE,leatherd=LED,cuff=CU,boot=BO,sole=SO,teal=TE,teald=TED,tealL=TEL,orangeL=(255,146,40)).items()):swatch(n,i,c)
def sw(n,k):return [fuv(n,.5,.5)]*k
# ================= HEAD =================
HC=np.array([0,.985,0.]);hp=2.35;hry=.25;hrz=.262
hrx=lambda y:.283+.03*np.exp(-((y-.895)/.10)**2)
muz=lambda x,y:.034*np.exp(-(x/.105)**2-((y-.885)/.062)**2)
def headz(x,y):q=1-np.abs(np.asarray(x)/hrx(np.asarray(y)))**hp-np.abs((np.asarray(y)-HC[1])/hry)**hp;return hrz*np.maximum(q,0)**(1/hp)+muz(x,y)
def headp(lon,lat):
    d=np.stack([np.sin(lon)*np.cos(lat),np.sin(lat),np.cos(lon)*np.cos(lat)],-1);r=np.full(d.shape[:-1],.27)
    for _ in range(12):y=HC[1]+d[...,1]*r;r=(np.abs(d[...,0]/hrx(y))**hp+np.abs(d[...,1]/hry)**hp+np.abs(d[...,2]/hrz)**hp)**(-1/hp)
    p=HC+d*r[...,None];p[...,2]+=np.where(d[...,2]>0,muz(p[...,0],p[...,1])*sm(0,.3,d[...,2]),0);return p
def headn(p):   # rounder than the shape itself, so that the edge of the shadow is one clean curve
    q=(np.asarray(p)-HC)/np.array([.31,.275,.275]);q=q/np.linalg.norm(q,axis=-1,keepdims=True);return q
def headtex(u,v):
    lon=np.clip((np.abs(u)*256-2)/252,0,1)*np.pi;lat=(.5-np.clip(v,0,1))*np.pi;p=headp(lon,lat);x,y=np.abs(p[...,0]),p[...,1];d=np.degrees(lon);c=layer(u.shape,OR)
    # the cream mask: up beside the nose, under the eyes, then torn fur at the cheek
    yb=np.interp(d,[0,4,9,15,22,34,46,53,57,61,65,70,74,79,84,92,100,112,130,180],[.914,.922,.938,.948,.945,.935,.921,.912,.921,.888,.899,.861,.872,.834,.842,.80,.80,.76,.745,.70])
    c=over(c,CR,y<yb)
    # blush: a flat pink patch with three little strokes
    e=((x-.207)/.047)**2+((y-.853)/.026)**2;c=over(c,PK,(e<1)&(p[...,2]>0))
    for k in(-1,0,1):sx=x-.207-k*.021+(y-.853)*-.55;c=over(c,(244,132,104),(np.abs(sx)<.0032)&(np.abs(y-.853)<.013)&(p[...,2]>0))
    return c
paint(TA,0,0,256,256,headtex,0)
NL,NA=22,12
lons=np.linspace(-np.pi,np.pi,NL+1);lons=np.sign(lons)*np.pi*(np.abs(lons)/np.pi)**1.18   # more corners in front
lats=np.linspace(np.pi/2,-np.pi/2,NA+1);lats=np.sign(lats)*(np.pi/2)*(np.abs(lats)/(np.pi/2))**1.05
pos=[];uv=[];tri=[]
for i,la in enumerate(lats):
    for j,lo in enumerate(lons):pos.append(headp(np.array(lo),np.array(la)));uv.append((ua(abs(lo)/np.pi),.5-la/np.pi))
k=NL+1
for i in range(NA):
    for j in range(NL):a=i*k+j;tri+=[(a,a+1,a+k),(a+1,a+k+1,a+k)]
pos=np.array(pos);pos[np.abs(pos[:,0])<1e-9,0]=0
add('head',pos,uv,tri,[('head',1.)],.0095,headn(pos))
def ell(name,c,r,n,m,sw_,w,ink=.007,rot=None):
    la=np.linspace(np.pi/2,-np.pi/2,m+1);lo=np.linspace(0,2*np.pi,n+1)[:-1];R=[[np.array([np.cos(b)*np.cos(a)*r[0],np.sin(a)*r[1],np.sin(b)*np.cos(a)*r[2]]) for b in lo] for a in la];R=np.array(R)
    if rot is not None:R=R@np.array(rot).T
    p,u,t=loft(R+np.array(c),np.zeros(n+1),np.zeros(m+1));add(name,p,sw(sw_,len(p)),t,w,ink)
nz=float(headz(0,.904));ell('nose',(0,.906,nz+.004),(.034,.0225,.024),9,4,'nose',[('head',1.)],.004)
# ---- leaves: tufts of fur, locks of hair ----
def leaf(name,pts,width,thick,side,swn,w,ring=4,prof=None,ink=.0075,nmix=.75,nfn=headn):
    """a tapering, bent tuft along a curve; side = the direction in which it is wide"""
    pts=np.array(pts,float);tt=np.linspace(0,1,ring+1);prof=prof or (lambda t:np.interp(t,[0,.3,.62,1],[.75,1,.7,0]))
    def cv(t):
        q=pts.copy()
        while len(q)>1:q=q[:-1]*(1-t)+q[1:]*t
        return q[0]
    R=[]
    for t in tt:
        c=cv(t);d=cv(min(1,t+.02))-cv(max(0,t-.02));d/=np.linalg.norm(d);s=np.array(side,float);s-=d*(s@d);s/=np.linalg.norm(s);n=np.cross(d,s);w_=width*prof(t);h=thick*prof(t);R.append([c+s*w_,c+n*h,c-s*w_,c-n*h])
    p,u,t=loft(R,np.zeros(5),np.zeros(ring+1));p=np.array(p);a,b,c=(p[np.array(t)[:,i]] for i in range(3))
    # corner directions: mostly those of the ball it grows on, so that light slides over fur and head together
    cen=np.array([cv(x) for x in tt]);g=np.repeat(cen,5,0);own=p-g;own/=np.maximum(np.linalg.norm(own,axis=1,keepdims=True),1e-6);own[np.linalg.norm(p-g,axis=1)<1e-6]=0
    nr=nmix*nfn(p)+(1-nmix)*own;add(name,p,sw(swn,len(p)),t,w,ink,nr)
for s,S in((1,'L'),(-1,'R')):
    for k,(a,b,c,wd,sn) in enumerate([((.235,.975,.02),(.31,.962,.02),(.392,.972,-.005),.040,'orange'),((.245,.925,.05),(.32,.905,.05),(.398,.892,.025),.042,'orange'),((.225,.868,.08),(.30,.842,.09),(.362,.826,.07),.040,'cream'),((.17,.815,.10),(.24,.783,.115),(.298,.763,.10),.036,'cream')]):
        leaf('tuft%d%s'%(k,S),[(s*q[0],q[1],q[2]) for q in(a,b,c)],wd,.03,(0,1,0),sn,[('head',1.)],2,lambda t:np.interp(t,[0,.5,1],[1,.72,0]))
for k,(pts,wd) in enumerate([([(.05,1.225,.02),(-.05,1.275,.15),(-.10,1.20,.245),(-.150,1.105,.245)],.050),([(.06,1.215,.06),(.02,1.26,.19),(-.02,1.17,.275),(-.045,1.062,.278)],.043),([(.02,1.215,.05),(.08,1.268,.13),(.12,1.225,.20),(.125,1.148,.235)],.040),([(.02,1.20,-.03),(.06,1.285,-.02),(.03,1.335,.03),(-.02,1.348,.075)],.040)]):
    leaf('hair%d'%k,pts,wd,.026,(1,.25,0) if k<3 else (0,0,1),'orangeL',[('head',1.)],5,lambda t:np.interp(t,[0,.25,.55,.8,1],[.8,1,.86,.5,0]))
# ---- ears ----
def eartex(u,v):   # u: 0 middle of the front, .5 the rim, 1 middle of the back; v: 0 root, 1 tip
    c=layer(u.shape,OR);t=v;x=np.clip(u/.5,0,1.3)
    c=over(c,BRD,t>.60-zig(np.clip((u-.4)/.6,0,1),3,.16,3)*(u>.4))
    inner=(u<.40)&(t<.86-.35*(u/.40)**2);c=over(c,INN,inner)
    for ang,ln,wd in((0,.62,.13),(.42,.50,.12),(.86,.40,.11)):   # three leaves of white down at the root
        a=u*1.0;q=t+.05;d=a*np.sin(ang)+q*np.cos(ang);e=a*np.cos(ang)-q*np.sin(ang);z=d/ln;c=over(c,CR,inner&(z>0)&(z<1)&(np.abs(e)<wd*np.sqrt(np.clip(z,0,1))*(1-z)*2.3))
    return c
field('ear',4,120,64,64,eartex)
def ear(s,S):
    base=np.array([.185,1.075,-.045]);tip=np.array([.288,1.392,-.05]);ax=tip-base;L=np.linalg.norm(ax);ax/=L;nf=np.array([.30,.05,.95]);nf-=ax*(nf@ax);nf/=np.linalg.norm(nf);sd=np.cross(nf,ax)
    ts=[0,.2,.42,.64,.84,1.];ws=[.118,.126,.114,.087,.052,.012];qs=[0,.55,1,.55,0,-.55,-1,-.55];fr=[1,1,1,0,0,0,1,1];us=[0,.27,.45,.72,1,.72,.45,.27,0];R=[];N=[]
    for t,w in zip(ts,ws):
        c=base+ax*(L*t)+np.array([.012,0,0])*np.sin(t*np.pi);r=[]
        for q,f in zip(qs,fr):g=1-q*q;dep=.012-.34*w*g if f else -.016-.62*w*g-.012*g;r.append(c+sd*(w*q)*-1+nf*dep)
        R.append(r)
    R=np.array(R);R[...,0]*=s;U=[[fuv('ear',us[j],t) for j in range(9)] for t in ts];p,u,t=loft(R,U,None);tt=np.repeat(np.array(ts),9)
    p=np.array(p);nr=np.zeros_like(p)
    for i in range(len(p)):
        j=i%9%8;q=qs[j];f=fr[j];n=(nf*(.75 if f else -.8)-sd*q*(.35 if f else .75));n=n*np.array([s,1,1]);nr[i]=n
    k=sm(.0,.25,tt);add('ear'+S,p,u,t,[('ear'+S,k),('head',1-k)],np.interp(tt,[0,1],[.0085,.0075]),nr,flip=None)
ear(1,'L');ear(-1,'R')
# ================= BODY =================
BY=np.array([.200,.216,.255,.31,.375,.44,.51,.58,.64,.70]);BR=np.array([.065,.140,.200,.233,.245,.240,.226,.200,.165,.12])
brx=lambda y:np.interp(y,BY,BR);brz=lambda y:np.interp(y,BY,BR)*.90
def bodyp(lon,y,out=0.):return np.array([np.sin(lon)*(brx(y)+out),y,np.cos(lon)*(brz(y)+out)+.012])
def bodytex(u,v):   # u: 0 front, 1 back; v: 0 top, 1 bottom
    y=.70-v*(.70-.200);lon=np.clip(u,0,1.2)*np.pi;x=np.sin(lon)*brx(y);e=np.interp(y,[.205,.22,.26,.32,.38,.45,.52,.58,.64,.70],[.0,.085,.145,.168,.168,.150,.125,.10,.085,.08]);e=e-.022+zig(np.clip((y-.17)/.5,0,1),8,.030,11);return over(layer(u.shape,OR),CR,(x<e)&(lon<np.pi/2))
field('body',76,4,96,116,bodytex)
nb=14;lo=np.linspace(-np.pi,np.pi,nb+1);R=[[bodyp(a,y) for a in lo[:-1]] for y in BY[::-1]];U=[[fuv('body',abs(a)/np.pi,(.70-y)/(.70-.200)) for a in lo] for y in BY[::-1]];p,u,t=loft(R,U,None,cap1=True);p=np.array(p)
def spinew(y):h=1-sm(.34,.50,y);c=sm(.50,.68,y);return h,np.maximum(0,1-h-c),c
h,s,c=spinew(p[:,1]);bn=(p-np.array([0,.42,.0]))/np.array([.243,.36,.22]);add('body',p,u,t,[('hips',h),('spine',s),('chest',c)],.0095,bn)
# ---- legs and boots ----
def boottex(u,v):c=layer(u.shape,BO);return over(c,SO,v>.80)
field('boot',180,4,8,64,boottex)
for s,S in((1,'L'),(-1,'R')):
    cx=.122*s;a=np.linspace(0,2*np.pi,11)[:-1]
    ring=lambda y,cz,rx,rz,x=cx,tw=.12*s:[(x+np.cos(b)*rx*np.cos(tw)+np.sin(b)*rz*np.sin(tw)+np.sin(tw)*cz,y,cz*np.cos(tw)-np.cos(b)*rx*np.sin(tw)+np.sin(b)*rz*np.cos(tw)) for b in a]
    R=[ring(.31,.0,.106,.108),ring(.16,.0,.080,.084)];p,u,t=loft(R,np.zeros(11),np.zeros(2));y=np.array(p)[:,1];k=1-sm(.20,.31,y);add('thigh'+S,p,sw('orange',len(p)),t,[('leg'+S,k),('hips',(1-k)*.8+.0),('shin'+S,(y<.17)*.8)],.0085,flip=None)
    hs=[.165,.115,.082,.05,.024,.0205,0.];R=[ring(.165,-.002,.074,.080),ring(.115,.002,.076,.088),ring(.085,.030,.086,.118),ring(.05,.044,.092,.140),ring(.024,.047,.094,.146),ring(.022,.047,.099,.152),ring(0,.047,.097,.150)]
    v=[0,.2,.4,.6,.76,.86,1];U=[[fuv('boot',.5,vv)]*11 for vv in v];p,u,t=loft(R,U,None,cap1=True);p=np.array(p);k=sm(.055,.10,p[:,1]);add('boot'+S,p,u,t,[('shin'+S,k),('foot'+S,1-k)],.0095)
    R=[ring(.118,-.002,.074,.080),ring(.122,-.002,.092,.099),ring(.185,-.002,.102,.108),ring(.199,-.002,.088,.094)];p,u,t=loft(R,np.zeros(11),np.zeros(4));add('cuff'+S,p,sw('cuff',len(p)),t,[('shin'+S,1.)],.0085)
    b=np.pi/2-s*.95;q=np.array([cx+np.cos(b)*.099,.157,np.sin(b)*.105]);ell('button'+S,q,(.017,.017,.017),6,3,'gold',[('shin'+S,1.)],.004)
# ---- arms and mittens ----
def armtex(u,v):return over(layer(u.shape,OR),GL,v>.54-zig(np.clip(u,0,1),4,.075,5))
field('arm',4,60,32,56,armtex)
for s,S in((1,'L'),(-1,'R')):
    C=np.array([(.150,.655,-.018),(.195,.605,-.022),(.236,.535,-.034),(.268,.465,-.042),(.288,.415,-.045),(.298,.375,-.044),(.301,.335,-.040),(.298,.306,-.036)]);r=np.array([.044,.060,.060,.055,.053,.066,.063,.026]);rz=r*np.array([1,1,1,1,1,.86,.8,.8]);R=[];a=np.linspace(0,2*np.pi,9)[:-1]
    for i in range(len(C)):
        d=C[min(i+1,7)]-C[max(i-1,0)];d/=np.linalg.norm(d);zz=np.array([0,0,1.]);zz-=d*(zz@d);zz/=np.linalg.norm(zz);xx=np.cross(zz,d);R.append([C[i]+xx*np.cos(b)*r[i]+zz*np.sin(b)*rz[i] for b in a])
    R=np.array(R);R[...,0]*=s;vs=[0,.15,.30,.43,.535,.60,.8,1];U=[[fuv('arm',1-abs(1-j/4),vv) for j in range(9)] for vv in vs];p,u,t=loft(R,U,None,cap1=True);p=np.array(p);y=p[:,1];kc=sm(.58,.68,y);kh=1-sm(.43,.51,y);add('arm'+S,p,u,t,[('chest',kc*.7),('arm'+S,(1-kc*.7)*(1-kh)),('hand'+S,kh)],.0085)
    q=lambda x,y,z:(x*s,y,z);leaf('thumb'+S,[q(.262,.395,.006),q(.250,.365,.030),q(.262,.328,.032)],.024,.022,(1,0,0),'glove',[('hand'+S,1.)],3,lambda t:np.interp(t,[0,.5,.8,1],[1,1,.75,.1]),.006,.0,lambda p:np.zeros_like(p))
# ---- tail ----
def tailtex(u,v):return over(layer(u.shape,OR),CR,v>.60+.05-zig(np.clip(u,0,1),4,.15,9))
field('tail',180,76,64,100,tailtex)
C=np.array([(.03,.27,-.12),(.075,.285,-.185),(.135,.31,-.255),(.200,.365,-.325),(.250,.44,-.375),(.285,.525,-.405),(.312,.61,-.42),(.335,.69,-.42),(.362,.765,-.405),(.402,.822,-.38)]);r=np.array([.045,.062,.092,.120,.137,.142,.130,.102,.058,.004]);a=np.linspace(0,2*np.pi,11)[:-1];R=[]
for i in range(len(C)):d=C[min(i+1,len(C)-1)]-C[max(i-1,0)];d/=np.linalg.norm(d);e=np.cross(d,[.75,0,.66]);e/=np.linalg.norm(e);f=np.cross(d,e);R.append([C[i]+e*np.cos(b)*r[i]*.94+f*np.sin(b)*r[i] for b in a])
ts=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];ts/=ts[-1];U=[[fuv('tail',1-abs(1-j/5),t) for j in range(11)] for t in ts];p,u,t=loft(R,U,None);tt=np.repeat(ts,11);kn=[0,.10,.27,.44,.60,.74];names=['hips','tail0','tail1','tail2','tail3','tail4']
W=[]
for i in range(6):lo_=sm(kn[i]-.07,kn[i]+.07,tt) if i else np.ones_like(tt);hi=sm(kn[i+1]-.07,kn[i+1]+.07,tt) if i<5 else 0;W.append((names[i],lo_*(1-hi)))
add('tail',p,u,t,W,np.interp(tt,[0,.8,1],[.0085,.0095,.0055]))
# ================= SCARF =================
def scarftex(u,v):   # u along the ring (0 front .. 1 back), v round the tube
    c=layer(u.shape,TE)
    v=(v+.143)%1.                                       # 0 outermost, .25 top, .5 inside, .75 underside
    c=over(c,TEL,(v>.10)&(v<.19+.035*np.sin(u*9+1)));c=over(c,TED,(v>.80)&(v<.90+.02*np.sin(u*8)))
    for a,b,f,w in((.02,.055,5.,.013),(.97,.04,4.,.012)):q=np.abs((v-(a+b*np.sin(u*f+a*9))+.5)%1-.5);c=over(c,TED,q<w*(.35+.65*np.abs(np.sin(u*f*1.3+a*20))))
    return c
field('scarf',4,4,64,48,scarftex)
n,m=18,8;R=[];U=[]
for i in range(n):
    th=i/n*2*np.pi;fold=.010*np.sin(th*3+.6);cy=.695-.016*np.cos(th)+.006*np.sin(th*2+1);r=[]
    for j in range(m):f=j/m*2*np.pi+.9;rad=.166+(.066+fold)*np.cos(f);r.append((np.sin(th)*rad*1.04,cy+(.071+fold*.6)*np.sin(f)+.012*np.cos(f),np.cos(th)*rad*.99+.004))
    R.append(r)
R.append(R[0]);U=[[fuv('scarf',1-abs(1-i/n*2),((j/m+.9/(2*np.pi)-.25)%1.0001 if 0 else j/m)) for j in range(m+1)] for i in range(n+1)];p,u,t=loft(R,U,None);p=np.array(p)
cen=np.stack([np.sin(np.arctan2(p[:,0],p[:,2]))*.12,np.full(len(p),.695),np.cos(np.arctan2(p[:,0],p[:,2]))*.12],1);add('scarf',p,u,t,[('chest',.85),('head',.15)],.0085,flip=False if np.einsum('ij,ij',np.cross(p[np.array(t)[:,1]]-p[np.array(t)[:,0]],p[np.array(t)[:,2]]-p[np.array(t)[:,0]]),p[np.array(t)[:,0]]-cen[np.array(t)[:,0]])>0 else True)
# the hanging end: a flat band of seven rows with a fringe of five
def stex(u,v):c=layer(u.shape,TE);c=over(c,TED,np.abs(u-.34-.04*np.sin(v*5))<.022*sm(0,.35,v)*(1-sm(.8,1,v)));c=over(c,TED,np.abs(u-.68+.05*np.sin(v*4))<.020*(1-sm(.5,.9,v)));return over(c,TED,v>.93)
field('stail',4,190,32,40,stex)
rows=8;R=[];U=[];fl=[]
def stp(t,q,k):x=lerp(.128,.148,t)+q*lerp(.052,.080,t);return np.array([x,lerp(.668,.482,t),.196+.030*np.sin(t*2.2)-.022*q*q+.010*np.sin(t*7+q*2)+k*.012])
for i in range(rows):
    t=i/(rows-1);R.append([stp(t,-1,0),stp(t,-.33,1),stp(t,.33,1),stp(t,1,0),stp(t,.33,-1),stp(t,-.33,-1)]);U.append([fuv('stail',x,t) for x in(0,.33,.67,1,.67,.33,0)]);fl+=[t]*7
p,u,t=loft(R,U,None,cap1=True);fl.append(1.);p=np.array(p);nr=np.zeros_like(p)
for i in range(len(p)):j=i%7%6;q=(-1,-.33,.33,1,.33,-.33)[j];nr[i]=(q*.55,.25,1) if j<4 else (q*.55,.25,-1)
k=np.array(fl);add('scarftail',p,u,t,[('scarf',.25+.75*sm(0,.25,k)),('chest',.75*(1-sm(0,.25,k)))],.007,nr,flow=k)
for i in range(5):
    q=-1+.2+i*.4;c0=stp(1,q,0);R=[];d=stp(1,.165,0)[0]-stp(1,0,0)[0]
    for tt,w in((0,.9),(1,.75)):c=c0+np.array([q*.006*tt,-.034*tt+.004,.002*tt]);R.append([c+np.array([-d*w,0,0]),c+np.array([0,0,.011]),c+np.array([d*w,0,0]),c+np.array([0,0,-.011])])
    p,u,t=loft(R,np.zeros(5),np.zeros(2),cap1=True);add('fringe%d'%i,p,sw('teal',len(p)),t,[('scarf',1.)],.006,np.tile([0,.3,1.],(len(p),1)),flow=np.full(len(p),1.)+np.array([0]*5+[.14]*5+[.14]))
# ================= BAG =================
def rr(y,hx,hz,c=(.178,.0,.213),b=.45):   # a rounded rectangle of 8 corners
    return [(c[0]+x*hx,y,c[2]+z*hz) for x,z in((1,b),(b*1.2,1),(-b*1.2,1),(-1,b),(-1,-b),(-b*1.2,-1),(b*1.2,-1),(1,-b))]
p,u,t=loft([rr(.262,.072,.034),rr(.276,.090,.047),rr(.40,.088,.045),rr(.416,.070,.032)],np.zeros(9),np.zeros(4),cap0=True,cap1=True);y=np.array(p)[:,1];add('bag',p,sw('leather',len(p)),t,[('bag',1.)],.0085)
R=[rr(.345,.0955,.052),rr(.338,.0955,.0535),rr(.41,.095,.052),rr(.428,.072,.036)];
for r_ in R[:2]:
    for j in(1,2):r_[j]=(r_[j][0],r_[j][1]-.022,r_[j][2]+.001)
p,u,t=loft(R,np.zeros(9),np.zeros(4),cap1=True);add('flap',p,sw('cuff',len(p)),t,[('bag',1.)],.0075)
ell('stud',(.178,.332,.2685),(.0135,.0135,.010),6,3,'gold',[('bag',1.)],.004)
# strap: a band that runs round him, under the scarf at the right shoulder, over the bag's two sides
ns=18;lo=np.radians(np.linspace(38,38-322,ns+1));ym=lambda l:.525+.122*np.cos(l+np.radians(112));R=[];hb=.0195
for l in lo:
    y=ym(l);o=.020;t0=np.array([0,1,0.]);R.append([bodyp(l,y-hb,o-.014),bodyp(l,y-hb,o),bodyp(l,y+hb,o),bodyp(l,y+hb,o-.014)])
p,u,t=loft(R,np.zeros(5),np.zeros(ns+1));p=np.array(p);t=np.array([q for i,q in enumerate(t) if (i//2)%4!=3]);h,s_,c=spinew(p[:,1]);nr=(p-np.array([0,.5,.012]))*np.array([1,.2,1]);a,b,c_=(p[t[:,i]] for i in range(3));add('strap',p,sw('leatherd',len(p)),t,[('hips',h),('spine',s_),('chest',c)],.006,nr,flip=np.einsum('ij,ij',np.cross(b-a,c_-a),a-np.array([0,.5,.012]))<0)
l=np.radians(-24);y=ym(l);q=bodyp(l,y,.030);R=[];tang=bodyp(l+.12,ym(l+.12),.030)-bodyp(l-.12,ym(l-.12),.030);tang/=np.linalg.norm(tang);nn=np.array([np.sin(l),0,np.cos(l)]);up=np.cross(nn,tang)
for a in np.radians([45,135,225,315,405]):R.append([q+(tang*np.cos(a)*.037+up*np.sin(a)*.044)*k_+nn*d_ for k_,d_ in((1.,0),(1.,.009),(.62,.009),(.62,0))])
p,u,t=loft(R,np.zeros(5),np.zeros(5));h,s_,c=spinew(np.array(p)[:,1]);t=[q_ for i,q_ in enumerate(t) if (i//2)%4!=3];p=np.array(p);a,b,c_=(p[np.array(t)[:,i]] for i in range(3));add('buckle',p,sw('gold',len(p)),t,[('spine',s_),('chest',c),('hips',h)],.0045,np.tile(nn,(len(p),1)),flip=np.einsum('ij,ij',np.cross(b-a,c_-a),a-q)<0)
# ================= FACE DRAWINGS =================
def draw(w,h,fn,K=8):
    im=Image.new('RGBA',(w*K,h*K),(0,0,0,0));fn(ImageDraw.Draw(im),im,w*K,h*K);a=np.asarray(im,float);al=a[...,3:]/255;c=a[...,:3]*al;c=c.reshape(h,K,w,K,3).mean((1,3));al=al.reshape(h,K,w,K,1).mean((1,3));return np.dstack([np.where(al>1e-3,c/np.maximum(al,1e-3),(40,22,18)),al*255]).round().astype(np.uint8)
INK=(44,24,20,255)
def poly(d,pts,c):d.polygon([tuple(p) for p in pts],fill=c)
def ov(cx,cy,rx,ry,n=72,sq=2.,rot=0):t=np.linspace(0,2*np.pi,n,endpoint=False);x=np.sign(np.cos(t))*np.abs(np.cos(t))**(2/sq)*rx;y=np.sign(np.sin(t))*np.abs(np.sin(t))**(2/sq)*ry;return np.stack([cx+x*np.cos(rot)-y*np.sin(rot),cy+x*np.sin(rot)+y*np.cos(rot)],1)
def stroke(d,pts,wd,c):   # a brush line that is fat in the middle
    pts=np.array(pts,float);n=len(pts)
    for i,(x,y) in enumerate(pts):r=(wd[0]+(wd[1]-wd[0])*np.sin(i/(n-1)*np.pi)**.8)/2;d.ellipse([x-r,y-r,x+r,y+r],fill=c)
def arc(cx,cy,rx,ry,a0,a1,n=160):t=np.radians(np.linspace(a0,a1,n));return np.stack([cx+rx*np.cos(t),cy+ry*np.sin(t)],1)
def eye(kind,s):
    """one eye, 128 x 128, s=+1: his left eye (on the right of the picture seen from in front). The nose is at -s"""
    def f(d,im,W,H):
        u=W/128;cx,cy=64*u,66*u;rx,ry=36*u,47*u
        if kind in('open','left','right','up','half','wide'):
            if kind=='wide':rx*=1.06;ry*=1.08
            poly(d,ov(cx,cy,rx+3.6*u,ry+4.2*u,sq=2.15),INK);poly(d,ov(cx+s*0*u,cy+1.2*u,rx-.5*u,ry-1.5*u,sq=2.15),(255,255,255,255))
            px,py=-s*8*u,2*u                                   # the dark of the eye sits a little to the nose
            if kind=='left':px=13*u if s<0 else 12*u           # his left = right in the picture
            if kind=='right':px=-13*u if s>0 else -12*u
            if kind=='up':py=-13*u
            k=.80 if kind=='wide' else 1.
            m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([tuple(p) for p in ov(cx,cy+1.2*u,rx-.5*u,ry-1.5*u,sq=2.15)],fill=255)
            lay=Image.new('RGBA',im.size,(0,0,0,0));e=ImageDraw.Draw(lay)
            e.polygon([tuple(p) for p in ov(cx+px,cy+py,29*u*k,41*u*k)],fill=(50,27,22,255));e.polygon([tuple(p) for p in ov(cx+px,cy+py+17*u*k,20*u*k,18*u*k)],fill=(122,66,40,255))
            e.polygon([tuple(p) for p in ov(cx+px,cy+py-1*u,18*u*k,25*u*k)],fill=(24,12,12,255))
            e.polygon([tuple(p) for p in ov(cx+px-9*u,cy+py-19*u,9.5*u,12.5*u,rot=.3)],fill=(255,255,255,255));e.polygon([tuple(p) for p in ov(cx+px+10*u,cy+py+19*u,5*u,6*u)],fill=(255,240,220,255))
            im.paste(lay,(0,0),Image.composite(lay.getchannel('A'),Image.new('L',im.size,0),m))
            stroke(d,arc(cx,cy,rx+2.5*u,ry+3*u,196,344),(4*u,10.5*u),INK)      # the heavy upper lid
            stroke(d,[(cx+s*(rx-1*u)+s*q*11*u,cy-ry*.42-q*9*u) for q in np.linspace(0,1,30)],(3*u,5*u),INK)   # a lash at the outer corner
            if kind=='half':
                q=ov(cx,cy,rx+4.5*u,ry+5*u,sq=2.15);c0=cy+7*u;e_=lambda x:c0-13*u*(1-((x-cx)/rx)**2);lid=[(x,min(y,e_(x))) for x,y in q];d.polygon(lid,fill=(250,134,34,255));stroke(d,[(x,e_(x)) for x in np.linspace(cx-rx-2*u,cx+rx+2*u,160)],(5*u,10*u),INK)
        elif kind=='shut':stroke(d,arc(cx,cy-4*u,40*u,25*u,22,158),(5*u,11*u),INK);stroke(d,[(cx+s*(35*u+q*10*u),cy+8*u+q*3*u) for q in np.linspace(0,1,30)],(3*u,6*u),INK)
        elif kind=='happy':stroke(d,arc(cx,cy+30*u,38*u,46*u,204,336),(7*u,14*u),INK)
    return draw(128,128,f)
KINDS=['open','half','shut','left','right','up','happy','wide']
face_eyes=np.stack([np.concatenate([eye(k,-1),eye(k,1)],1) for k in KINDS])   # as seen from in front: his right eye is the left drawing
def brow(kind):
    def f(d,im,W,H):
        u=H/32
        for s in(-1,1):
            c=(W/2+s*W/4)
            if kind=='calm':stroke(d,arc(c+s*1*u,27*u,17*u,17*u,215 if s<0 else 225,315 if s<0 else 325),(3*u,7.5*u),INK)
            if kind=='up':stroke(d,arc(c,24*u,18*u,20*u,205,335),(3*u,7.5*u),INK)
            if kind=='firm':stroke(d,[(c+q*17*u,16*u-s*q*6*u) for q in np.linspace(-1,1,90)],(3.5*u,8*u),INK)
    return draw(128,32,f)
BROWS=['calm','up','firm'];face_brows=np.stack([brow(k) for k in BROWS])
def mouth(kind):
    def f(d,im,W,H):
        u=H/64;cx=W/2
        if kind=='smile':stroke(d,arc(cx,14*u,34*u,26*u,18,162,260),(3.6*u,6.4*u),INK)
        if kind in('open','laugh'):
            dp=1. if kind=='open' else 1.35;up=[(cx+x*u*34,16*u+5*u*(1-x*x)) for x in np.linspace(-1,1,60)];lo_=[(cx+np.cos(a)*34*u,16*u+np.sin(a)*27*u*dp) for a in np.linspace(0,np.pi,90)];poly(d,up+lo_,(112,34,34,255));m=Image.new('L',im.size,0);ImageDraw.Draw(m).polygon([tuple(p) for p in up+lo_],fill=255);l=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(l).polygon([tuple(p) for p in ov(cx,(16+27*dp)*u,20*u,13*u)],fill=(255,122,112,255));im.paste(l,(0,0),Image.composite(l.getchannel('A'),Image.new('L',im.size,0),m));stroke(d,up,(5*u,6*u),INK);stroke(d,lo_,(5*u,5.5*u),INK)
            for s in(-1,1):stroke(d,[(cx+s*(34*u+q*4*u),(16-q*4)*u) for q in np.linspace(0,1,20)],(4*u,5*u),INK)
        if kind=='small':stroke(d,arc(cx,20*u,16*u,14*u,20,160,120),(3.6*u,6*u),INK)
    return draw(128,64,f)
MOUTHS=['smile','open','laugh','small'];face_mouths=np.stack([mouth(k) for k in MOUTHS])
# little bent sheets that lie on the face and carry the drawings. place: x0,y0,x1,y1 on the face seen from in front
def sheet(x0,y0,x1,y1,u0,u1,nx,ny,out):
    xs=np.linspace(x0,x1,nx+1);ys=np.linspace(y1,y0,ny+1);pos=[];uv=[];tri=[]
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):pos.append((x,y,float(headz(x,y))+out));uv.append((u0+(u1-u0)*i/nx,j/ny))
    for j in range(ny):
        for i in range(nx):a=j*(nx+1)+i;tri+=[(a,a+nx+1,a+1),(a+1,a+nx+1,a+nx+2)]
    p=np.array(pos);return p,np.array(uv),np.array(tri),headn(p)
def join(L):o=0;r=[[],[],[],[]];
def cat(*S):
    o=0;P_,U_,T_,N_=[],[],[],[]
    for p,u,t,n in S:P_.append(p);U_.append(u);T_.append(t+o);N_.append(n);o+=len(p)
    return np.concatenate(P_),np.concatenate(U_),np.concatenate(T_),np.concatenate(N_)
ex,ey,ew,eh=.138,.950,.082,.092
E_=cat(sheet(-ex-ew,ey-eh,-ex+ew,ey+eh,0,.5,4,4,.004),sheet(ex-ew,ey-eh,ex+ew,ey+eh,.5,1,4,4,.004))
Bw=cat(sheet(-.140-.052,1.080-.024,-.140+.052,1.080+.024,.5*0,.5,3,1,.005),sheet(.140-.052,1.080-.024,.140+.052,1.080+.024,.5,1,3,1,.005))
M_=sheet(-.078,.812,.078,.890,0,1,6,2,.004)
out={k:np.concatenate(v) for k,v in dict(pos=P,nrm=Nr,uv=UV,inkn=In,inkw=Iw,flow=Fl).items()};tri=np.concatenate(T);bone=np.concatenate(Bn);wt=np.concatenate(Wt)
out={k:v.astype(np.float32) for k,v in out.items()};tex=np.concatenate([TA,TB],1)
head=np.full((1,),BN['head'])
mat=(out['uv'][tri].mean(1)[:,0]>=.5).astype(np.uint8)
d=dict(out,mat=mat,tri=tri.astype(np.int32),bone=bone.astype(np.uint8),weight=wt.astype(np.float32),tex=tex,
  face_eyes=face_eyes,face_eyes_names=np.array(KINDS),face_brows=face_brows,face_brows_names=np.array(BROWS),face_mouths=face_mouths,face_mouths_names=np.array(MOUTHS),
  parts_names=np.array(list(parts)),parts_tri=np.array(list(parts.values()),np.int32))
for n,(p,u,t,nn_) in dict(eyes=E_,brows=Bw,mouths=M_).items():d['face_%s_pos'%n]=p.astype(np.float32);d['face_%s_uv'%n]=u.astype(np.float32);d['face_%s_tri'%n]=t.astype(np.int32);d['face_%s_nrm'%n]=nn_.astype(np.float32)
f=HERE+'/../shared/data/pip02.npz';np.savez_compressed(f+'.tmp.npz',**d);os.replace(f+'.tmp.npz',f)
nf=sum(len(x[2]) for x in(E_,Bw,M_))
if __name__=='__main__':
    print('triangles',len(tri),'corners',len(out['pos']),'face sheets',nf);print({k:v[1] for k,v in parts.items()})
    if '-v' in sys.argv:
        q=sys.argv[sys.argv.index('-v')+1];S=Image.new('RGBA',(1024,900),(150,190,230,255));S.paste(Image.fromarray(tex).resize((1024,512),0),(0,0))
        for i in range(8):im=Image.fromarray(face_eyes[i]).resize((256,128));S.paste(im,((i%4)*256,512+(i//4)*128),im)
        for i in range(3):im=Image.fromarray(face_brows[i]);S.paste(im,(i*140,780),im)
        for i in range(4):im=Image.fromarray(face_mouths[i]);S.paste(im,(i*140+440,780),im)
        S.save(q)
